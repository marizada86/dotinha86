"""Serviços do M1 (SPEC-DOTA86-004). Toda regra vem do motor: dota86.rules e dota86.economy."""
from __future__ import annotations

import random
import re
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
from dota86.builds import compatible, sale_problems, slot_problems
from dota86.catalog import CatalogError, item_fits_build_list, load_catalog
from dota86.forecast import build_sequence, card_potentials, forecast_build
from dota86.match import play_match
from dota86.model import ItemInstance, Lineup, Slot
from dota86.power import effective_power, pro_level_cap, slot_power, synergy

from . import market_feed, playtest
from .models import Card, Deck, ItemDiscovery, Ledger, Match, Player, SetClaim

_rng = random.SystemRandom()
NEXT_RARITY = dict(zip(R.RARITIES, R.RARITIES[1:]))


class GameError(Exception):
    """Erro de regra mostrado ao jogador."""


@lru_cache(maxsize=1)
def catalog():
    return load_catalog()


# --- jogador, dia e ledger ---------------------------------------------------

def singles_window_bounds(local_now):
    start_hour = local_now.hour // E.SINGLES_RESET_HOURS * E.SINGLES_RESET_HOURS
    start = local_now.replace(hour=start_hour, minute=0, second=0, microsecond=0)
    return start, start + timedelta(hours=E.SINGLES_RESET_HOURS)


def _roll_day(p: Player, local_now=None) -> None:
    """Zera os contadores que venceram: os do dia à meia-noite; os pacotes avulsos a cada janela de 8 h."""
    local_now = local_now if local_now is not None else timezone.localtime()
    today, window = local_now.date(), local_now.hour // E.SINGLES_RESET_HOURS
    if p.day != today or p.singles_window != window:
        p.singles_window, p.singles_bought = window, 0
    if p.day != today:
        p.day = today
        p.full_reward_matches = p.chests_bought = p.free_chests_claimed = p.forges_today = 0


def _move(p: Player, action: str, points: int = 0, fragments: int = 0, **detail) -> None:
    from .missions import grant_daily

    if p.points + points < 0:
        raise GameError("Pontos insuficientes")
    if p.fragments + fragments < 0:
        raise GameError("Fragmentos insuficientes")
    p.points += points
    p.fragments += fragments
    p.save()
    event = Ledger.objects.create(player=p, action=action, points_delta=points, fragments_delta=fragments,
                                  points_after=p.points, fragments_after=p.fragments, detail=detail)
    grant_daily(p, event)


def _locked(player_id: int) -> Player:
    p = Player.objects.select_for_update().get(pk=player_id)
    _roll_day(p)
    return p


def new_player_career_progress() -> dict:
    """Estado de carreira inicial vigente para uma conta realmente nova."""
    return {
        "version": 1,
        "region": None,           # região ativa da Carreira (PLAN-DOTA86-069)
        "pro_net": {},            # região → desafios do Pro Net vencidos nela
        "pro_net_cleared": 0,     # maior desafio já vencido na conta: prêmio de cada um uma vez só
        "regional_cleared": 0,    # maior desafio de Campeonato Regional já vencido: prêmio uma vez por conta
        "tracks": {},             # fase → desafios vencidos (PLAN-DOTA86-070)
        "competition_clears": [],
        "legacy_migrated": False,
    }


@transaction.atomic
def ensure_player(user) -> Player:
    p, created = Player.objects.get_or_create(user=user)
    if not p.career_progress:
        # Contas que já existiam ao introduzir B-003 preservam o histórico linear e pulam o prólogo novo.
        # Os cursores regionais ficam em zero: o progresso antigo não identifica uma região.
        p.career_progress = new_player_career_progress() if created else {
            **new_player_career_progress(), "pro_net_cleared": 40, "legacy_migrated": True,
        }
        p.save(update_fields=["career_progress"])
    if created:
        # A conta nasce sem cartas, com o pacote inicial para abrir na Loja (PLAN-DOTA86-012) e o kit do
        # colecionador para completar o deck no dia 1 (PLAN-DOTA86-013 D2)
        p.starter_chests_left = E.STARTER_CHESTS
        p.save(update_fields=["starter_chests_left"])
        Ledger.objects.create(player=p, action="starter_pack", points_after=0, fragments_after=0,
                              detail={"chests": E.STARTER_CHESTS})
        _move(p, "starter_kit", points=E.STARTER_KIT_POINTS, fragments=E.STARTER_KIT_FRAGMENTS)
    return p


def _give(p: Player, cards, *, market_origin="") -> list[Card]:
    given = [_new_card(p, kind, cid, rarity, market_origin=market_origin) for kind, cid, rarity in cards]
    market_feed.record(p, given, market_origin)       # Feed de drops (PLAN-080): nunca derruba o baú
    return given


# --- cartas ------------------------------------------------------------------

def _new_card(p: Player, kind: str, card_id: str, rarity: str, forged: bool = False, *,
              durability_max: int | None = None, market_origin: str = "") -> Card:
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
                               durability_max=durability_max, forged=forged, market_origin=market_origin)


def _pool(kind_key: str) -> list[str]:
    cat = catalog()
    return {
        "item_complete": sorted(i for i, it in cat.items.items() if it.tier == "complete"),
        "item_initial": sorted(i for i, it in cat.items.items() if it.tier == "initial"),
        "hero": sorted(cat.heroes), "pro": sorted(cat.pros), "team": sorted(cat.teams),
    }[kind_key]


def _pity(p: Player, cards: list[tuple], *, item_only: bool = False) -> list[tuple]:
    """Sorte acumulada (PLAN-DOTA86-019 B-002): a garantia vira a 1ª carta do baú; os contadores contam as cartas
    do baú. Anota no lançamento do baú (o último do jogador) quando a garantia foi usada.
    `item_only`: baú que só traz itens (Baú de Itens); nele a carta garantida continua item."""
    rarities, counters, forced = E.pity_apply([c[2] for c in cards], {"epic": p.pity_epic, "legendary": p.pity_legendary})
    if forced and E.PITY_NO_ITEM and not item_only and cards and cards[0][0] == "item":
        # a carta garantida não pode ser item (PLAN-024 F1): vira pro, herói ou time, com a raridade garantida
        kind = E.draw_non_item_kind(_rng)
        cards = [(kind, _rng.choice(_pool(kind)), cards[0][2]), *cards[1:]]
    p.pity_epic, p.pity_legendary = counters["epic"], counters["legendary"]
    p.save(update_fields=["pity_epic", "pity_legendary"])
    if forced:
        last = Ledger.progress(p).order_by("-pk").first()
        if last and last.action.startswith("chest_"):       # baús do PvE pagam depois do sorteio: sem anotação
            last.detail = {**last.detail, "pity": forced}
            last.save(update_fields=["detail"])
    return [(k, cid, r) for (k, cid, _), r in zip(cards, rarities)]


def _draw_chest(p: Player, count: int = E.CHEST_CARDS, *, market_origin="") -> list[Card]:
    slots = E.draw_chest_slots(_rng, count)
    cards = [("item" if key.startswith("item") else key, _rng.choice(_pool(key)), rarity) for key, rarity in slots]
    return _give(p, _pity(p, cards), market_origin=market_origin)


def _in_decks(p: Player) -> set[int]:
    ids = set()
    for d in p.decks.all():
        ids |= d.card_ids()
    return ids


BROKEN_TTL = timedelta(hours=24)   # prazo para consertar um item quebrado antes de ele sumir (PLAN-DOTA86-063)
BUILD_QUEUES = ("starting", "mid_items", "items")


def set_durability(c: Card, value: int, now=None) -> None:
    """Único ponto que escreve a durabilidade de um item: chegar a 0 liga o relógio de 24 h; consertar o desliga.
    Não salva: quem chama salva (`durability` e `broken_at`)."""
    c.durability = value
    if value <= 0:
        c.broken_at = c.broken_at or (now or timezone.now())
    else:
        c.broken_at = None


def broken_until(c: Card):
    return c.broken_at + BROKEN_TTL if c.kind == "item" and c.broken_at else None


def strip_from_decks(p: Player, pks) -> None:
    """Tira as cartas dos decks do jogador (item que quebrou). A defesa do Competitivo é um retrato congelado e não muda."""
    gone = set(pks)
    for deck in p.decks.select_for_update():
        changed = False
        for slot in deck.slots:
            for queue in BUILD_QUEUES:
                kept = [pk for pk in slot.get(queue, []) if pk not in gone]
                if len(kept) != len(slot.get(queue, [])):
                    slot[queue], changed = kept, True
        if changed:
            deck.save(update_fields=["slots", "updated"])


def expire_broken(p: Player | None = None, now=None) -> int:
    """Apaga os itens quebrados há 24 h ou mais (de um jogador, ou de todos) e registra no Ledger. Devolve quantos."""
    now = now or timezone.now()
    due = Card.objects.filter(kind="item", broken_at__isnull=False, broken_at__lte=now - BROKEN_TTL)
    if p is not None:
        due = due.filter(owner=p)
    total = 0
    for owner_id in sorted(set(due.values_list("owner_id", flat=True))):
        with transaction.atomic():
            owner = _locked(owner_id)
            gone = list(Card.objects.select_for_update().filter(
                owner=owner, kind="item", broken_at__isnull=False, broken_at__lte=now - BROKEN_TTL))
            if not gone:
                continue
            strip_from_decks(owner, [c.pk for c in gone])
            Ledger.objects.create(player=owner, action="broken_expired", points_after=owner.points,
                                  fragments_after=owner.fragments,
                                  detail={"cards": [f"{c.card_id}:{c.rarity}" for c in gone]})
            Card.objects.filter(pk__in=[c.pk for c in gone]).delete()
            total += len(gone)
    return total


# --- cartas na defesa (PLAN-DOTA86-067) ------------------------------------------------------------------

def defense_card_ids(p: Player) -> set[int]:
    """Cartas físicas que estão defendendo no Competitivo: não lutam em outro lugar nem podem ser consumidas ou transferidas.
    Defesa antiga sem a lista usa o deck de origem se ele ainda tem as mesmas cartas do retrato; senão não reserva nada
    até ser recolocada (D6)."""
    from .models import DefenseDeck
    d = DefenseDeck.objects.filter(player=p).select_related("deck").first()
    if d is None:
        return set()
    if d.market_card_ids is not None:
        return set(d.market_card_ids)
    if d.deck is None:
        return set()
    ids = {i for i in d.deck.card_ids() if i is not None}
    snap = d.snapshot
    want = [("team", snap.get("team"))] if snap.get("team") else []
    for slot in snap.get("slots", []):
        want += [("pro", slot.get("pro")), ("hero", slot.get("hero"))]
        want += [("item", i[0]) for part in ("starting", "mid_items", "items") for i in slot.get(part, [])]
    have = list(Card.objects.filter(owner=p, pk__in=ids).values_list("kind", "card_id"))
    return ids if sorted(map(str, have)) == sorted(map(str, want)) else set()


def defending_decks(p: Player, decks) -> set[int]:
    """Decks que SÃO a defesa e por isso não aparecem como opção de ataque: o deck de origem enquanto ainda usa alguma
    carta defendendo, e qualquer deck feito só de cartas defendendo. Deck com apenas parte das cartas continua na lista,
    com aviso e contorno."""
    from .models import DefenseDeck
    used = defense_card_ids(p)
    if not used:
        return set()
    source = DefenseDeck.objects.filter(player=p).values_list("deck_id", flat=True).first()
    out = set()
    for d in decks:
        ids = {i for i in d.card_ids() if i is not None}
        if ids and (ids <= used or (d.pk == source and ids & used)):
            out.add(d.pk)
    return out


def _card_name(c: Card) -> str:
    cat = catalog()
    table = {"item": cat.items, "hero": cat.heroes, "pro": cat.pros, "team": cat.teams}.get(c.kind, {})
    return getattr(table.get(c.card_id), "name", c.card_id)


def require_out_of_defense(p: Player, ids) -> None:
    """Recusa o combate se alguma carta pedida está na defesa (D2), dizendo quais."""
    used = defense_card_ids(p) & {i for i in ids if i is not None}
    if not used:
        return
    names = [_card_name(c) for c in Card.objects.filter(owner=p, pk__in=used).order_by("kind", "pk")]
    more = f" e mais {len(names) - 3}" if len(names) > 3 else ""
    raise GameError(f"Cartas na defesa não lutam: {', '.join(names[:3])}{more}. Tire a defesa no Competitivo ou use outras cartas.")


def draft_card_ids(team_card_id, slots) -> set[int]:
    ids = {team_card_id}
    for s in slots:
        ids |= {s.get("pro"), s.get("hero")}
        for queue in R.BUILD_LISTS:
            ids |= set(s.get(queue, []))
    return {i for i in ids if i is not None}


def _owned(p: Player, ids, *, free: bool = False) -> list[Card]:
    ids = list(ids)
    cards = list(Card.objects.select_for_update().filter(owner=p, pk__in=ids))
    if len(cards) != len(set(ids)) or len(set(ids)) != len(ids):
        raise GameError("Carta inexistente, repetida ou de outro jogador")
    if any(c.market_reserved for c in cards):
        raise GameError("Carta reservada em leilão")
    if free and _in_decks(p) & set(ids):
        raise GameError("Carta em uso num deck; tire do deck antes")
    if free and defense_card_ids(p) & set(ids):        # consumir ou vender carta que está defendendo (PLAN-DOTA86-067 D4)
        raise GameError("Carta na defesa; tire a defesa antes")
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
        return _give(p, chests.starter_chest(catalog(), _rng, index, owned), market_origin="starter")
    if source == "themed":
        try:
            pool = chests.themed_pool(catalog(), theme, position)
        except ValueError as e:
            raise GameError("Baú temático inválido") from e
        if p.chests_bought >= E.limits(p.is_subscriber)["chests"]:
            raise GameError("Limite diário de baús atingido")
        p.chests_bought += 1
        _move(p, "chest_themed", points=-E.THEMED_CHEST_PRICE, theme=theme, position=position)
        cards = chests.themed_chest(catalog(), _rng, theme, position)
        return _give(p, _pity(p, cards, item_only=all(kind == "item" for kind, _ in pool)), market_origin="shop")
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
    elif source == "mission":
        if p.mission_chests <= 0:
            raise GameError("Nenhum baú de missão disponível")
        p.mission_chests -= 1
        cost = 0
    else:
        raise GameError("Origem de baú inválida")
    bonus = chests.draw_chest_bonus(chests.pools(catalog()), _rng)
    detail = {"bonus_card": dict(zip(("kind", "card_id", "rarity"), bonus))} if bonus else {}
    _move(p, f"chest_{source}", points=-cost, **detail)
    cards = _draw_chest(p, E.SHOP_CHEST_CARDS, market_origin="shop")
    if bonus:
        cards.append(_new_card(p, *bonus, market_origin="shop"))
        market_feed.record(p, cards[-1:], "shop")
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
    opened = Ledger.progress(p).filter(action__in=["chest_starter", "chest_free", "chest_paid", "chest_themed",
                                                  "chest_mission"]).count()
    circuit = Ledger.progress(p).filter(action="pve_circuit_clear").values_list("detail", flat=True)
    return opened + sum((d or {}).get("chests", 0) for d in circuit)


def perk_progress(p: Player) -> dict:
    """Quanto a conta já fez de cada uso que as Melhorias pedem, lido do Ledger (usos antigos contam)."""
    have = dict.fromkeys(("items_repaired", "pairs_fused", "pairs_by_hand", "cards_dismantled", "forges", "trainings",
                          "confirmed_actions"), 0)
    confirmed = ("chest_paid", "chest_themed", "single_card", "fuse_batch", "dismantle", "burn", "auto_repair")
    rows = Ledger.progress(p).filter(action__in=["repair", "fuse", "forge", "train", *confirmed])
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
    days = {timezone.localtime(t).date() for t in Ledger.progress(p).filter(action="chest_free").values_list("created", flat=True)}
    return {"chests_opened": chests_opened(p), "has_repair_all": int("repair_all" in owned),
            "free_chest_days": len(days), "decks_saved": p.decks_saved,
            "items_for_auto": have["items_repaired"] if "repair_all" in owned else 0,
            "has_deck": int(p.decks.exists()), "battles_watched": p.matches.filter(watched=True).count(),
            "wheel_spins": Ledger.progress(p).filter(action="wheel_spin").count(), **have}


def deck_slots(p: Player) -> int:
    return P.DECK_SLOTS_MAX if p.playtester else (p.deck_slots or 1)


def mark_watched(p: Player, match_id: int) -> dict:
    """A janela avisa que a batalha tocou até o fim (conta para a Melhoria Batalha rápida). Cada partida conta uma vez."""
    done = Match.objects.filter(
        pk=match_id, owner=p, mode__in=["pve", "career", "pvp"], casual=False, replay__version=2,
    ).update(watched=True)
    if not done:
        raise GameError("Partida inexistente")
    return {"watched": p.matches.filter(watched=True).count()}


def mark_seen(p: Player, match_id: int) -> dict:
    """O jogador viu o resultado (até o fim, pulando ou abrindo direto no fim): esta partida e as anteriores deixam de ser
    cobradas como "não vista", em qualquer aparelho. Não conta como batalha assistida (essa é `mark_watched`)."""
    if not p.matches.filter(pk=match_id).exists():
        raise GameError("Partida inexistente")
    since = timezone.now() - UNSEEN_WINDOW
    old = list(p.matches.filter(pk__lte=match_id, watched=False, created__gte=since, rewards__result_seen__isnull=True))
    for m in old:
        m.rewards = {**m.rewards, "result_seen": True}
    Match.objects.bulk_update(old, ["rewards"])
    return {"seen": len(old)}


UNSEEN_WINDOW = timedelta(hours=24)        # "batalha não vista": só as partidas das últimas 24 h
UNSEEN_MAX = 3
NONCE_RE = re.compile(r"^[A-Za-z0-9_-]{8,40}$")


def play_once(player_id: int, nonce, play):
    """Idempotência do POST de partida (PLAN-DOTA86-062 D): com o mesmo `nonce` o servidor devolve a partida já gravada,
    sem cobrar, gastar nem pagar de novo. Sem `nonce` joga como antes. O jogador fica travado durante a checagem,
    então dois pedidos iguais ao mesmo tempo viram uma partida só."""
    if nonce is None or nonce == "":
        return play()
    if not isinstance(nonce, str) or not NONCE_RE.match(nonce):
        raise GameError("Chave de partida inválida")
    with transaction.atomic():
        p = _locked(player_id)
        done = Match.objects.filter(owner=p, nonce=nonce).first()
        if done:
            return done
        m = play()
        m.nonce = nonce
        m.save(update_fields=["nonce"])
        return m


def unseen_matches(p: Player, now=None) -> list[dict]:
    """Partidas contadas cuja batalha o jogador ainda não viu até o fim (janela fechada, aba fechada, resposta perdida).
    Não traz o resultado, para o aviso não dar spoiler. Partida de teste (casual) e partida sem replay por lutas ficam de fora."""
    now = now or timezone.now()
    qs = p.matches.filter(mode__in=["pve", "career", "pvp"], casual=False, watched=False, replay__version=2,
                          created__gte=now - UNSEEN_WINDOW, rewards__result_seen__isnull=True).order_by("-created")[:UNSEEN_MAX]
    return [{"id": m.pk, "opponent": m.opponent, "mode": m.mode, "stage": m.stage, "created": m.created.isoformat()} for m in qs]


def require_perk(p: Player, perk_id: str) -> None:
    """Trava das ações em lote (SPEC-DOTA86-027). Vale na API; as regras internas seguem chamando os serviços."""
    if perk_id not in owned_perks(p):
        raise GameError(f"Libere a Melhoria {P.PERKS[perk_id]['name']} na aba Bancada da Oficina")


def owned_perks(p: Player) -> list[str]:
    """Playtester tem todas (PLAN-DOTA86-024 Q21)."""
    return sorted(k for k in P.PERKS if p.playtester or k in (p.perks or []))


def perk_visible(perk_id: str) -> bool:
    return (perk_id in P.PERKS and "pack" not in P.PERKS[perk_id] and not P.PERKS[perk_id].get("retired")
            and (perk_id != "wheel_multi" or settings.DOTA86_WHEEL_ON))


def perk_taken(p: Player, perk_id: str) -> bool:
    """Não há mais o que comprar: já tem (playtester tem todas) ou, nas vagas de deck, chegou ao máximo."""
    return deck_slots(p) >= P.DECK_SLOTS_MAX if perk_id == "deck_slots" else perk_id in owned_perks(p)


def pack_taken(p: Player, pack_id: str) -> bool:
    """O pacote já está completo: todas as Melhorias dele são da conta (playtester tem todas)."""
    return set(P.PACKS[pack_id]) <= set(owned_perks(p))


def grant_pack(p: Player, pack_id: str) -> list[str]:
    """Entrega de um pacote pago; quem chama já travou a conta e conferiu `pack_taken`. Só acrescenta o que falta,
    então o que veio por Fragmentos, Marizetes ou desbloqueio pelo jogo fica como estava."""
    have = set(p.perks or [])
    missing = [k for k in P.PACKS[pack_id] if k not in have]
    p.perks = [*(p.perks or []), *missing]
    p.save(update_fields=["perks"])
    return missing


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
    from .vip_shop import migrated

    owned, have = set(owned_perks(p)), perk_progress(p)
    slots = deck_slots(p)
    owned = (owned - {"deck_slots"}) | ({"deck_slots"} if slots >= P.DECK_SLOTS_MAX else set())
    paid = settings.WALLET_ENABLED and settings.WALLET_PERKS_ENABLED and not p.playtester
    return [{"id": k, "name": v["name"], "family": v["family"], "description": v["description"],
             "marizetes": P.MARIZETE_PRICE if paid and k not in owned and not migrated(P.product_id(k)) else None,
             "product": P.product_id(k),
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
    p = Player.objects.select_for_update().get(pk=player_id)
    local_now = timezone.localtime()
    _roll_day(p, local_now)
    start, end = singles_window_bounds(local_now)
    cat = catalog()
    valid = {"pro": cat.pros, "hero": cat.heroes, "team": cat.teams, "item": cat.items}.get(kind, {})
    if card_id not in valid:
        raise GameError("Carta inexistente")
    if kind in ("pro", "team") and card_id not in single_allowed(p)[kind]:  # PLAN-DOTA86-074 D4
        raise GameError(f"Para comprar {valid[card_id].name}, vença primeiro no Modo Carreira")
    if (kind, card_id) in single_purchases(p, start, end):
        raise GameError("Você já comprou esta carta nesta janela")
    if p.singles_bought >= E.limits(p.is_subscriber)["singles"]:
        raise GameError("Limite de pacotes avulsos nesta janela atingido")
    p.singles_bought += 1
    _move(p, "single_card", points=-E.SINGLE_CARD_PRICE, kind=kind, card_id=card_id, single_window=start.isoformat())
    return _new_card(p, kind, card_id, "common", market_origin="shop")


def single_purchases(p, start, end):
    legacy = Q(detail__single_window__isnull=True, created__gte=start, created__lt=end)
    purchases = (Ledger.progress(p).filter(action="single_card").filter(Q(detail__single_window=start.isoformat()) | legacy)
                 .values_list("detail__kind", "detail__card_id"))
    return {(kind, card_id) for kind, card_id in purchases if isinstance(kind, str) and isinstance(card_id, str)}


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
    return _carry_training(_new_card(p, ca.kind, ca.card_id, nxt, durability_max=dmax), ca, cb)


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
        out.append(_carry_training(_new_card(p, ca.kind, ca.card_id, nxt, durability_max=dmax), ca, cb))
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
    expire_broken(p)
    target = _owned(p, [target_id])[0]
    burned = _owned(p, [burned_id], free=True)[0]
    if target.pk == burned.pk or target.kind != "item" or burned.kind != "item":
        raise GameError("Queima: alvo e carta queimada precisam ser itens diferentes")
    cap = target.durability_max
    new = min(cap, target.durability + burned.durability)
    repaired = new - target.durability
    set_durability(target, new)
    target.save()
    burned.delete()
    _move(p, "burn", target=target.card_id, repaired=repaired)
    return repaired


def _repair_cost(c: Card) -> int:
    return (c.durability_max - c.durability) * E.REPAIR_FRAGMENTS_PER_POINT


@transaction.atomic
def repair(player_id: int, card_pk: int) -> int:
    p = _locked(player_id)
    expire_broken(p)
    c = _owned(p, [card_pk])[0]
    if c.kind != "item":
        raise GameError("Só itens têm durabilidade")
    cost = _repair_cost(c)
    if cost == 0:
        return 0
    _move(p, "repair", fragments=-cost, card_id=c.card_id)
    set_durability(c, c.durability_max)
    c.save()
    return cost


REPAIR_BATCH_MAX = 60               # itens por pedido de reparo em lote (PLAN-DOTA86-022 U3)
BURN_BATCH_MAX = 30                 # queimas por pedido


@transaction.atomic
def repair_batch(player_id: int, ids: list[int], expected_cost: int, *, favorites_only: bool = False) -> int:
    """Repara vários itens num só pedido, com o orçamento confirmado: o custo é a soma de cada item (o mesmo de `repair`)
    e um só lançamento no Ledger. Se algo mudou desde o orçamento, nada é cobrado."""
    p = _locked(player_id)
    expire_broken(p)
    ids = list(dict.fromkeys(ids))
    if not ids:
        raise GameError("Nenhum item para reparar")
    if len(ids) > REPAIR_BATCH_MAX:
        raise GameError(f"No máximo {REPAIR_BATCH_MAX} itens por vez")
    cards = _owned(p, ids)
    if any(c.kind != "item" for c in cards):
        raise GameError("Só itens têm durabilidade")
    if favorites_only:
        favorites = set(p.favorite_items)
        if any(c.forged or c.card_id not in favorites for c in cards):
            raise GameError("O lote só pode incluir itens favoritos que não vieram da Forja")
    worn = [c for c in cards if c.durability < c.durability_max]
    cost = sum(_repair_cost(c) for c in worn)
    if cost != expected_cost:
        raise GameError("O custo mudou; confira o novo orçamento")
    if cost:
        _move(p, "repair", fragments=-cost, cards=[c.pk for c in worn])
        for c in worn:
            set_durability(c, c.durability_max)
            c.save()
    return cost


@transaction.atomic
def forge_repair(player_id: int, target_id: int) -> dict:
    """Reparo com a Forja do dia num passo só: forja uma cópia Comum (grátis, conta no limite diário) e a queima no item
    gasto. Usa as duas regras existentes (Forja e queima); a cópia é do próprio item, se ele for forjável, senão do
    primeiro item forjável descoberto."""
    p = _locked(player_id)
    expire_broken(p)
    target = _owned(p, [target_id])[0]
    if target.kind != "item":
        raise GameError("Só itens têm durabilidade")
    if target.durability >= target.durability_max:
        raise GameError("Este item já está inteiro")
    held = real_item_ids(p) & catalog().items.keys()
    if target.card_id in held and forge_price(target.card_id) is not None:
        pick = target.card_id
    else:
        pick = next((i for i in sorted(held) if forge_price(i) is not None), None)
    if pick is None:
        raise GameError("Você precisa ter na coleção um item que a Forja aceite (cópias da Forja não contam)")
    card = _forge(p, pick)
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
    expire_broken(p)
    deck = Deck.objects.get(pk=deck_id, owner=p)
    q = auto_repair_quote(p, deck)
    if q["cost"] != expected_cost:
        raise GameError("O custo mudou; confira o novo orçamento")
    if q["cost"]:
        _move(p, "auto_repair", fragments=-q["cost"], cards=q["cards"])
        for c in Card.objects.select_for_update().filter(pk__in=q["cards"]):
            set_durability(c, c.durability_max)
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
    return E.FORGE_PRICE[item.required_rarity]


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
            "favorite_items": p.favorite_items,
            "vip_cap": E.DAILY_LIMITS["vip"]["forges"], "items": items}


@transaction.atomic
def forge(player_id: int, item_id: str) -> Card:
    p = _locked(player_id)
    return _forge(p, item_id)


@transaction.atomic
def set_item_favorite(player_id: int, item_id: str, favorite: bool) -> list[str]:
    p = _locked(player_id)
    if item_id not in catalog().items or type(favorite) is not bool:
        raise GameError("Favorito inválido")
    if favorite and item_id not in p.favorite_items:
        if not p.cards.filter(kind="item", card_id=item_id).exists():
            raise GameError("Você precisa ter o item na coleção para favoritar")
        p.favorite_items = [*p.favorite_items, item_id]
    elif not favorite:
        p.favorite_items = [item for item in p.favorite_items if item != item_id]
    p.save(update_fields=["favorite_items"])
    return p.favorite_items


@transaction.atomic
def forge_favorites(player_id: int) -> list[Card]:
    p = _locked(player_id)
    remaining = E.limits(p.is_subscriber)["forges"] - p.forges_today
    if remaining <= 0:
        raise GameError("Limite diário de Forja atingido")
    held = real_item_ids(p) & catalog().items.keys()
    eligible = [item for item in dict.fromkeys(p.favorite_items) if item in held and forge_price(item) is not None]
    if not eligible:
        raise GameError("Nenhum favorito disponível para forjar")
    return [_forge(p, item) for item in eligible[:remaining]]


def _forge(p: Player, item_id: str) -> Card:
    if item_id not in catalog().items:
        raise GameError("Item inexistente")
    price = forge_price(item_id)
    if price is None:
        raise GameError("A Forja aceita apenas itens de raridade-base Rara")
    if item_id not in real_item_ids(p):
        raise GameError("Para forjar, você precisa ter o item na coleção (baú, pacote avulso, fusão ou recompensa). "
                        "Cópia da Forja não conta, e quem desmonta ou queima a última cópia perde o direito")
    if p.forges_today >= E.limits(p.is_subscriber)["forges"]:
        raise GameError("Limite diário da Forja atingido")
    p.forges_today += 1
    _move(p, "forge", **{"points" if E.FORGE_CURRENCY == "points" else "fragments": -price}, item=item_id)
    return _new_card(p, "item", item_id, "common", forged=True)


# --- deck --------------------------------------------------------------------

def _draft(p: Player, team_card_id: int | None, slots: list[dict], partial: bool, *, loans=None):
    """Confere as cartas do rascunho (dono, tipo, tier, sem repetir) e monta os Slots do motor.

    partial=True (prévia ao vivo): aceita posições sem pro/herói e devolve só os slots que já têm herói, com o
    pro opcional (a previsão de build não usa o pro). Retorna (carta de time, slots do motor, mapa → Card).
    """
    cat = catalog()
    ids = [team_card_id] if team_card_id else []
    for s in slots:
        ids += [x for x in (s.get("pro"), s.get("hero")) if x]
        for queue in R.BUILD_LISTS:
            items = s.get(queue, [])
            if not isinstance(items, list) or any(type(item) is not int for item in items):
                raise GameError("Fila de itens inválida")
            ids.extend(items)
    cards = {c.pk: c for c in Card.objects.filter(owner=p, pk__in=ids, market_reserved=False)}
    if loans:
        cards.update({pk: loans[pk] for pk in ids if pk in loans})
    if len(ids) != len(set(ids)):
        raise GameError("A mesma carta não pode estar duas vezes no deck")
    if set(ids) - set(cards):
        raise GameError("Carta inexistente ou de outro jogador")

    def need(pk, kind, queue=None):
        c = cards[pk]
        if c.kind != kind or (queue and not item_fits_build_list(cat.items[c.card_id], queue)):
            raise GameError(f"Carta {c.card_id} no lugar errado")
        if kind == "item" and c.durability == 0 and not (loans and c.pk in loans):
            raise GameError(f"Item quebrado: conserte {cat.items[c.card_id].name} antes de equipar")
        return c

    team = need(team_card_id, "team") if team_card_id else None
    eng_slots, mapping = [], {}
    for s in slots:
        pro = need(s["pro"], "pro") if s.get("pro") else None
        hero = need(s["hero"], "hero") if s.get("hero") else None
        groups = {queue: [need(i, "item", queue) for i in s.get(queue, [])] for queue in R.BUILD_LISTS}
        if len(groups["starting"]) + len(groups["mid_items"]) > R.MAX_ITEMS or len(groups["items"]) > R.MAX_ITEMS:
            raise GameError(f"No máximo {R.MAX_ITEMS} itens somados no Início e Mid, e {R.MAX_ITEMS} no Late, por posição")
        sales = s.get("sales", [])
        if not isinstance(sales, list) or len(sales) > R.MAX_SALES or any(
                not isinstance(x, list) or len(x) != 2 or not all(isinstance(i, str) and i in cat.items for i in x)
                for x in sales):
            raise GameError("Sequência de compra e venda inválida")
        if hero is None or (pro is None and not partial):
            continue
        pos = int(s["position"])
        for lst, group in groups.items():
            for idx, c in enumerate(group):
                mapping[(pos, lst, idx)] = c
        items = {queue: [ItemInstance(c.card_id, c.rarity, c.durability, c.durability_max) for c in group]
                 for queue, group in groups.items()}
        eng_slots.append(Slot(pos, pro.card_id if pro else "", hero.card_id, pro_level=pro.level if pro else 1,
                              pro_rarity=pro.rarity if pro else "common", hero_rarity=hero.rarity,
                              sales=[tuple(x) for x in sales], **items))
    return team, eng_slots, mapping


def _missing(slots: list[dict]) -> list[str]:
    return [f"Pos {s.get('position')}: {'pro-player' if not s.get('pro') else 'herói'}"
            for s in slots if not s.get("pro") or not s.get("hero")]


def _lineup(p: Player, tactic: str, team_card_id: int | None, slots: list[dict], *, loans=None) -> tuple[Lineup, dict]:
    """Monta o Lineup do motor a partir das cartas. Retorna também o mapa (posição, lista, índice) → Card."""
    missing = _missing(slots)
    if missing or len(slots) != len(R.POSITIONS):
        raise GameError("Escolha um pro-player e um herói em cada posição (faltam: " + ", ".join(missing or ["posições"]) + ")")
    team, eng_slots, mapping = _draft(p, team_card_id, slots, partial=False, loans=loans)
    lu = Lineup(eng_slots, team.card_id if team else None, tactic, "jogador", team.rarity if team else "common")
    try:
        catalog().validate_lineup(lu)
    except CatalogError as e:
        raise GameError(str(e)) from e
    return lu, mapping


def _require_build_rules(lu: Lineup) -> None:
    """Combate novo (SPEC-DOTA86-075-A R7): deck que fere uma regra de build não salva. Os já salvos seguem jogando,
    com o item que fere a regra ignorado pelo motor."""
    cat = catalog()
    for slot in lu.slots:
        for queue, bad in slot_problems(cat, slot).items():
            for index, why in sorted(bad.items()):
                name = cat.items[getattr(slot, queue)[index].item_id].name
                raise GameError(f"Pos {slot.position}: {name} fere as regras de build ({why}). Ajuste os itens para salvar.")
        for (sold, _), why in zip(slot.sales, sale_problems(cat, slot)):
            if why:
                raise GameError(f"Pos {slot.position}: a venda de {cat.items[sold].name} não vale ({why}). "
                                "Ajuste a sequência de compra e venda para salvar.")


def _sequences(lu: Lineup) -> dict:
    """Combate novo (SPEC-DOTA86-075-D): a sequência de compra e venda de cada posição, para a tela de montagem."""
    cat = catalog()
    return {"sequencia": {s.position: build_sequence(cat, s) for s in lu.slots}} if cat.combat_v2 else {}


def deck_draft_preview(p: Player, tactic: str, team_card: int | None, slots: list[dict], *, loans=None) -> dict:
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
        team, eng_slots, _ = _draft(p, team_card, slots, partial=True, loans=loans)
        lu = Lineup(eng_slots, None, tactic, "jogador")
        return {"completo": False, "faltam": missing, "build": forecast_build(cat, lu), **_sequences(lu)}
    lu, _ = _lineup(p, tactic, team_card, slots, loans=loans)
    lanes = {}
    for sl in lu.slots:
        _, label = synergy(cat, sl)
        lanes[sl.position] = {"sinergia": label,
                              "poder": {ph: round(slot_power(cat, lu, sl, ph).pw, 1) for ph in R.PHASES}}
    return {"completo": True, "faltam": [], "potenciais": card_potentials(cat, lu), "build": forecast_build(cat, lu),
            "lanes": lanes, **_sequences(lu)}


def career_region(state) -> str | None:
    region = (state or {}).get("region")
    return region if region in pve.career_regions() else None


def _require_region(state) -> str:
    region = career_region(state)
    if region is None:
        raise GameError("Escolha a região da Carreira antes de jogar o Pro Net")
    return region


def _pronet_cursor(state, region) -> int:
    """Desafios do Pro Net vencidos na região. Conta antiga é dispensada em todas (R7)."""
    state = state or {}
    if state.get("legacy_migrated"):
        return 40
    return int(state.get("pro_net", {}).get(region, 0))


@transaction.atomic
def set_career_region(player_id: int, region) -> str:
    """Escolhe ou troca a região ativa; o progresso de cada uma fica guardado."""
    p = _locked(player_id)
    if not isinstance(region, str) or region not in pve.career_regions():
        raise GameError("Região inexistente")
    p.career_progress = {**(p.career_progress or new_player_career_progress()), "region": region}
    p.save(update_fields=["career_progress"])
    return region


@lru_cache(maxsize=1)
def _pronet_loan_ids() -> dict[tuple[str, str], int]:
    """Id negativo estável por carta emprestada, igual em qualquer região: rascunho de outra região é recusado."""
    cat = catalog()
    pros = {pro.id for region in pve.career_regions() for pro in pve.career_region_pros(cat, region)}
    choices = [("pro", pro_id) for pro_id in sorted(pros)] + [("hero", hero_id) for hero_id in sorted(cat.heroes)]
    return {choice: -index for index, choice in enumerate(choices, 1)}


@lru_cache(maxsize=6)
def _pronet_loan_catalog(region: str) -> dict[int, Card]:
    cat = catalog()
    choices = [("pro", pro.id) for pro in pve.career_region_pros(cat, region)]
    choices += [("hero", hero_id) for hero_id in sorted(cat.heroes)]
    ids = _pronet_loan_ids()
    return {ids[choice]: Card(pk=ids[choice], kind=choice[0], card_id=choice[1], rarity="common", level=1)
            for choice in choices}


def _pronet_loans(p: Player, stage: int) -> dict[int, Card]:
    region = _require_region(p.career_progress)
    cleared = _pronet_cursor(p.career_progress, region)
    if not 10001 <= stage <= 10040 or cleared >= 40:
        raise GameError("A formação provisória só está disponível durante o Pro Net")
    if stage > 10001 + cleared and not playtest.is_casual(p):
        raise GameError("Desafio bloqueado: vença o anterior")
    return _pronet_loan_catalog(region)


def _pronet_input(draft) -> dict:
    if not isinstance(draft, dict) or not isinstance(draft.get("slots"), list):
        raise GameError("Formação provisória inválida")
    slots = draft["slots"]
    tactic, team_card = draft.get("tactic"), draft.get("team_card")
    if not isinstance(tactic, str) or tactic not in R.TACTICS or (team_card is not None and type(team_card) is not int):
        raise GameError("Tática ou carta de time inválida")
    if (len(slots) != len(R.POSITIONS) or
            any(not isinstance(slot, dict) or type(slot.get("position")) is not int or
                any(slot.get(kind) is not None and type(slot[kind]) is not int for kind in ("pro", "hero"))
                for slot in slots) or sorted(slot["position"] for slot in slots) != list(R.POSITIONS)):
        raise GameError("A formação provisória precisa das posições 1 a 5")
    return {"tactic": tactic, "team_card": team_card, "slots": slots}


def _pronet_draft(p, stage, loans, preferred=None):
    cat = catalog()
    owned = [card for card in p.cards.filter(kind__in=("pro", "hero"), market_reserved=False).order_by("pk")
             if card.card_id in (cat.pros if card.kind == "pro" else cat.heroes)]
    preferred_ids = {slot[kind] for slot in (preferred or {}).get("slots", []) for kind in ("pro", "hero")}
    phase = _career_stage(stage)["phase"]
    slots = [{"position": pos, "starting": [], "mid_items": [], "items": []} for pos in R.POSITIONS]
    for kind in ("pro", "hero"):
        available = [c for c in [*owned, *loans.values()] if c.kind == kind]
        _rng.shuffle(available)
        used = set()
        for slot in slots:
            pos = slot["position"]

            def priority(card):
                if kind == "pro":
                    fits = not phase["pro_positions"] or cat.pro(card.card_id).position == pos
                else:
                    fits = not phase["hero_roles"] or pos in cat.heroes[card.card_id].positions
                return card.pk > 0, card.pk in preferred_ids, fits

            def person(card):
                return cat.pro(card.card_id).name.lower() if card.kind == "pro" else card.card_id

            card = max((c for c in available if person(c) not in used), key=priority)
            used.add(person(card))
            slot[kind] = card.pk
    return {"id": "pro-net", "name": "Formação do Pro Net", "tactic": "balanced", "team_card": None, "slots": slots}


def pronet_preparation(p: Player, stage: int) -> dict:
    from . import achievements as AC
    AC.require_career(p)
    loans = _pronet_loans(p, stage)
    return {"deck": _pronet_draft(p, stage, loans), "loans": [
        {"id": pk, "kind": card.kind, "card_id": card.card_id, "rarity": card.rarity,
         "level": 1, "loan": True} for pk, card in loans.items()
    ]}


def pronet_preview(p: Player, stage: int, draft) -> dict:
    from . import achievements as AC
    AC.require_career(p)
    loans = _pronet_loans(p, stage)
    return deck_draft_preview(p, **_pronet_input(draft), loans=loans)


def _pronet_graduation(p: Player, preferred, region: str) -> Deck | None:
    if p.decks.exists() or Ledger.objects.filter(player=p, action="pronet_graduation").exists():   # R6
        return None
    loans = _pronet_loan_catalog(region)
    draft = _pronet_draft(p, 10040, loans, preferred)
    cat = catalog()
    items = list(p.cards.filter(kind="item", durability__gt=0, market_reserved=False,
                                card_id__in=_pool("item_initial")).order_by("pk"))
    granted = []
    for slot in draft["slots"]:
        for kind in ("pro", "hero"):
            if slot[kind] in loans:
                card = _new_card(p, kind, loans[slot[kind]].card_id, "common")
                slot[kind] = card.pk
                granted.append(card.pk)
        pos = slot["position"]
        item = next((c for c in items if compatible(cat, pos, [], c.card_id)), None)
        if item is not None:
            items.remove(item)
        else:
            basic_item = min((i for i in cat.items.values() if i.tier == "initial" and sum(i.attrs.values()) > 0
                              and compatible(cat, pos, [], i.id)), key=lambda i: i.cost)
            item = _new_card(p, "item", basic_item.id, "common")
            granted.append(item.pk)
        slot["starting"] = [item.pk]
    deck = save_deck(p.pk, "Meu time do Pro Net", draft["tactic"], None, draft["slots"])
    Ledger.objects.create(player=p, action="pronet_graduation", points_after=p.points,
                          fragments_after=p.fragments, detail={"deck": deck.pk, "cards": granted, "region": region})
    return deck


@transaction.atomic
def save_deck(player_id: int, name: str, tactic: str, team_card: int | None, slots: list[dict],
              deck_id: int | None = None) -> Deck:
    p = _locked(player_id)
    expire_broken(p)
    deck = p.decks.filter(pk=deck_id).first() if deck_id else Deck(owner=p)
    if deck is None:
        raise GameError("Deck inexistente")
    if deck_id:
        # Envio de um editor antigo pode omitir a fila; [] explícito é a remoção pedida pelo jogador.
        mid_by_position = {int(s["position"]): s["mid_items"] for s in deck.slots if s.get("mid_items")}
        slots = [{**s, "mid_items": mid_by_position[int(s["position"])]}
                 if "mid_items" not in s and int(s["position"]) in mid_by_position else s for s in slots]
    # o mesmo vale para a sequência de venda: quem não a envia conserva a salva, só com o que ainda vale
    kept = {int(s["position"]): s["sales"] for s in deck.slots if s.get("sales")} if deck_id else {}
    carried = {int(s["position"]) for s in slots if "sales" not in s and int(s["position"]) in kept}
    slots = [{**s, "sales": kept[int(s["position"])]} if int(s["position"]) in carried else s for s in slots]
    lu = _lineup(p, tactic, team_card, slots)[0]
    for slot in lu.slots:
        if slot.position in carried:
            slot.sales = [x for x, why in zip(slot.sales, sale_problems(catalog(), slot)) if why is None]
            slots = [{**s, "sales": [list(x) for x in slot.sales]} if int(s["position"]) == slot.position else s
                     for s in slots]
    _require_build_rules(lu)
    if not deck_id and p.decks.count() >= deck_slots(p):
        raise GameError("Sem vaga para outro deck: exclua um ou compre uma vaga na aba Bancada da Oficina")
    changed_build = (deck.tactic, deck.team_card_id, deck.slots) != (tactic, team_card, slots)
    deck.name, deck.tactic, deck.team_card_id, deck.slots = name[:60], tactic, team_card, slots
    deck.save()
    p.decks_saved += 1
    if changed_build and not playtest.is_casual(p):
        _move(p, "mission_deck_edit", deck=deck.pk)
    else:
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
    spent = -sum(x.fragments_delta for x in Ledger.progress(p).filter(action="auto_repair", created__gte=start)
                 if (x.detail or {}).get("auto"))
    room = min(cfg["cap"] - spent, p.fragments - cfg["reserve"])
    total, done = 0, []
    worn = [c for c in Card.objects.filter(owner=p, kind="item", pk__in=deck.card_ids()) if c.durability < c.durability_max]
    for c in sorted(worn, key=lambda c: (_repair_cost(c), c.pk)):
        cost = _repair_cost(c)
        if total + cost > room:
            break
        set_durability(c, c.durability_max)
        c.save(update_fields=["durability", "broken_at"])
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
    mid_by_position = {int(s["position"]): s.get("mid_items", []) for s in slots}
    if any("mid_items" in s for s in slots):
        _draft(p, None, slots, partial=True)
    reserved = {pk for items in mid_by_position.values() for pk in items}
    cards = list(p.cards.exclude(pk__in=reserved).order_by("pk"))
    index = {c.pk: i for i, c in enumerate(cards)}
    fixed = {int(s["position"]): (index.get(s.get("pro")), index.get(s.get("hero"))) for s in slots}
    if set(fixed) != set(R.POSITIONS) or all(h is None for _, h in fixed.values()):
        raise GameError("Escolha os heróis das lanes antes de preencher os itens")
    rows = [(c.kind, c.card_id, c.rarity, c.durability, c.durability_max) for c in cards]
    _, keys = pve.autofill(catalog(), rows, tactic, partial=True, fixed=fixed)
    mid_ids = {c.pk: c.card_id for c in p.cards.filter(pk__in=reserved)}

    def allowed(pos, queues):
        """Com o combate novo, o que o montador escolheu tem de valer junto do Mid que o jogador já pôs."""
        have = [mid_ids[pk] for pk in mid_by_position.get(pos, []) if pk in mid_ids]
        out = {}
        for queue, picked in queues.items():
            out[queue] = []
            for i in picked:
                if compatible(catalog(), pos, have, cards[i].card_id):
                    have.append(cards[i].card_id)
                    out[queue].append(cards[i].pk)
        return out

    result = []
    for pos, k in keys["slots"].items():
        room = R.MAX_ITEMS - len(mid_by_position[pos])
        result.append({"position": pos, **allowed(pos, {"starting": k["starting"][:room], "items": k["items"]})})
    return result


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


def _career_routes(manifest=None) -> list[dict]:
    return list(pve.career_routes(manifest).values())


def _route_done(route, state) -> int:
    return min(len(route["teams"]), int((state or {}).get("tracks", {}).get(route["id"], 0)))


def _career_route_unlocked(route, state) -> bool:
    """O Campeonato Regional pede o Pro Net da própria região; cada fase seguinte, uma das anteriores concluída."""
    state = state or {}
    if route["phase"] == "regional":
        return _pronet_cursor(state, route["region"]) >= 40
    needed = set(route["requires_any"])
    return any(_route_done(other, state) >= len(other["teams"]) for other in _career_routes() if other["id"] in needed)


def _career_path(region: str, manifest=None) -> list[dict]:
    """As fases, em ordem, do caminho de uma região até o TI. WEU e EEU dividem as eliminatórias europeias."""
    qualifiers = "EU" if region in ("WEU", "EEU") else region
    wanted = (f"REG_{region}", f"OPEN_{qualifiers}", f"CLOSED_{qualifiers}", "ROAD", "TI")
    routes = {route["id"]: route for route in _career_routes(manifest)}
    return [routes[route_id] for route_id in wanted]


def _career_stage(stage: int, region: str | None = None) -> dict | None:
    manifest = pve.career_manifest()
    if 10001 <= stage <= 10040:
        index = stage - 10001
        cursor = 0
        for phase in manifest["pro_net"]["phases"]:
            if cursor <= index < cursor + phase["count"]:
                local = index - cursor + 1
                return {"kind": "pro_net", "stage": stage, "stage_key": f"pro_net_{index + 1:02d}",
                        "region": region,
                        "phase": phase, "index": local, "of": phase["count"], "final": local == phase["count"],
                        "competition_id": f"pro_net:{phase['id']}",
                        "circuit_name": f"Pro Net · {phase['name']}"}
            cursor += phase["count"]
    if stage >= pve.CAREER_ROUTE_START:
        group, local = divmod(stage - pve.CAREER_ROUTE_START, pve.CAREER_ROUTE_SPAN)
        route = pve.career_routes(manifest).get(group)
        if route and 1 <= local <= len(route["teams"]):
            entry = route["teams"][local - 1]
            snapshot = pve.career_team_snapshot(entry["team_id"], entry["snapshot_id"])
            return {"kind": "track", "stage": stage, "stage_key": f"{route['id']}:{local}",
                    "track": route, "team_id": entry["team_id"], "snapshot_id": entry["snapshot_id"],
                    "participant": snapshot.get("participant"), "index": local, "of": len(route["teams"]),
                    "final": local == len(route["teams"]), "competition_id": route["id"],
                    "circuit_name": route["name"]}
    return None


def pros_of(lu) -> list[dict]:
    """Pro-player de cada posição com o nível que vale na partida (limitado pela raridade da carta)."""
    cat = catalog()
    return [{"id": s.pro_id, "level": min(s.pro_level, pro_level_cap(s.pro_rarity, cat.pros[s.pro_id].required_rarity)),
             "rarity": s.pro_rarity, "hero_rarity": s.hero_rarity}          # para a carta completa no Preparar desafio
            for s in lu.slots]


def _career_bot_info(stage: dict) -> tuple[Lineup, dict]:
    cat = catalog()
    if stage["kind"] == "pro_net":
        bot = pve.career_pronet_bot(cat, stage["stage"] - 10000, stage["region"])
    else:
        bot = pve.career_route_bot(cat, stage["team_id"], stage["stage"], stage["snapshot_id"])
    info = {
        "stage": stage["stage"], "stage_key": stage["stage_key"],
        "circuit": stage.get("track", {}).get("id", stage["kind"]),
        "circuit_name": stage["circuit_name"], "index": stage["index"], "of": stage["of"], "final": stage["final"],
        "tactic": bot.tactic,
        "team": stage.get("participant") or (cat.teams[bot.team_id].name if bot.team_id
                 else f"Time misto · {stage['region']}"),
        "rarity": bot.team_rarity, "level": max((s.pro_level for s in bot.slots), default=1),
        "initial": sum(len(s.starting) for s in bot.slots),
        "complete": sum(len(s.mid_items) + len(s.items) for s in bot.slots),
        "heroes": [cat.heroes[s.hero_id].name for s in bot.slots],
        "hero_ids": [s.hero_id for s in bot.slots],
        "pros": pros_of(bot),
        "power": round(effective_power(cat, bot), 1),
    }
    if stage["kind"] == "pro_net":
        info["tip"] = stage["phase"]["tip"]
    return bot, info


def career_circuits(p: Player) -> dict:
    """Estado público do caminho até o TI na região ativa; o cursor linear legado permanece intacto."""
    manifest = pve.career_manifest()
    state = p.career_progress or {}
    rewarded = int(state.get("pro_net_cleared", 0))
    region = career_region(state)
    pro_cleared = _pronet_cursor(state, region) if region else 0
    circuits_out = []
    points, fragments = E.PVE_FIRST_CLEAR[1]
    pro_stages = []
    for n in range(1, 41) if region else ():          # sem região escolhida não há adversário para mostrar
        spec = _career_stage(10000 + n, region)
        _, info = _career_bot_info(spec)
        info["status"] = "cleared" if n <= pro_cleared else "next" if n == pro_cleared + 1 else "locked"
        info["training_deck"] = pro_cleared < 40
        info["first_clear"] = ({"points": points, "fragments": fragments} if n > rewarded
                               else {"points": 0, "fragments": 0})
        pro_stages.append(info)
    circuits_out.append({"id": "pro_net", "phase": "pro_net", "name": manifest["pro_net"]["name"], "stages": pro_stages,
                         "wear": True, "first_clear": {"points": points, "fragments": fragments},
                         "circuit_clear": {"chests": 0, "fragments": 0}, "team_card": False,
                         "region": region, "cleared": pro_cleared >= 40, "locked": False})

    regional_paid = int(state.get("regional_cleared", 0))
    for route in _career_path(region, manifest) if region else ():
        regional = route["phase"] == "regional"
        route_open = _career_route_unlocked(route, state)
        cleared = _route_done(route, state)
        pts, frags = E.PVE_FIRST_CLEAR[1 if regional else 2]
        stages = []
        for local in range(1, len(route["teams"]) + 1):
            n = pve.career_stage_number(route["stage_group"], local)
            _, info = _career_bot_info(_career_stage(n))
            info["status"] = "cleared" if local <= cleared else "next" if route_open and local == cleared + 1 else "locked"
            info["first_clear"] = ({"points": 0, "fragments": 0} if regional and local <= regional_paid
                                   else {"points": pts, "fragments": frags})
            stages.append(info)
        chests, circuit_fragments = (E.PVE_CIRCUIT_CLEAR[1] if regional and not _regional_prize_paid(p, state)
                                     else (0, 0))
        circuits_out.append({"id": route["id"], "phase": route["phase"], "name": route["name"],
                             "source": route.get("source"), "stages": stages,
                             "wear": not (regional and 1 in R.PVE_NO_WEAR_CIRCUITS), "team_card": True,
                             "first_clear": {"points": pts, "fragments": frags},
                             "circuit_clear": {"chests": chests, "fragments": circuit_fragments},
                             "cleared": cleared >= len(route["teams"]), "locked": not route_open,
                             "requires_any": route.get("requires_any", [])})
    cleared_total, total = career_progress_counts(p)
    names = catalog().teams
    return {"cleared": cleared_total, "total": total, "region": region,
            "regions": [{"id": r, "pro_net_cleared": _pronet_cursor(state, r),
                         "teams": [names[t].name for t in pve.career_regions(manifest)[r]],
                         "regional_cleared": int(state.get("tracks", {}).get(f"REG_{r}", 0))}
                        for r in pve.career_regions(manifest)],
            "circuits": circuits_out}


def career_progress_counts(p: Player) -> tuple[int, int]:
    """Vencidas e total do caminho da região ativa (sem região, nada a contar ainda)."""
    state = p.career_progress or {}
    region = career_region(state)
    if region is None:
        return 0, 0
    path = _career_path(region)
    return (_pronet_cursor(state, region) + sum(_route_done(route, state) for route in path),
            40 + sum(len(route["teams"]) for route in path))


def _regional_prize_paid(p: Player, state: dict) -> bool:
    """Baú e cortesia de fechar o Campeonato Regional: uma vez por conta, contando o antigo Circuito Amador."""
    return bool(state.get("amateur_complete")
                or (state.get("legacy_migrated") and p.pve_cleared >= len(pve.CIRCUITS[0].stages)))


@transaction.atomic
def battle_pve(player_id: int, deck_id: int | None, stage: int, *, draft=None) -> Match:
    """Partida do circuito PvE. Conta playtester (PLAN-DOTA86-011): partida casual, sem trava de etapa, que não
    gasta nem paga nada (PC2); guarda o trace do motor e o que uma conta normal teria ganho (PC3)."""
    if stage >= 10000:
        return battle_career(player_id, deck_id, stage, draft=draft)
    if draft is not None:
        raise GameError("A formação provisória só pode jogar no Pro Net")
    p = _locked(player_id)
    casual = playtest.is_casual(p)
    from . import achievements as AC
    AC.require_career(p)                    # abre ao salvar o primeiro deck (PLAN-DOTA86-073 §9-B)
    if not 1 <= stage <= pve.STAGE_COUNT:
        raise GameError("Etapa inexistente")
    if stage > p.pve_cleared + 1 and not casual:
        raise GameError("Etapa bloqueada: vença a etapa anterior")
    circuit = pve.stage_info(stage)[0]
    deck = Deck.objects.get(pk=deck_id, owner=p)
    require_out_of_defense(p, deck.card_ids())
    repeat = stage <= p.pve_cleared
    protected_repeat = repeat and not _full_reward(p)
    repaired = 0 if casual or protected_repeat else run_auto_repair(p, deck)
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
    worn = _wear(res, mapping) if not protected_repeat and circuit.id not in R.PVE_NO_WEAR_CIRCUITS else []
    rewards = _apply_payout(p, deck, pay, worn, "match_reward", seed=seed, won=won, stage=stage)
    if repeat:
        rewards["repeat"] = True
    if protected_repeat:
        rewards["wear_waived"] = True
    if repaired:
        rewards["auto_repair"] = repaired

    # progressão: 1ª vitória na etapa (uma vez por conta, fora do limite diário) e fecho do circuito
    if first:
        p.pve_cleared = stage
        _move(p, "pve_first_clear", points=first_clear["points"], fragments=first_clear["fragments"], stage=stage)
        rewards["first_clear"] = first_clear
        if pve.is_circuit_final(stage):
            chests, cf = E.PVE_CIRCUIT_CLEAR[circuit.id]
            cards = [c for _ in range(chests) for c in _draw_chest(p, market_origin="career")]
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


@transaction.atomic
def battle_career(player_id: int, deck_id: int | None, stage_number: int, *, draft=None) -> Match:
    """Batalha do caminho até o TI, sem modificar o cursor linear legado."""
    from . import achievements as AC
    p = _locked(player_id)
    casual = playtest.is_casual(p)
    AC.require_career(p)
    stage = _career_stage(stage_number, career_region(p.career_progress))
    if stage is None:
        raise GameError("Desafio de carreira inexistente")
    state = dict(p.career_progress or {})
    tracks = dict(state.get("tracks", {}))
    if stage["kind"] == "pro_net":
        region = _require_region(state)
        cursor = _pronet_cursor(state, region)
        progress_index = stage["stage"] - 10000
    else:
        if not _career_route_unlocked(stage["track"], state) and not casual:
            raise GameError("Conclua a fase anterior para liberar esta"
                            if stage["track"].get("requires_any")
                            else "Conclua o Pro Net desta região para liberar o Campeonato Regional")
        cursor = _route_done(stage["track"], state)
        progress_index = stage["index"]
    regional = stage["kind"] == "track" and stage["track"]["phase"] == "regional"
    if progress_index > cursor + 1 and not casual:
        raise GameError("Desafio bloqueado: vença o anterior")

    repeat = progress_index <= cursor
    protected_repeat = repeat and not _full_reward(p)
    if draft is not None:
        deck, repaired = None, 0
        loans = _pronet_loans(p, stage_number)
        draft = _pronet_input(draft)
        tactic, team_id, slots = draft["tactic"], draft["team_card"], draft["slots"]
        require_out_of_defense(p, draft_card_ids(team_id, slots) - set(loans))      # emprestada não é do jogador
        lu, mapping = _lineup(p, tactic, team_id, slots, loans=loans)
    else:
        deck = Deck.objects.get(pk=deck_id, owner=p)
        require_out_of_defense(p, deck.card_ids())
        repaired = 0 if casual or protected_repeat else run_auto_repair(p, deck)
        slots = deck.slots
        lu, mapping = _lineup(p, deck.tactic, deck.team_card_id, slots)
    seed = _rng.randrange(1 << 31)
    bot, info = _career_bot_info(stage)
    result = play_match(catalog(), lu, bot, seed=seed, trace=casual)
    won = result.winner == "A"
    name = info["team"] if bot.team_id else bot.name
    pay = _payout(p, won, result)
    fm = E.VIP_FIRST_CLEAR_MULT if pay["vip"] else 1.0
    first = won and progress_index == cursor + 1
    reward_tier = 1 if stage["kind"] == "pro_net" or regional else 2
    # no Pro Net e no Campeonato Regional o avanço é por região e o prêmio, por conta (R5)
    watermark = "pro_net_cleared" if stage["kind"] == "pro_net" else "regional_cleared" if regional else None
    pays_first = first and (watermark is None or progress_index > int(state.get(watermark, 0)))
    first_clear = dict(zip(("points", "fragments"),
                           (round(x * fm) for x in E.PVE_FIRST_CLEAR[reward_tier]))) if pays_first else None

    if casual:
        would = {"points": pay["points"], "fragments": pay["fragments"], "pro_xp": pay["pro_xp"] if any(s["pro"] > 0 for s in slots) else 0,
                 "full_reward": pay["full_reward"]}
        if first_clear:
            would["first_clear"] = first_clear
        rewards = {"casual": True, "would_get": would, "points": 0, "fragments": 0, "pro_xp": 0,
                   "full_reward": False, "worn_cards": [], "vip": pay["vip"]}
        Ledger.objects.create(player=p, action="playtest_match", points_after=p.points, fragments_after=p.fragments,
                              detail={"seed": seed, "won": won, "career_stage": stage["stage_key"]})
        return Match.objects.create(owner=p, deck=deck, mode="career", stage=stage_number, opponent=name[:80], seed=seed,
                                    won=won, reason=result.reason, ended_phase=result.ended_phase, log=result.log,
                                    replay=result.replay(), rewards=rewards, casual=True, trace=result.trace)

    # o Campeonato Regional herda do antigo Circuito Amador a partida sem desgaste (SPEC-DOTA86-005 D1)
    no_wear = protected_repeat or (regional and 1 in R.PVE_NO_WEAR_CIRCUITS)
    worn = [] if no_wear else _wear(result, mapping)
    rewards = _apply_payout(p, deck, pay, worn, "match_reward", slots=slots, seed=seed, won=won,
                            career_stage=stage["stage_key"])
    if repeat:
        rewards["repeat"] = True
    if protected_repeat:
        rewards["wear_waived"] = True
    if repaired:
        rewards["auto_repair"] = repaired
    # conta antiga é dispensada do Pro Net e joga fora de ordem: a vitória não move o cursor, mas libera o avulso
    if won and stage["kind"] == "pro_net" and state.get("legacy_migrated"):
        beaten = state.get("pro_net_won", {})
        if progress_index not in beaten.get(region, []):
            state["pro_net_won"] = {**beaten, region: sorted([*beaten.get(region, []), progress_index])}
            p.career_progress = state
            p.save(update_fields=["career_progress"])
    if first:
        rewards["advanced"] = True          # avançou, mesmo quando o prêmio da etapa já foi pago em outra região
        if stage["kind"] == "pro_net":
            state["pro_net"] = {**state.get("pro_net", {}), region: progress_index}
            state["pro_net_cleared"] = max(progress_index, int(state.get("pro_net_cleared", 0)))
        else:
            tracks[stage["track"]["id"]] = stage["index"]
            state["tracks"] = tracks
            if regional:
                state["regional_cleared"] = max(stage["index"], int(state.get("regional_cleared", 0)))
        if first_clear:
            _move(p, "career_first_clear", points=first_clear["points"], fragments=first_clear["fragments"],
                  stage=stage["stage_key"])
            rewards["first_clear"] = first_clear
        if stage["final"] and stage["competition_id"] not in state.get("competition_clears", []):
            candidates = []
            if stage["kind"] == "pro_net":
                final_stage = stage_number
                while final_stage < 10040 and _career_stage(final_stage + 1)["phase"]["id"] == stage["phase"]["id"]:
                    final_stage += 1
                final_bot = pve.career_pronet_bot(catalog(), final_stage - 10000, region)
                candidates = [slot.pro_id for slot in final_bot.slots if slot.pro_id in catalog().pros]
            else:
                for entry in stage["track"]["teams"]:
                    team_bot = pve.career_team_bot(catalog(), entry["team_id"], stage_number, entry["snapshot_id"])
                    candidates.extend(slot.pro_id for slot in team_bot.slots if slot.pro_id in catalog().pros)
            owned = set(Card.objects.filter(owner=p, kind="pro").values_list("card_id", flat=True))
            card_id = next((cid for cid in dict.fromkeys(candidates) if cid not in owned), None)
            if card_id:
                pro = catalog().pros[card_id]
                card = _new_card(p, "pro", card_id, pro.required_rarity)
                rewards["career_reward_card"] = {"id": card.pk, "card_id": card_id, "name": pro.name,
                                                  "rarity": pro.required_rarity}
                Ledger.objects.create(player=p, action="career_reward_card", points_after=p.points,
                                      fragments_after=p.fragments,
                                      detail={"stage": stage["stage_key"], "competition": stage["competition_id"],
                                              "card_id": card_id})
            else:
                rewards["career_reward_card_unavailable"] = True
            state.setdefault("competition_clears", []).append(stage["competition_id"])
            if regional and not _regional_prize_paid(p, state):
                state["amateur_complete"] = True      # a conquista, o Guia e a Roda leem esta marca
                chests, circuit_fragments = E.PVE_CIRCUIT_CLEAR[1]
                chest_cards = [card for _ in range(chests) for card in _draw_chest(p, market_origin="career")]
                _move(p, "career_regional_clear", fragments=circuit_fragments, chests=chests)
                rewards["circuit_clear"] = {"circuit": "Campeonato Regional", "chests": chests,
                                             "fragments": circuit_fragments, "cards": [card.pk for card in chest_cards]}
                if not p.vip_trial_used:
                    start = max(timezone.now(), p.subscriber_until or timezone.now())
                    p.subscriber_until = start + timedelta(days=E.VIP_TRIAL_DAYS)
                    p.vip_trial_used = True
                    p.save(update_fields=["subscriber_until", "vip_trial_used"])
                    Ledger.objects.create(player=p, action="vip_trial", points_after=p.points,
                                          fragments_after=p.fragments, detail={"days": E.VIP_TRIAL_DAYS})
                    rewards["vip_trial_days"] = E.VIP_TRIAL_DAYS
        if stage_number == 10040:
            starter = _pronet_graduation(p, draft, region)
            if starter:
                rewards["pronet_starter"] = starter.pk
        p.career_progress = state
        p.save(update_fields=["career_progress"])
    return Match.objects.create(owner=p, deck=deck, mode="career", stage=stage_number, opponent=name[:80], seed=seed,
                                won=won, reason=result.reason, ended_phase=result.ended_phase, log=result.log,
                                replay=result.replay(), rewards=rewards)


@lru_cache(maxsize=None)
def _opponent_cards(number: int, region: str | None = None) -> tuple[tuple[str, ...], str | None]:
    """(pro-players, carta de time) do adversário de uma etapa da Carreira. A região só vale no Pro Net."""
    stage = _career_stage(number, region)
    if stage is None:
        return (), None
    bot, _ = _career_bot_info(stage)
    return tuple(slot.pro_id for slot in bot.slots), bot.team_id


@lru_cache(maxsize=1)
def _career_cards() -> dict[str, frozenset[str]]:
    """Pro-players e times que são adversário em alguma etapa da Carreira atual (Pro Net de cada região e trilhas)."""
    stages = [(10000 + n, region) for region in pve.career_regions() for n in range(1, 41)]
    stages += [(pve.career_stage_number(group, local), None)
               for group, track in pve.career_routes().items() for local in range(1, len(track["teams"]) + 1)]
    found = [_opponent_cards(number, region) for number, region in stages]
    return {"pro": frozenset(x for ids, _ in found for x in ids), "team": frozenset(t for _, t in found if t)}


def single_allowed(p: Player) -> dict[str, set[str]]:
    """O que o pacote avulso vende de pro-player e time: quem o jogador já venceu e quem não é adversário em nenhuma
    etapa da Carreira (não há como vencê-lo)."""
    cat = catalog()
    beaten, career = beaten_cards(p), _career_cards()
    return {kind: beaten[kind] | (set(everyone) - career[kind]) for kind, everyone in (("pro", cat.pros), ("team", cat.teams))}


def beaten_cards(p: Player) -> dict[str, set[str]]:
    """Pro-players e times que o jogador já venceu (PLAN-DOTA86-074 D4, regra do dono de 2026-12-08). Toda vitória
    fica no progresso: cursores do Pro Net e das trilhas, escada antiga e `pro_net_won` (conta antiga). Derrota,
    partida casual e o Pro Net dispensado a contas antigas não contam."""
    cat = catalog()
    state = p.career_progress or {}
    numbers: set[tuple[int, str | None]] = set()
    for region in pve.career_regions():
        cursor = range(1, min(int(state.get("pro_net", {}).get(region, 0)), 40) + 1)
        numbers.update((10000 + n, region) for n in (*cursor, *state.get("pro_net_won", {}).get(region, [])))
    for group, track in pve.career_routes().items():
        numbers.update((pve.career_stage_number(group, local), None) for local in range(1, _route_done(track, state) + 1))
    pros: set[str] = set()
    teams: set[str] = set()
    for number, region in numbers:
        ids, team = _opponent_cards(number, region)
        pros.update(ids)
        teams.add(team)
    for number in range(1, min(p.pve_cleared, pve.STAGE_COUNT) + 1):
        bot = pve.stage_bot(cat, number)
        pros.update(slot.pro_id for slot in bot.slots)
        teams.add(bot.team_id)
    return {"pro": pros & set(cat.pros), "team": teams & set(cat.teams)}


def _full_reward(p: Player) -> bool:
    return p.full_reward_matches < E.limits(p.is_subscriber)["full_reward_matches"]


def _payout(p: Player, won: bool, res) -> dict:
    """O que uma partida (PvE ou PvP) paga numa conta normal. PvE e PvP dividem o limite diário (SPEC-008 Q3)."""
    vip = p.is_subscriber
    full = _full_reward(p)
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
        for lst in R.BUILD_LISTS:
            for idx in b.get(lst, []):
                c = mapping[(pos, lst, idx)]
                set_durability(c, max(0, c.durability - R.DURABILITY_PER_MATCH))
                c.save(update_fields=["durability", "broken_at"])
                worn.append(c.pk)
    return worn


def _apply_payout(p: Player, deck: Deck | None, pay: dict, worn: list[int], action: str, *, slots=None, **detail) -> dict:
    """Aplica o pagamento da partida: contador diário, XP dos pros do deck e Ledger. Devolve o `rewards`."""
    p.full_reward_matches += 1
    pro_ids = [s["pro"] for s in (deck.slots if slots is None else slots) if s["pro"] > 0]
    for pro in Card.objects.select_for_update().filter(owner=p, pk__in=pro_ids).order_by("pk"):
        if E.pro_levels_up(pro.rarity):
            _add_xp(pro, pay["pro_xp"])
    rewards = {"points": pay["points"], "fragments": pay["fragments"], "full_reward": pay["full_reward"],
               "worn_cards": worn, "pro_xp": pay["pro_xp"] if pro_ids else 0, "vip": pay["vip"]}
    if not pay["vip"]:     # o que o VIP teria ganhado nesta partida (mostrado no fim da partida)
        rewards["vip_would_get"] = {"points": round(pay["points"] * E.VIP_REWARD_MULT),
                                    "fragments": round(pay["fragments"] * E.VIP_REWARD_MULT)}
    broken = [c for c in Card.objects.filter(owner=p, pk__in=worn, durability=0)]
    if broken:     # item que quebrou sai de todos os decks e ganha 24 h para consertar (PLAN-DOTA86-063)
        strip_from_decks(p, [c.pk for c in broken])
        rewards["broken"] = [{"card": c.pk, "card_id": c.card_id, "name": catalog().items[c.card_id].name, "rarity": c.rarity,
                              "until": broken_until(c).isoformat()} for c in broken]
    _move(p, action, points=pay["points"], fragments=pay["fragments"], **detail)
    return rewards


def _carry_training(new: Card, a: Card, b: Card) -> Card:
    """A carta fundida fica com o maior XP das duas (PLAN-DOTA86-066 F1); o da outra se perde. O treino já usado hoje
    também passa adiante, para a fusão não zerar o limite diário."""
    if new.kind != "pro":
        return new
    today = timezone.localdate()
    used = max((c.trained_today for c in (a, b) if c.trained_day == today), default=0)
    new.xp = max(a.xp, b.xp)
    new.level = E.level_from_xp(new.xp, R.MAX_LEVEL)
    if used:
        new.trained_day, new.trained_today = today, used
    new.save(update_fields=["xp", "level", "trained_day", "trained_today"])
    return new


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
    if not E.pro_levels_up(c.rarity):
        raise GameError("Pro-player Comum não sobe de nível: funda duas iguais para uma Rara")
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
           if E.pro_levels_up(c.rarity) and (c.trained_today if c.trained_day == today else 0) + xp <= cap]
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
