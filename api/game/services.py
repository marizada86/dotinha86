"""Serviços do M1 (SPEC-DOTA86-004). Toda regra vem do motor: dota86.rules e dota86.economy."""
from __future__ import annotations

import random
from functools import lru_cache

from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from dota86 import chests
from dota86 import perks as P
from dota86 import durability as D
from dota86 import economy as E
from dota86 import pve
from dota86 import rules as R
from dota86 import sets as SE
from dota86.catalog import CatalogError, load_catalog
from dota86.forecast import card_potentials, forecast_build
from dota86.match import play_match
from dota86.model import ItemInstance, Lineup, Slot
from dota86.power import effective_power, slot_power, synergy

from . import playtest
from .models import Card, Deck, ItemDiscovery, Ledger, Match, Player, SetClaim

_rng = random.SystemRandom()
NEXT_RARITY = dict(zip(R.RARITIES, R.RARITIES[1:]))


class GameError(Exception):
    """Erro de regra mostrado ao jogador."""


@lru_cache(maxsize=1)
def catalog():
    return load_catalog()


# --- jogador, dia e ledger ---------------------------------------------------

def singles_window() -> int:
    return timezone.localtime().hour // E.SINGLES_RESET_HOURS


def _roll_day(p: Player) -> None:
    """Zera os contadores que venceram: os do dia à meia-noite; os pacotes avulsos a cada janela de 8 h."""
    today, window = timezone.localdate(), singles_window()
    if p.day != today or p.singles_window != window:
        p.singles_window, p.singles_bought = window, 0
    if p.day != today:
        p.day = today
        p.full_reward_matches = p.chests_bought = p.free_chests_claimed = p.forges_today = 0


def _move(p: Player, action: str, points: int = 0, fragments: int = 0, **detail) -> None:
    if p.points + points < 0:
        raise GameError("Pontos insuficientes")
    if p.fragments + fragments < 0:
        raise GameError("Fragmentos insuficientes")
    p.points += points
    p.fragments += fragments
    p.save()
    Ledger.objects.create(player=p, action=action, points_delta=points, fragments_delta=fragments,
                          points_after=p.points, fragments_after=p.fragments, detail=detail)


def _locked(player_id: int) -> Player:
    p = Player.objects.select_for_update().get(pk=player_id)
    _roll_day(p)
    return p


@transaction.atomic
def ensure_player(user) -> Player:
    p, created = Player.objects.get_or_create(user=user)
    if created:
        # A conta nasce sem cartas, com o pacote inicial para abrir na Loja (PLAN-DOTA86-012) e o kit do
        # colecionador para completar o deck no dia 1 (PLAN-DOTA86-013 D2)
        p.starter_chests_left = E.STARTER_CHESTS
        p.save(update_fields=["starter_chests_left"])
        Ledger.objects.create(player=p, action="starter_pack", points_after=0, fragments_after=0,
                              detail={"chests": E.STARTER_CHESTS})
        _move(p, "starter_kit", points=E.STARTER_KIT_POINTS, fragments=E.STARTER_KIT_FRAGMENTS)
    return p


def _give(p: Player, cards) -> list[Card]:
    return [_new_card(p, kind, cid, rarity) for kind, cid, rarity in cards]


# --- cartas ------------------------------------------------------------------

def _new_card(p: Player, kind: str, card_id: str, rarity: str, forged: bool = False, *,
              durability_max: int | None = None) -> Card:
    """Item: o máximo é sorteado na faixa da raridade (baú, avulsa); a Forja fica no meio (PLAN-DOTA86-017 Q4).
    `durability_max` explícito: fusão (sorteio com piso)."""
    dur = None
    if kind == "item":
        if durability_max is None:
            durability_max = D.mid_max(rarity) if forged else D.roll_max(rarity, _rng)
        dur = durability_max
        if not forged:
            ItemDiscovery.objects.get_or_create(player=p, item_id=card_id)
    else:
        durability_max = None
    return Card.objects.create(owner=p, kind=kind, card_id=card_id, rarity=rarity, durability=dur,
                               durability_max=durability_max, forged=forged)


def _pool(kind_key: str) -> list[str]:
    cat = catalog()
    return {
        "item_complete": sorted(i for i, it in cat.items.items() if it.tier == "complete"),
        "item_initial": sorted(i for i, it in cat.items.items() if it.tier == "initial"),
        "hero": sorted(cat.heroes), "pro": sorted(cat.pros), "team": sorted(cat.teams),
    }[kind_key]


def _pity(p: Player, cards: list[tuple]) -> list[tuple]:
    """Sorte acumulada (PLAN-DOTA86-019 B-002): a garantia vira a 1ª carta do baú; os contadores contam as cartas
    do baú. Anota no lançamento do baú (o último do jogador) quando a garantia foi usada."""
    rarities, counters, forced = E.pity_apply([c[2] for c in cards], {"epic": p.pity_epic, "legendary": p.pity_legendary})
    if forced and E.PITY_NO_ITEM and cards and cards[0][0] == "item":
        # a carta garantida não pode ser item (PLAN-024 F1): vira pro, herói ou time, com a raridade garantida
        kind = E.draw_non_item_kind(_rng)
        cards = [(kind, _rng.choice(_pool(kind)), cards[0][2]), *cards[1:]]
    p.pity_epic, p.pity_legendary = counters["epic"], counters["legendary"]
    p.save(update_fields=["pity_epic", "pity_legendary"])
    if forced:
        last = Ledger.objects.filter(player=p).order_by("-pk").first()
        if last and last.action.startswith("chest_"):       # baús do PvE pagam depois do sorteio: sem anotação
            last.detail = {**last.detail, "pity": forced}
            last.save(update_fields=["detail"])
    return [(k, cid, r) for (k, cid, _), r in zip(cards, rarities)]


def _draw_chest(p: Player, count: int = E.CHEST_CARDS) -> list[Card]:
    slots = E.draw_chest_slots(_rng, count)
    cards = [("item" if key.startswith("item") else key, _rng.choice(_pool(key)), rarity) for key, rarity in slots]
    return _give(p, _pity(p, cards))


def _in_decks(p: Player) -> set[int]:
    ids = set()
    for d in p.decks.all():
        ids |= d.card_ids()
    return ids


def _owned(p: Player, ids, *, free: bool = False) -> list[Card]:
    ids = list(ids)
    cards = list(Card.objects.select_for_update().filter(owner=p, pk__in=ids))
    if len(cards) != len(set(ids)) or len(set(ids)) != len(ids):
        raise GameError("Carta inexistente, repetida ou de outro jogador")
    if free and _in_decks(p) & set(ids):
        raise GameError("Carta em uso num deck; tire do deck antes")
    if free and any(c.locked for c in cards):         # trava de segurança (PLAN-019 S-003): vale para desmontar, fundir e queimar
        raise GameError("Carta travada; destrave antes")
    by = {c.pk: c for c in cards}
    return [by[i] for i in ids]


@transaction.atomic
def open_chest(player_id: int, source: str, theme: str | None = None, position: int | None = None) -> list[Card]:
    p = _locked(player_id)
    if source == "starter":
        if p.starter_chests_left <= 0:
            raise GameError("O pacote inicial já foi aberto")
        index = E.STARTER_CHESTS - p.starter_chests_left
        p.starter_chests_left -= 1
        _move(p, "chest_starter", index=index + 1)
        owned = list(p.cards.values_list("kind", "card_id"))      # piso invisível no último baú (PLAN-013 D1)
        return _give(p, chests.starter_chest(catalog(), _rng, index, owned))
    if source == "themed":
        try:
            chests.themed_pool(catalog(), theme, position)
        except ValueError as e:
            raise GameError("Baú temático inválido") from e
        if p.chests_bought >= E.limits(p.is_subscriber)["chests"]:
            raise GameError("Limite diário de baús atingido")
        p.chests_bought += 1
        _move(p, "chest_themed", points=-E.THEMED_CHEST_PRICE, theme=theme, position=position)
        return _give(p, _pity(p, chests.themed_chest(catalog(), _rng, theme, position)))
    if source == "free":
        limit = E.limits(p.is_subscriber)["free_chests"]
        if p.free_chests_claimed >= limit:
            raise GameError("Baú grátis de hoje já aberto")
        p.free_chests_claimed += 1
        cost = 0
    elif source == "paid":
        if p.chests_bought >= E.limits(p.is_subscriber)["chests"]:
            raise GameError("Limite diário de baús atingido")
        p.chests_bought += 1
        cost = E.CHEST_PRICE
    else:
        raise GameError("Origem de baú inválida")
    bonus = chests.draw_chest_bonus(chests.pools(catalog()), _rng)
    detail = {"bonus_card": dict(zip(("kind", "card_id", "rarity"), bonus))} if bonus else {}
    _move(p, f"chest_{source}", points=-cost, **detail)
    cards = _draw_chest(p, E.SHOP_CHEST_CARDS)
    if bonus:
        cards.append(_new_card(p, *bonus))
    return cards


@transaction.atomic
def open_chests(player_id: int, source: str, count: int, theme: str | None = None,
                position: int | None = None) -> list[list[Card]]:
    """Vários baús numa compra só (PLAN-DOTA86-028 B-002): uma lista de cartas por baú, tudo ou nada. Cada baú passa
    pelas mesmas regras de `open_chest` (limite, saldo, lançamento e sorte acumulada); se um falhar, a transação inteira
    volta atrás."""
    most = E.DAILY_LIMITS["vip"]["chests"]
    if type(count) is not int or not 1 <= count <= most:
        raise GameError(f"Quantidade de baús inválida (de 1 a {most})")
    return [open_chest(player_id, source, theme, position) for _ in range(count)]


# --- Melhorias (PLAN-DOTA86-028 B-003) --------------------------------------

def chests_opened(p: Player) -> int:
    """Baús já abertos pela conta: inicial, grátis, comprados, temáticos e os de circuito (contas antigas contam)."""
    opened = Ledger.objects.filter(player=p, action__in=["chest_starter", "chest_free", "chest_paid", "chest_themed"]).count()
    circuit = Ledger.objects.filter(player=p, action="pve_circuit_clear").values_list("detail", flat=True)
    return opened + sum((d or {}).get("chests", 0) for d in circuit)


def perk_progress(p: Player) -> dict:
    """Quanto a conta já fez de cada uso que as Melhorias pedem, lido do Ledger (usos antigos contam)."""
    have = dict.fromkeys(("items_repaired", "pairs_fused", "pairs_by_hand", "cards_dismantled", "forges", "trainings",
                          "confirmed_actions"), 0)
    confirmed = ("chest_paid", "chest_themed", "single_card", "fuse_batch", "dismantle", "burn", "auto_repair")
    rows = Ledger.objects.filter(player=p, action__in=["repair", "fuse", "forge", "train", *confirmed])
    for action, detail in rows.values_list("action", "detail"):
        d = detail or {}
        if (action in confirmed and not d.get("auto")) or (action == "repair" and d.get("cards")):
            have["confirmed_actions"] += 1
        if action == "fuse":
            have["pairs_by_hand"] += 1
        if action == "repair":
            have["items_repaired"] += len(d.get("cards") or [None])
        elif action in ("fuse", "fuse_batch"):
            have["pairs_fused"] += len(d.get("pairs") or [None])
        elif action == "dismantle":
            have["cards_dismantled"] += len(d.get("cards") or [])
        elif action in ("forge", "train"):
            have["forges" if action == "forge" else "trainings"] += 1
    owned = owned_perks(p)
    days = {timezone.localtime(t).date() for t in Ledger.objects.filter(player=p, action="chest_free").values_list("created", flat=True)}
    return {"chests_opened": chests_opened(p), "has_repair_all": int("repair_all" in owned),
            "has_dashboard": int("dashboard" in owned), "free_chest_days": len(days), "decks_saved": p.decks_saved,
            "items_for_auto": have["items_repaired"] if "repair_all" in owned else 0,
            "has_deck": int(p.decks.exists()), "battles_watched": p.matches.filter(watched=True).count(),
            "wheel_spins": Ledger.objects.filter(player=p, action="wheel_spin").count(), **have}


def deck_slots(p: Player) -> int:
    return P.DECK_SLOTS_MAX if p.playtester else (p.deck_slots or 1)


def mark_watched(p: Player, match_id: int) -> dict:
    """A janela avisa que a batalha tocou até o fim (conta para a Melhoria Batalha rápida). Cada partida conta uma vez."""
    done = Match.objects.filter(
        pk=match_id, owner=p, mode__in=["pve", "pvp"], casual=False, replay__version=2,
    ).update(watched=True)
    if not done:
        raise GameError("Partida inexistente")
    return {"watched": p.matches.filter(watched=True).count()}


def require_perk(p: Player, perk_id: str) -> None:
    """Trava das ações em lote (SPEC-DOTA86-027). Vale na API; as regras internas seguem chamando os serviços."""
    if perk_id not in owned_perks(p):
        raise GameError(f"Libere a Melhoria {P.PERKS[perk_id]['name']} na aba Bancada da Oficina")


def owned_perks(p: Player) -> list[str]:
    """Playtester tem todas (PLAN-DOTA86-024 Q21)."""
    return sorted(k for k in P.PERKS if p.playtester or k in (p.perks or []))


def perk_visible(perk_id: str) -> bool:
    return perk_id in P.PERKS and (perk_id != "wheel_multi" or settings.DOTA86_WHEEL_ON)


def perk_taken(p: Player, perk_id: str) -> bool:
    """Não há mais o que comprar: já tem (playtester tem todas) ou, nas vagas de deck, chegou ao máximo."""
    return deck_slots(p) >= P.DECK_SLOTS_MAX if perk_id == "deck_slots" else perk_id in owned_perks(p)


def perk_purchase_pending(p: Player, perk_id: str) -> bool:
    """Compra com Marizetes em andamento: paga e não entregue, ou confirmação sem resposta ainda na validade."""
    return p.wallet_intents.filter(
        Q(state="pending_delivery") | Q(state="confirming", expires_at__gt=timezone.now()),
        product=P.product_id(perk_id)).exists()


def grant_bought_perk(p: Player, perk_id: str) -> None:
    """Entrega de uma Melhoria paga; quem chama já travou a conta e conferiu `perk_taken`."""
    if perk_id == "deck_slots":
        p.deck_slots = deck_slots(p) + 1
        p.save(update_fields=["deck_slots"])
    else:
        p.perks = [*(p.perks or []), perk_id]
        p.save(update_fields=["perks"])


def perks_state(p: Player) -> list[dict]:
    owned, have = set(owned_perks(p)), perk_progress(p)
    slots = deck_slots(p)
    owned = (owned - {"deck_slots"}) | ({"deck_slots"} if slots >= P.DECK_SLOTS_MAX else set())
    paid = settings.WALLET_ENABLED and settings.WALLET_PERKS_ENABLED and not p.playtester
    return [{"id": k, "name": v["name"], "family": v["family"], "description": v["description"],
             "marizetes": P.MARIZETE_PRICE if paid and k not in owned else None, "product": P.product_id(k),
             "fragments": P.deck_slot_price(slots) if k == "deck_slots" else v["fragments"], "owned": k in owned,
             **({"slots": slots, "slots_max": P.DECK_SLOTS_MAX} if k == "deck_slots" else {}),
             "need": {"text": v["need_text"], "unit": v["unit"], "count": v["need"]["count"],
                      "have": min(have[v["need"]["kind"]], v["need"]["count"])}}
            for k, v in P.PERKS.items() if perk_visible(k)]


@transaction.atomic
def buy_perk(player_id: int, perk_id: str) -> None:
    p = _locked(player_id)
    perk = P.PERKS.get(perk_id) if isinstance(perk_id, str) else None
    if not perk or not perk_visible(perk_id):
        raise GameError("Melhoria inexistente")
    if perk_purchase_pending(p, perk_id):
        raise GameError("Há uma compra desta Melhoria com Marizetes em andamento")
    if perk_id == "deck_slots":                       # repetível: cada compra é uma vaga
        if deck_slots(p) >= P.DECK_SLOTS_MAX:
            raise GameError("Você já tem todas as vagas de deck")
    elif perk_id in owned_perks(p):
        raise GameError("Você já tem esta Melhoria")
    missing = perk["need"]["count"] - perk_progress(p)[perk["need"]["kind"]]
    if missing > 0:
        raise GameError(f"Faltam {missing} {perk['unit']} para liberar {perk['name']}")
    price = perk["fragments"]
    if perk_id == "deck_slots":
        price = P.deck_slot_price(deck_slots(p))
        p.deck_slots = deck_slots(p) + 1
    else:
        p.perks = [*(p.perks or []), perk_id]
    _move(p, "perk_buy", fragments=-price, perk=perk_id)


@transaction.atomic
def buy_single(player_id: int, kind: str, card_id: str) -> Card:
    p = _locked(player_id)
    cat = catalog()
    valid = {"pro": cat.pros, "hero": cat.heroes, "team": cat.teams, "item": cat.items}.get(kind, {})
    if card_id not in valid:
        raise GameError("Carta inexistente")
    if kind == "pro":                       # só quem já foi vencido no Modo Carreira (pve.career_pros)
        stage = pve.locked_singles(cat, p.pve_cleared).get(card_id)
        if stage:
            raise GameError(f"Para comprar {cat.pros[card_id].name}, vença a etapa {stage} do Modo Carreira")
    if p.singles_bought >= E.limits(p.is_subscriber)["singles"]:
        raise GameError("Limite diário de pacotes avulsos atingido")
    p.singles_bought += 1
    _move(p, "single_card", points=-E.SINGLE_CARD_PRICE, kind=kind, card_id=card_id)
    return _new_card(p, kind, card_id, "common")


@transaction.atomic
def fuse(player_id: int, a: int, b: int) -> Card:
    p = _locked(player_id)
    ca, cb = _owned(p, [a, b], free=True)
    if (ca.kind, ca.card_id, ca.rarity) != (cb.kind, cb.card_id, cb.rarity):
        raise GameError("A fusão exige duas cartas iguais da mesma raridade")
    if ca.forged or cb.forged:
        raise GameError("Cópias da Forja não se fundem")
    nxt = NEXT_RARITY.get(ca.rarity)
    if nxt is None:
        raise GameError("Carta já é Lendária")
    dmax = None
    if ca.kind == "item":   # fusão nunca perde: piso = maior máximo das duas (PLAN-DOTA86-017 Q3)
        floor = max(ca.durability_max, cb.durability_max)
        dmax = D.roll_max(nxt, _rng, floor=floor)
    _move(p, "fuse", fragments=-E.FUSION_COST[nxt], card_id=ca.card_id, to=nxt,
          **({"durability_floor": floor, "durability_max": dmax} if dmax is not None else {}))
    ca.delete()
    cb.delete()
    return _new_card(p, ca.kind, ca.card_id, nxt, durability_max=dmax)


@transaction.atomic
def fuse_batch(player_id: int, pairs: list) -> list[Card]:
    """Funde vários pares num só pedido (PLAN-019 S-002): valida tudo antes de cobrar e de mexer em carta; se um par
    falhar, nada é cobrado nem fundido. Um só lançamento no Ledger com o custo total (o mesmo por par de `fuse`)."""
    p = _locked(player_id)
    if not pairs:
        raise GameError("Nenhum par para fundir")
    if len(pairs) > E.FUSE_BATCH_MAX:
        raise GameError(f"No máximo {E.FUSE_BATCH_MAX} pares por vez")
    if any(len(pair) != 2 for pair in pairs):
        raise GameError("Cada par tem duas cartas")
    ids = [i for pair in pairs for i in pair]
    by = {c.pk: c for c in _owned(p, ids, free=True)}      # existência, repetição entre pares, decks e travas
    plan, total = [], 0
    for a, b in pairs:
        ca, cb = by[a], by[b]
        if (ca.kind, ca.card_id, ca.rarity) != (cb.kind, cb.card_id, cb.rarity):
            raise GameError("A fusão exige duas cartas iguais da mesma raridade")
        if ca.forged or cb.forged:
            raise GameError("Cópias da Forja não se fundem")
        nxt = NEXT_RARITY.get(ca.rarity)
        if nxt is None:
            raise GameError("Carta já é Lendária")
        floor = max(ca.durability_max, cb.durability_max) if ca.kind == "item" else None
        plan.append((ca, cb, nxt, floor))
        total += E.FUSION_COST[nxt]
    _move(p, "fuse_batch", fragments=-total,
          pairs=[f"{ca.card_id}:{ca.rarity}>{nxt}" for ca, _cb, nxt, _f in plan])
    out = []
    for ca, cb, nxt, floor in plan:
        dmax = D.roll_max(nxt, _rng, floor=floor) if floor is not None else None
        ca.delete()
        cb.delete()
        out.append(_new_card(p, ca.kind, ca.card_id, nxt, durability_max=dmax))
    return out


@transaction.atomic
def set_lock(player_id: int, ids: list[int], locked: bool) -> int:
    """Trava ou destrava cartas (PLAN-019 S-003). Não mexe em moeda nem sai do deck: a trava só barra desmontar,
    fundir e queimar."""
    p = _locked(player_id)
    if not ids or len(ids) > 200:
        raise GameError("Escolha de 1 a 200 cartas")
    cards = _owned(p, ids)
    Card.objects.filter(pk__in=[c.pk for c in cards]).update(locked=bool(locked))
    return len(cards)


@transaction.atomic
def dismantle(player_id: int, ids: list[int]) -> int:
    p = _locked(player_id)
    cards = _owned(p, ids, free=True)
    if any(c.forged for c in cards):
        raise GameError("Cópias da Forja não se desmontam (podem ser queimadas)")
    gain = sum(E.DISMANTLE[c.rarity] for c in cards)
    _move(p, "dismantle", fragments=gain, cards=[f"{c.card_id}:{c.rarity}" for c in cards])
    for c in cards:
        c.delete()
    return gain


@transaction.atomic
def burn(player_id: int, target_id: int, burned_id: int) -> int:
    """Queima: a carta queimada doa a durabilidade que ainda tem ao item-alvo."""
    p = _locked(player_id)
    target = _owned(p, [target_id])[0]
    burned = _owned(p, [burned_id], free=True)[0]
    if target.pk == burned.pk or target.kind != "item" or burned.kind != "item":
        raise GameError("Queima: alvo e carta queimada precisam ser itens diferentes")
    cap = target.durability_max
    new = min(cap, target.durability + burned.durability)
    repaired = new - target.durability
    target.durability = new
    target.save()
    burned.delete()
    _move(p, "burn", target=target.card_id, repaired=repaired)
    return repaired


def _repair_cost(c: Card) -> int:
    return (c.durability_max - c.durability) * E.REPAIR_FRAGMENTS_PER_POINT


@transaction.atomic
def repair(player_id: int, card_pk: int) -> int:
    p = _locked(player_id)
    c = _owned(p, [card_pk])[0]
    if c.kind != "item":
        raise GameError("Só itens têm durabilidade")
    cost = _repair_cost(c)
    if cost == 0:
        return 0
    _move(p, "repair", fragments=-cost, card_id=c.card_id)
    c.durability = c.durability_max
    c.save()
    return cost


REPAIR_BATCH_MAX = 60               # itens por pedido de reparo em lote (PLAN-DOTA86-022 U3)
BURN_BATCH_MAX = 30                 # queimas por pedido


@transaction.atomic
def repair_batch(player_id: int, ids: list[int], expected_cost: int) -> int:
    """Repara vários itens num só pedido, com o orçamento confirmado: o custo é a soma de cada item (o mesmo de `repair`)
    e um só lançamento no Ledger. Se algo mudou desde o orçamento, nada é cobrado."""
    p = _locked(player_id)
    ids = list(dict.fromkeys(ids))
    if not ids:
        raise GameError("Nenhum item para reparar")
    if len(ids) > REPAIR_BATCH_MAX:
        raise GameError(f"No máximo {REPAIR_BATCH_MAX} itens por vez")
    cards = _owned(p, ids)
    if any(c.kind != "item" for c in cards):
        raise GameError("Só itens têm durabilidade")
    worn = [c for c in cards if c.durability < c.durability_max]
    cost = sum(_repair_cost(c) for c in worn)
    if cost != expected_cost:
        raise GameError("O custo mudou; confira o novo orçamento")
    if cost:
        _move(p, "repair", fragments=-cost, cards=[c.pk for c in worn])
        for c in worn:
            c.durability = c.durability_max
            c.save()
    return cost


@transaction.atomic
def forge_repair(player_id: int, target_id: int) -> dict:
    """Reparo com a Forja do dia num passo só: forja uma cópia Comum (grátis, conta no limite diário) e a queima no item
    gasto. Usa as duas regras existentes (Forja e queima); a cópia é do próprio item, se ele for forjável, senão do
    primeiro item forjável descoberto."""
    p = _locked(player_id)
    target = _owned(p, [target_id])[0]
    if target.kind != "item":
        raise GameError("Só itens têm durabilidade")
    if target.durability >= target.durability_max:
        raise GameError("Este item já está inteiro")
    held = real_item_ids(p)
    if target.card_id in held and forge_price(target.card_id) is not None:
        pick = target.card_id
    else:
        pick = next((i for i in sorted(held) if forge_price(i) is not None), None)
    if pick is None:
        raise GameError("Você precisa ter na coleção um item que a Forja aceite (cópias da Forja não contam)")
    card = forge(player_id, pick)
    repaired = burn(player_id, target.pk, card.pk)
    return {"repaired": repaired, "item": pick, "target": target.pk}


@transaction.atomic
def burn_batch(player_id: int, pairs: list) -> int:
    """Várias queimas num só pedido (alvo, carta queimada); se uma falhar, nenhuma vale. Devolve os pontos reparados."""
    if not pairs:
        raise GameError("Nenhuma queima pedida")
    if len(pairs) > BURN_BATCH_MAX:
        raise GameError(f"No máximo {BURN_BATCH_MAX} queimas por vez")
    if any(len(x) != 2 for x in pairs):
        raise GameError("Cada queima tem um alvo e uma carta queimada")
    return sum(burn(player_id, t, b) for t, b in pairs)


def auto_repair_quote(p: Player, deck: Deck) -> dict:
    items = Card.objects.filter(owner=p, kind="item", pk__in=deck.card_ids())
    worn = [c for c in items if c.durability < c.durability_max]
    return {"cards": [c.pk for c in worn], "cost": sum(_repair_cost(c) for c in worn)}


@transaction.atomic
def auto_repair(player_id: int, deck_id: int, expected_cost: int) -> int:
    """Reparo automático do deck com orçamento confirmado (achado do ECON-r1)."""
    p = _locked(player_id)
    deck = Deck.objects.get(pk=deck_id, owner=p)
    q = auto_repair_quote(p, deck)
    if q["cost"] != expected_cost:
        raise GameError("O custo mudou; confira o novo orçamento")
    if q["cost"]:
        _move(p, "auto_repair", fragments=-q["cost"], cards=q["cards"])
        for c in Card.objects.select_for_update().filter(pk__in=q["cards"]):
            c.durability = c.durability_max
            c.save()
    return q["cost"]


# --- Coleções completas (PLAN-DOTA86-019 B-003) ----------------------------------------------------

@lru_cache(maxsize=1)
def card_sets() -> list:
    return SE.build_sets(catalog())


def album_keys(p: Player) -> set:
    """(tipo, id) que o jogador tem no álbum: cópias de herói/pro/time e itens descobertos (como o álbum do front)."""
    return SE.have_keys(p.cards.values_list("kind", "card_id"), p.discoveries.values_list("item_id", flat=True))


def sets_state(p: Player) -> dict:
    have = album_keys(p)
    claimed = set(p.set_claims.values_list("set_id", flat=True))
    out = []
    for cs in card_sets():
        n = SE.have_count(cs, have)
        pts, fr = cs.reward
        out.append({"id": cs.id, "group": cs.group, "label": cs.label, "size": cs.size, "have": n,
                    "complete": n == cs.size, "claimed": cs.id in claimed, "reward": {"points": pts, "fragments": fr},
                    "members": [{"kind": k, "id": i, "have": (k, i) in have} for k, i in cs.members]})
    return {"sets": out,
            "groups": [{"id": g, "label": SE.GROUP_LABEL[g]} for g in SE.GROUPS],
            "value": SE.collection_value(p.cards.values_list("rarity", flat=True)),
            "enabled": E.SET_REWARDS_ENABLED and not p.playtester}


@transaction.atomic
def claim_set(player_id: int, set_id: str) -> dict:
    """Resgata o prêmio único de uma coleção completa. Pontos e Fragmentos num só lançamento (`set_reward`)."""
    p = _locked(player_id)
    cs = next((s for s in card_sets() if s.id == set_id), None)
    if cs is None:
        raise GameError("Coleção desconhecida")
    if not E.SET_REWARDS_ENABLED or p.playtester:
        raise GameError("Esta conta não resgata prêmios de coleção")
    if SetClaim.objects.filter(player=p, set_id=set_id).exists():
        raise GameError("Prêmio já resgatado")
    if SE.have_count(cs, album_keys(p)) != cs.size:
        raise GameError("A coleção ainda não está completa")
    pts, fr = cs.reward
    SetClaim.objects.create(player=p, set_id=set_id, size=cs.size, points=pts, fragments=fr)
    _move(p, "set_reward", points=pts, fragments=fr, set=set_id, size=cs.size)
    return {"set": set_id, "points": pts, "fragments": fr}


# --- Forja (PLAN-DOTA86-005) ---------------------------------------------------

def forge_price(item_id: str) -> int | None:
    """Preço da Forja para o item, ou None se ele não é forjável."""
    if not E.FORGE_ENABLED:
        return None
    item = catalog().items[item_id]
    return E.FORGE_PRICE["initial" if item.tier == "initial" else item.required_rarity]


def real_item_ids(p: Player) -> set[str]:
    """Itens que o jogador POSSUI agora, com pelo menos uma cópia que não veio da Forja (baú, avulsa, fusão, recompensa).
    PLAN-DOTA86-022: a Forja exige a posse; vender (desmontar) ou queimar a última cópia tira o direito de forjar, e a cópia
    forjada não conta, senão uma só cópia forjada permitiria forjar para sempre."""
    return set(Card.objects.filter(owner=p, kind="item", forged=False).values_list("card_id", flat=True))


def forge_state(p: Player) -> dict:
    _roll_day(p)
    found = set(p.discoveries.values_list("item_id", flat=True))
    held = real_item_ids(p)
    items = []
    for i in sorted(catalog().items):
        price = forge_price(i)
        items.append({"item_id": i, "discovered": i in found, "owned": i in held, "forgeable": price is not None, "price": price})
    return {"today": p.forges_today, "cap": E.limits(p.is_subscriber)["forges"], "currency": E.FORGE_CURRENCY,
            "vip_cap": E.DAILY_LIMITS["vip"]["forges"], "items": items}


@transaction.atomic
def forge(player_id: int, item_id: str) -> Card:
    p = _locked(player_id)
    if item_id not in catalog().items:
        raise GameError("Item inexistente")
    price = forge_price(item_id)
    if price is None:
        raise GameError("Este item não é forjável (requisito Épico ou Lendário: só baú e fusão)")
    if item_id not in real_item_ids(p):
        raise GameError("Para forjar, você precisa ter o item na coleção (baú, pacote avulso, fusão ou recompensa). "
                        "Cópia da Forja não conta, e quem desmonta ou queima a última cópia perde o direito")
    if p.forges_today >= E.limits(p.is_subscriber)["forges"]:
        raise GameError("Limite diário da Forja atingido")
    p.forges_today += 1
    if price:
        _move(p, "forge", **{"points" if E.FORGE_CURRENCY == "points" else "fragments": -price}, item=item_id)
    else:
        p.save()
        Ledger.objects.create(player=p, action="forge", points_after=p.points, fragments_after=p.fragments,
                              detail={"item": item_id})
    return _new_card(p, "item", item_id, "common", forged=True)


# --- deck --------------------------------------------------------------------

def _draft(p: Player, team_card_id: int | None, slots: list[dict], partial: bool):
    """Confere as cartas do rascunho (dono, tipo, tier, sem repetir) e monta os Slots do motor.

    partial=True (prévia ao vivo): aceita posições sem pro/herói e devolve só os slots que já têm herói, com o
    pro opcional (a previsão de build não usa o pro). Retorna (carta de time, slots do motor, mapa → Card).
    """
    cat = catalog()
    ids = [team_card_id] if team_card_id else []
    for s in slots:
        ids += [x for x in (s.get("pro"), s.get("hero")) if x] + [*s.get("starting", []), *s.get("items", [])]
    cards = {c.pk: c for c in Card.objects.filter(owner=p, pk__in=ids)}
    if len(ids) != len(set(ids)):
        raise GameError("A mesma carta não pode estar duas vezes no deck")
    if set(ids) - set(cards):
        raise GameError("Carta inexistente ou de outro jogador")

    def need(pk, kind, tier=None):
        c = cards[pk]
        if c.kind != kind or (tier and cat.items[c.card_id].tier != tier):
            raise GameError(f"Carta {c.card_id} no lugar errado")
        return c

    team = need(team_card_id, "team") if team_card_id else None
    eng_slots, mapping = [], {}
    for s in slots:
        pro = need(s["pro"], "pro") if s.get("pro") else None
        hero = need(s["hero"], "hero") if s.get("hero") else None
        st = [need(i, "item", "initial") for i in s.get("starting", [])]
        it = [need(i, "item", "complete") for i in s.get("items", [])]
        if len(st) > R.MAX_ITEMS or len(it) > R.MAX_ITEMS:
            raise GameError(f"No máximo {R.MAX_ITEMS} itens de cada tipo por posição")
        if hero is None or (pro is None and not partial):
            continue
        pos = int(s["position"])
        for lst, group in (("starting", st), ("items", it)):
            for idx, c in enumerate(group):
                mapping[(pos, lst, idx)] = c
        eng_slots.append(Slot(pos, pro.card_id if pro else "", hero.card_id,
                              [ItemInstance(c.card_id, c.rarity, c.durability, c.durability_max) for c in it], pro.level if pro else 1,
                              [ItemInstance(c.card_id, c.rarity, c.durability, c.durability_max) for c in st],
                              pro.rarity if pro else "common", hero.rarity))
    return team, eng_slots, mapping


def _missing(slots: list[dict]) -> list[str]:
    return [f"Pos {s.get('position')}: {'pro-player' if not s.get('pro') else 'herói'}"
            for s in slots if not s.get("pro") or not s.get("hero")]


def _lineup(p: Player, tactic: str, team_card_id: int | None, slots: list[dict]) -> tuple[Lineup, dict]:
    """Monta o Lineup do motor a partir das cartas. Retorna também o mapa (posição, lista, índice) → Card."""
    missing = _missing(slots)
    if missing or len(slots) != len(R.POSITIONS):
        raise GameError("Escolha um pro-player e um herói em cada posição (faltam: " + ", ".join(missing or ["posições"]) + ")")
    team, eng_slots, mapping = _draft(p, team_card_id, slots, partial=False)
    lu = Lineup(eng_slots, team.card_id if team else None, tactic, "jogador", team.rarity if team else "common")
    try:
        catalog().validate_lineup(lu)
    except CatalogError as e:
        raise GameError(str(e)) from e
    return lu, mapping


def deck_draft_preview(p: Player, tactic: str, team_card: int | None, slots: list[dict]) -> dict:
    """Prévia ao vivo do rascunho, sem salvar (PLAN-DOTA86-008 §2.6, SPEC-DOTA86-009 fase 2).

    Completo: potenciais, build, poder por lane e fase e sinergia de cada lane. Incompleto: build das lanes que
    já têm herói e o que falta. Valida as cartas como o salvar (dono, tipo, tier, sem repetir).
    """
    if tactic not in R.TACTICS:
        raise GameError("Tática inválida")
    if len(slots) != len(R.POSITIONS) or sorted(int(s.get("position", 0)) for s in slots) != list(R.POSITIONS):
        raise GameError("O rascunho precisa das posições 1 a 5")
    cat = catalog()
    missing = _missing(slots)
    if missing:
        team, eng_slots, _ = _draft(p, team_card, slots, partial=True)
        lu = Lineup(eng_slots, None, tactic, "jogador")
        return {"completo": False, "faltam": missing, "build": forecast_build(cat, lu)}
    lu, _ = _lineup(p, tactic, team_card, slots)
    lanes = {}
    for sl in lu.slots:
        _, label = synergy(cat, sl)
        lanes[sl.position] = {"sinergia": label,
                              "poder": {ph: round(slot_power(cat, lu, sl, ph).pw, 1) for ph in R.PHASES}}
    return {"completo": True, "faltam": [], "potenciais": card_potentials(cat, lu), "build": forecast_build(cat, lu),
            "lanes": lanes}


@transaction.atomic
def save_deck(player_id: int, name: str, tactic: str, team_card: int | None, slots: list[dict],
              deck_id: int | None = None) -> Deck:
    p = _locked(player_id)
    _lineup(p, tactic, team_card, slots)
    if not deck_id and p.decks.count() >= deck_slots(p):
        raise GameError("Sem vaga para outro deck: exclua um ou compre uma vaga na aba Bancada da Oficina")
    deck = Deck.objects.get(pk=deck_id, owner=p) if deck_id else Deck(owner=p)
    deck.name, deck.tactic, deck.team_card_id, deck.slots = name[:60], tactic, team_card, slots
    deck.save()
    p.decks_saved += 1
    p.save(update_fields=["decks_saved"])
    return deck


AUTO_REPAIR_DEFAULT = {"on": False, "reserve": 200, "cap": 200}


def auto_repair_settings(p: Player) -> dict:
    return {**AUTO_REPAIR_DEFAULT, **(p.auto_repair or {})}


@transaction.atomic
def set_auto_repair(player_id: int, on: bool, reserve: int, cap: int) -> dict:
    p = _locked(player_id)
    if not (0 <= reserve <= 100000 and 0 <= cap <= 100000):
        raise GameError("Reserva e teto vão de 0 a 100000")
    p.auto_repair = {"on": bool(on), "reserve": reserve, "cap": cap}
    p.save(update_fields=["auto_repair"])
    return p.auto_repair


def run_auto_repair(p: Player, deck: Deck) -> int:
    """Reparo automático antes da partida (SPEC-DOTA86-029): opt-in, mais baratos primeiro, sem passar da reserva nem do
    teto do dia. `p` já vem travado pela partida. Devolve o que gastou."""
    cfg = auto_repair_settings(p)
    if not cfg["on"] or "auto_repair" not in owned_perks(p):
        return 0
    start = timezone.localtime().replace(hour=0, minute=0, second=0, microsecond=0)
    spent = -sum(x.fragments_delta for x in Ledger.objects.filter(player=p, action="auto_repair", created__gte=start)
                 if (x.detail or {}).get("auto"))
    room = min(cfg["cap"] - spent, p.fragments - cfg["reserve"])
    total, done = 0, []
    worn = [c for c in Card.objects.filter(owner=p, kind="item", pk__in=deck.card_ids()) if c.durability < c.durability_max]
    for c in sorted(worn, key=lambda c: (_repair_cost(c), c.pk)):
        cost = _repair_cost(c)
        if total + cost > room:
            break
        c.durability = c.durability_max
        c.save(update_fields=["durability"])
        total += cost
        done.append(c.pk)
    if total:
        _move(p, "auto_repair", fragments=-total, cards=done, auto=True)
    return total


@transaction.atomic
def delete_deck(player_id: int, deck_id: int) -> dict:
    """Exclui um deck do jogador (PLAN-DOTA86-022 N2). As cartas voltam a "fora de deck" (o estado vem dos decks que
    sobram). Partidas antigas e a defesa do PvP não mudam: a defesa é um retrato congelado e as chaves para o deck usam
    SET_NULL. Antes de apagar, o que o deck rendeu é guardado: conquistas são avaliadas e a tarefa "montar deck" do guia
    fica marcada como vista, para a exclusão não desfazer progresso."""
    from . import achievements as AC
    from . import guide as G
    p = _locked(player_id)
    deck = Deck.objects.filter(pk=deck_id, owner=p).first()
    if deck is None:
        raise GameError("Deck não encontrado")
    AC.evaluate(p)
    G.mark(p, seen="draft-deck")
    from .models import DefenseDeck
    was_defense = DefenseDeck.objects.filter(player=p, deck=deck).exists()
    name = deck.name
    deck.delete()
    return {"ok": True, "name": name, "was_defense": was_defense, "left": p.decks.count()}


def deck_preview(p: Player, deck: Deck) -> dict:
    lu, _ = _lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    cat = catalog()
    return {"potenciais": card_potentials(cat, lu), "build": forecast_build(cat, lu),
            "reparo": auto_repair_quote(p, deck)}


# --- deck automático -----------------------------------------------------------

def autofill_deck(p: Player, tactic: str = "balanced") -> dict:
    """"Preencher com a coleção" pelo motor (dota86.pve.autofill): slots com ids de Card, sem salvar."""
    if tactic not in R.TACTICS:
        raise GameError("Tática inválida")
    cards = list(p.cards.order_by("pk"))
    rows = [(c.kind, c.card_id, c.rarity, c.durability, c.durability_max) for c in cards]
    # parcial (PLAN-DOTA86-013 D4): lane sem pro ou herói fica vazia e o guia mostra o que falta
    if not any(c.kind in ("pro", "hero") for c in cards):
        raise GameError("Sua coleção ainda não tem pro-players nem heróis: abra o pacote inicial na Loja")
    _, keys = pve.autofill(catalog(), rows, tactic, partial=True)
    pk = lambda i: cards[i].pk if i is not None else None    # noqa: E731
    slots = [{"position": pos, "pro": pk(k["pro"]), "hero": pk(k["hero"]),
              "starting": [cards[i].pk for i in k["starting"]], "items": [cards[i].pk for i in k["items"]]}
             for pos, k in keys["slots"].items()]
    team = cards[keys["team"]].pk if keys["team"] is not None else None
    return {"tactic": tactic, "team_card": team, "slots": slots}


def fill_items(p: Player, tactic: str, slots: list[dict]) -> list[dict]:
    """Montador: refaz só os itens, mantendo pro-player e herói de cada lane."""
    if tactic not in R.TACTICS:
        raise GameError("Tática inválida")
    cards = list(p.cards.order_by("pk"))
    index = {c.pk: i for i, c in enumerate(cards)}
    fixed = {int(s["position"]): (index.get(s.get("pro")), index.get(s.get("hero"))) for s in slots}
    if set(fixed) != set(R.POSITIONS) or all(h is None for _, h in fixed.values()):
        raise GameError("Escolha os heróis das lanes antes de preencher os itens")
    rows = [(c.kind, c.card_id, c.rarity, c.durability, c.durability_max) for c in cards]
    _, keys = pve.autofill(catalog(), rows, tactic, partial=True, fixed=fixed)
    return [{"position": pos, "starting": [cards[i].pk for i in k["starting"]], "items": [cards[i].pk for i in k["items"]]}
            for pos, k in keys["slots"].items()]


# --- PvE: circuito em escada (SPEC-DOTA86-005) -----------------------------------

def circuits(p: Player) -> dict:
    """Circuitos, etapas (bot, poder, alvo, recompensas) e o progresso do jogador."""
    cat = catalog()
    out = []
    for c in pve.CIRCUITS:
        pts, frags = E.PVE_FIRST_CLEAR[c.id]
        chests, cfrags = E.PVE_CIRCUIT_CLEAR[c.id]
        stages = []
        for n in range(1, pve.STAGE_COUNT + 1):
            if pve.stage_info(n)[0] is not c:
                continue
            b = pve.bot_summary(cat, n)
            b["status"] = "cleared" if n <= p.pve_cleared else "next" if n == p.pve_cleared + 1 else "locked"
            stages.append(b)
        out.append({"id": c.id, "name": c.name, "stages": stages, "wear": c.id not in R.PVE_NO_WEAR_CIRCUITS,
                    "first_clear": {"points": pts, "fragments": frags},
                    "circuit_clear": {"chests": chests, "fragments": cfrags},
                    "cleared": all(s["status"] == "cleared" for s in stages)})
    return {"cleared": p.pve_cleared, "total": pve.STAGE_COUNT, "circuits": out}


@transaction.atomic
def battle_pve(player_id: int, deck_id: int, stage: int) -> Match:
    """Partida do circuito PvE. Conta playtester (PLAN-DOTA86-011): partida casual, sem trava de etapa, que não
    gasta nem paga nada (PC2); guarda o trace do motor e o que uma conta normal teria ganho (PC3)."""
    p = _locked(player_id)
    casual = playtest.is_casual(p)
    from . import achievements as AC
    AC.require(p, AC.A.PVE)                 # Modo Carreira abre com a conquista "Primeiro deck"
    if not 1 <= stage <= pve.STAGE_COUNT:
        raise GameError("Etapa inexistente")
    if stage > p.pve_cleared + 1 and not casual:
        raise GameError("Etapa bloqueada: vença a etapa anterior")
    circuit = pve.stage_info(stage)[0]
    deck = Deck.objects.get(pk=deck_id, owner=p)
    repaired = 0 if casual else run_auto_repair(p, deck)
    lu, mapping = _lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    seed = _rng.randrange(1 << 31)
    bot = pve.stage_bot(catalog(), stage)
    res = play_match(catalog(), lu, bot, seed=seed, trace=casual)
    won = res.winner == "A"
    name = f"{bot.name} · {catalog().teams[bot.team_id].name}" if bot.team_id else bot.name

    # o que esta partida paga numa conta normal (calculado antes de aplicar; na casual vira só informação)
    pay = _payout(p, won, res)
    vip, full, points, frags, xp = pay["vip"], pay["full_reward"], pay["points"], pay["fragments"], pay["pro_xp"]
    first = won and stage == p.pve_cleared + 1
    repeat = stage <= p.pve_cleared        # etapa já vencida: a janela toca a versão curta (SPEC-DOTA86-045)
    fm = E.VIP_FIRST_CLEAR_MULT if vip else 1.0
    first_clear = dict(zip(("points", "fragments"), (round(x * fm) for x in E.PVE_FIRST_CLEAR[circuit.id]))) if first else None

    if casual:
        would = {"points": points, "fragments": frags, "pro_xp": xp, "full_reward": full}
        if first_clear:
            would["first_clear"] = first_clear
        if first and pve.is_circuit_final(stage):
            chests, cf = E.PVE_CIRCUIT_CLEAR[circuit.id]
            would["circuit_clear"] = {"circuit": circuit.name, "chests": chests, "fragments": cf}
        # valores reais zerados (o fim de partida atual lê estas chaves); a PT3 mostra o "teria ganho"
        rewards = {"casual": True, "would_get": would, "points": 0, "fragments": 0, "pro_xp": 0,
                   "full_reward": False, "worn_cards": [], "vip": vip, **({"repeat": True} if repeat else {})}
        Ledger.objects.create(player=p, action="playtest_match", points_after=p.points, fragments_after=p.fragments,
                              detail={"seed": seed, "won": won, "stage": stage})
        return Match.objects.create(owner=p, deck=deck, mode="pve", stage=stage, opponent=name[:80], seed=seed,
                                    won=won, reason=res.reason, ended_phase=res.ended_phase, log=res.log,
                                    replay=res.replay(), rewards=rewards, casual=True, trace=res.trace)

    # desgaste: só itens comprados (PLAN-002 Q5); o tutorial pode não gastar (R.PVE_NO_WEAR_CIRCUITS)
    worn = _wear(res, mapping) if circuit.id not in R.PVE_NO_WEAR_CIRCUITS else []
    rewards = _apply_payout(p, deck, pay, worn, "match_reward", seed=seed, won=won, stage=stage)
    if repeat:
        rewards["repeat"] = True
    if repaired:
        rewards["auto_repair"] = repaired

    # progressão: 1ª vitória na etapa (uma vez por conta, fora do limite diário) e fecho do circuito
    if first:
        p.pve_cleared = stage
        _move(p, "pve_first_clear", points=first_clear["points"], fragments=first_clear["fragments"], stage=stage)
        rewards["first_clear"] = first_clear
        if pve.is_circuit_final(stage):
            chests, cf = E.PVE_CIRCUIT_CLEAR[circuit.id]
            cards = [c for _ in range(chests) for c in _draw_chest(p)]
            _move(p, "pve_circuit_clear", fragments=cf, circuit=circuit.id, chests=chests)
            rewards["circuit_clear"] = {"circuit": circuit.name, "chests": chests, "fragments": cf,
                                        "cards": [c.pk for c in cards]}
            if circuit.id == pve.CIRCUITS[0].id and not p.vip_trial_used:   # cortesia ao fechar o Amador
                start = max(timezone.now(), p.subscriber_until or timezone.now())
                p.subscriber_until = start + timedelta(days=E.VIP_TRIAL_DAYS)
                p.vip_trial_used = True
                p.save(update_fields=["subscriber_until", "vip_trial_used"])
                Ledger.objects.create(player=p, action="vip_trial", points_after=p.points,
                                      fragments_after=p.fragments, detail={"days": E.VIP_TRIAL_DAYS})
                rewards["vip_trial_days"] = E.VIP_TRIAL_DAYS
    return Match.objects.create(owner=p, deck=deck, mode="pve", stage=stage, opponent=name[:80], seed=seed,
                                won=won, reason=res.reason, ended_phase=res.ended_phase, log=res.log, replay=res.replay(),
                                rewards=rewards)


def _payout(p: Player, won: bool, res) -> dict:
    """O que uma partida (PvE ou PvP) paga numa conta normal. PvE e PvP dividem o limite diário (SPEC-008 Q3)."""
    vip = p.is_subscriber
    full = p.full_reward_matches < E.limits(vip)["full_reward_matches"]
    mult = (1.0 if full else E.AFTER_CAP_MULT) * E.reward_mult(vip)     # VIP: +50% (PLAN-DOTA86-007)
    points = round((E.POINTS_WIN if won else E.POINTS_LOSS) * mult)
    frags = 0
    if won:   # Fragmentos de desempenho seguem o mesmo limite diário dos Pontos
        frags = round((E.FRAGMENTS_WIN + (E.FRAGMENTS_THRONE_BONUS if res.throne_before_late else 0)) * mult)
    xp = round((E.PRO_XP_WIN if won else E.PRO_XP_LOSS) * mult)
    return {"vip": vip, "full_reward": full, "points": points, "fragments": frags, "pro_xp": xp}


def _wear(res, mapping) -> list[int]:
    """Desgaste do lado A: só itens comprados na partida (PLAN-002 Q5, D13)."""
    worn = []
    for pos, b in res.bought["A"].items():
        for lst in ("starting", "items"):
            for idx in b[lst]:
                c = mapping[(pos, lst, idx)]
                c.durability = max(0, c.durability - R.DURABILITY_PER_MATCH)
                c.save(update_fields=["durability"])
                worn.append(c.pk)
    return worn


def _apply_payout(p: Player, deck: Deck, pay: dict, worn: list[int], action: str, **detail) -> dict:
    """Aplica o pagamento da partida: contador diário, XP dos pros do deck e Ledger. Devolve o `rewards`."""
    p.full_reward_matches += 1
    for pos in R.POSITIONS:
        pro = Card.objects.select_for_update().get(pk=next(s["pro"] for s in deck.slots if int(s["position"]) == pos))
        _add_xp(pro, pay["pro_xp"])
    rewards = {"points": pay["points"], "fragments": pay["fragments"], "full_reward": pay["full_reward"],
               "worn_cards": worn, "pro_xp": pay["pro_xp"], "vip": pay["vip"]}
    if not pay["vip"]:     # o que o VIP teria ganhado nesta partida (mostrado no fim da partida)
        rewards["vip_would_get"] = {"points": round(pay["points"] * E.VIP_REWARD_MULT),
                                    "fragments": round(pay["fragments"] * E.VIP_REWARD_MULT)}
    _move(p, action, points=pay["points"], fragments=pay["fragments"], **detail)
    return rewards


def _add_xp(card: Card, xp: int) -> None:
    card.xp += xp
    card.level = E.level_from_xp(card.xp, R.MAX_LEVEL)
    card.save(update_fields=["xp", "level"])


@transaction.atomic
def train(player_id: int, card_pk: int, fragments: int) -> dict:
    """Treino na loja de combate: Fragmentos viram XP do pro, com limite diário por pro."""
    p = _locked(player_id)
    c = _owned(p, [card_pk])[0]
    if c.kind != "pro":
        raise GameError("Só pro-players treinam")
    if fragments <= 0:
        raise GameError("Informe quantos Fragmentos gastar")
    today = timezone.localdate()
    if c.trained_day != today:
        c.trained_day, c.trained_today = today, 0
    xp = fragments * E.TRAINING_XP_PER_FRAGMENT
    cap = E.limits(p.is_subscriber)["training_xp"]
    if c.trained_today + xp > cap:
        raise GameError(f"Limite diário de treino: {cap - c.trained_today} XP restantes")
    _move(p, "train", fragments=-fragments, card_id=c.card_id, xp=xp)
    c.trained_today += xp
    c.save(update_fields=["trained_day", "trained_today"])
    _add_xp(c, xp)
    return {"xp": c.xp, "level": c.level}


@transaction.atomic
def train_batch(player_id: int, deck_id: int, fragments: int, expected_cost: int) -> dict:
    """Treina de uma vez os pro-players de um deck (Treino em grupo): mesmo custo e limite de `train`; quem passaria
    do limite do dia fica de fora. Tudo ou nada, com o orçamento confirmado."""
    p = _locked(player_id)
    deck = Deck.objects.filter(owner=p, pk=deck_id).first()
    if deck is None:
        raise GameError("Deck inexistente")
    if fragments <= 0:
        raise GameError("Informe quantos Fragmentos gastar")
    today, xp, cap = timezone.localdate(), fragments * E.TRAINING_XP_PER_FRAGMENT, E.limits(p.is_subscriber)["training_xp"]
    fit = [c.pk for c in Card.objects.filter(owner=p, kind="pro", pk__in=deck.card_ids()).order_by("pk")
           if (c.trained_today if c.trained_day == today else 0) + xp <= cap]
    if not fit:
        raise GameError("Nenhum pro-player deste deck pode treinar essa quantia hoje")
    if fragments * len(fit) != expected_cost:
        raise GameError("O custo mudou; confira o novo orçamento")
    for pk in fit:
        train(player_id, pk, fragments)
    return {"trained": len(fit), "cost": expected_cost}


@transaction.atomic
def quick_sell(player_id: int, card_pk: int) -> int:
    """Quick sell (SPEC-DOTA86-028): desmonta uma repetida sem janela, por isso as guardas ficam aqui."""
    p = _locked(player_id)
    c = _owned(p, [card_pk], free=True)[0]
    if not Card.objects.filter(owner=p, kind=c.kind, card_id=c.card_id, forged=False).exclude(pk=c.pk).exists():
        raise GameError("É a sua última cópia: use o modo Desmontar da Coleção")
    return dismantle(player_id, [c.pk])


def deck_power(p: Player, deck: Deck) -> float:
    lu, _ = _lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    return effective_power(catalog(), lu)
