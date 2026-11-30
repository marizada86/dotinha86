"""Serviços do M1 (SPEC-DOTA86-004). Toda regra vem do motor: dota86.rules e dota86.economy."""
from __future__ import annotations

import random
from functools import lru_cache

from django.db import transaction
from django.utils import timezone

from dota86 import economy as E
from dota86 import rules as R
from dota86.builders import smart_lineup
from dota86.catalog import CatalogError, load_catalog
from dota86.forecast import card_potentials, forecast_build
from dota86.match import play_match
from dota86.model import ItemInstance, Lineup, Slot
from dota86.power import effective_power

from .models import Card, Deck, Ledger, Match, Player

_rng = random.SystemRandom()
NEXT_RARITY = dict(zip(R.RARITIES, R.RARITIES[1:]))
PVE_TIERS = {   # escada provisória do PvE (M1.3 detalha): raridade máxima dos bots e nível dos pros
    0: ("starter", 1),                  # Iniciante: bot montado como um baú inicial
    1: ("common", 1), 2: ("rare", 5), 3: ("epic", 10), 4: ("legendary", 20),
}


class GameError(Exception):
    """Erro de regra mostrado ao jogador."""


@lru_cache(maxsize=1)
def catalog():
    return load_catalog()


# --- jogador, dia e ledger ---------------------------------------------------

def _roll_day(p: Player) -> None:
    today = timezone.localdate()
    if p.day != today:
        p.day = today
        p.full_reward_matches = p.chests_bought = p.singles_bought = p.free_chests_claimed = 0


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
        _starter_pack(p)
        for _ in range(E.STARTER_CHESTS - 2):
            _draw_chest(p)
        Ledger.objects.create(player=p, action="starter_chests", points_after=0, fragments_after=0,
                              detail={"chests": E.STARTER_CHESTS})
    return p


def _starter_pack(p: Player) -> list[Card]:
    """Baús iniciais garantidos: dá para montar um deck completo no primeiro dia."""
    cat = catalog()
    out, heroes = [], set()
    for pos in R.POSITIONS:
        pro = _rng.choice(sorted(x.id for x in cat.pros.values() if x.position == pos))
        hero = _rng.choice(sorted(h.id for h in cat.heroes.values() if pos in h.positions and h.id not in heroes))
        heroes.add(hero)
        out += [_new_card(p, "pro", pro, "common"), _new_card(p, "hero", hero, "common")]
    out.append(_new_card(p, "team", _rng.choice(sorted(cat.teams)), "common"))
    cheap_initial = sorted(i for i, it in cat.items.items() if it.tier == "initial" and it.cost <= R.STARTING_GOLD
                           and sum(it.attrs.values()) > 0)
    cheap_complete = sorted(i for i, it in cat.items.items() if it.tier == "complete" and it.required_rarity == "common")
    for i in _rng.choices(cheap_initial, k=E.STARTER_INITIAL_ITEMS):
        out.append(_new_card(p, "item", i, "common"))
    for i in _rng.sample(cheap_complete, E.STARTER_COMPLETE_ITEMS):
        out.append(_new_card(p, "item", i, "common"))
    return out


# --- cartas ------------------------------------------------------------------

def _new_card(p: Player, kind: str, card_id: str, rarity: str) -> Card:
    dur = R.RARITY_DURABILITY[rarity] if kind == "item" else None
    return Card.objects.create(owner=p, kind=kind, card_id=card_id, rarity=rarity, durability=dur)


def _pool(kind_key: str) -> list[str]:
    cat = catalog()
    return {
        "item_complete": sorted(i for i, it in cat.items.items() if it.tier == "complete"),
        "item_initial": sorted(i for i, it in cat.items.items() if it.tier == "initial"),
        "hero": sorted(cat.heroes), "pro": sorted(cat.pros), "team": sorted(cat.teams),
    }[kind_key]


def _draw_chest(p: Player) -> list[Card]:
    types = list(E.CARD_TYPE_WEIGHTS)
    out = []
    for _ in range(E.CHEST_CARDS):
        key = _rng.choices(types, [E.CARD_TYPE_WEIGHTS[t] for t in types])[0]
        rarity = _rng.choices(list(E.RARITY_ODDS), list(E.RARITY_ODDS.values()))[0]
        kind = "item" if key.startswith("item") else key
        out.append(_new_card(p, kind, _rng.choice(_pool(key)), rarity))
    return out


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
    by = {c.pk: c for c in cards}
    return [by[i] for i in ids]


@transaction.atomic
def open_chest(player_id: int, source: str) -> list[Card]:
    p = _locked(player_id)
    if source == "free":
        limit = E.DAILY_FREE_CHESTS["subscriber" if p.subscriber else "free"]
        if p.free_chests_claimed >= limit:
            raise GameError("Baú grátis de hoje já aberto")
        p.free_chests_claimed += 1
        _move(p, "chest_free")
    elif source == "paid":
        tier = "subscriber" if p.subscriber else "free"
        if p.chests_bought >= E.DAILY_CHESTS[tier]:
            raise GameError("Limite diário de baús atingido")
        p.chests_bought += 1
        _move(p, "chest_paid", points=-E.CHEST_PRICE)
    else:
        raise GameError("Origem de baú inválida")
    return _draw_chest(p)


@transaction.atomic
def buy_single(player_id: int, kind: str, card_id: str) -> Card:
    p = _locked(player_id)
    cat = catalog()
    valid = {"pro": cat.pros, "hero": cat.heroes, "team": cat.teams, "item": cat.items}.get(kind, {})
    if card_id not in valid:
        raise GameError("Carta inexistente")
    if p.singles_bought >= E.DAILY_SINGLE_CARDS:
        raise GameError("Limite diário de cartas avulsas atingido")
    p.singles_bought += 1
    _move(p, "single_card", points=-E.SINGLE_CARD_PRICE, kind=kind, card_id=card_id)
    return _new_card(p, kind, card_id, "common")


@transaction.atomic
def fuse(player_id: int, a: int, b: int) -> Card:
    p = _locked(player_id)
    ca, cb = _owned(p, [a, b], free=True)
    if (ca.kind, ca.card_id, ca.rarity) != (cb.kind, cb.card_id, cb.rarity):
        raise GameError("A fusão exige duas cartas iguais da mesma raridade")
    nxt = NEXT_RARITY.get(ca.rarity)
    if nxt is None:
        raise GameError("Carta já é Lendária")
    _move(p, "fuse", fragments=-E.FUSION_COST[nxt], card_id=ca.card_id, to=nxt)
    ca.delete()
    cb.delete()
    return _new_card(p, ca.kind, ca.card_id, nxt)


@transaction.atomic
def dismantle(player_id: int, ids: list[int]) -> int:
    p = _locked(player_id)
    cards = _owned(p, ids, free=True)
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
    cap = R.RARITY_DURABILITY[target.rarity]
    new = min(cap, target.durability + burned.durability)
    repaired = new - target.durability
    target.durability = new
    target.save()
    burned.delete()
    _move(p, "burn", target=target.card_id, repaired=repaired)
    return repaired


def _repair_cost(c: Card) -> int:
    return (R.RARITY_DURABILITY[c.rarity] - c.durability) * E.REPAIR_FRAGMENTS_PER_POINT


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
    c.durability = R.RARITY_DURABILITY[c.rarity]
    c.save()
    return cost


def auto_repair_quote(p: Player, deck: Deck) -> dict:
    items = Card.objects.filter(owner=p, kind="item", pk__in=deck.card_ids())
    worn = [c for c in items if c.durability < R.RARITY_DURABILITY[c.rarity]]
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
            c.durability = R.RARITY_DURABILITY[c.rarity]
            c.save()
    return q["cost"]


# --- deck --------------------------------------------------------------------

def _lineup(p: Player, tactic: str, team_card_id: int | None, slots: list[dict]) -> tuple[Lineup, dict]:
    """Monta o Lineup do motor a partir das cartas. Retorna também o mapa (posição, lista, índice) → Card."""
    cat = catalog()
    ids = [team_card_id] if team_card_id else []
    for s in slots:
        ids += [s["pro"], s["hero"], *s.get("starting", []), *s.get("items", [])]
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
        pro, hero = need(s["pro"], "pro"), need(s["hero"], "hero")
        st = [need(i, "item", "initial") for i in s.get("starting", [])]
        it = [need(i, "item", "complete") for i in s.get("items", [])]
        pos = int(s["position"])
        for lst, group in (("starting", st), ("items", it)):
            for idx, c in enumerate(group):
                mapping[(pos, lst, idx)] = c
        eng_slots.append(Slot(pos, pro.card_id, hero.card_id,
                              [ItemInstance(c.card_id, c.rarity, c.durability) for c in it], pro.level,
                              [ItemInstance(c.card_id, c.rarity, c.durability) for c in st],
                              pro.rarity, hero.rarity))
    lu = Lineup(eng_slots, team.card_id if team else None, tactic, "jogador", team.rarity if team else "common")
    try:
        cat.validate_lineup(lu)
    except CatalogError as e:
        raise GameError(str(e)) from e
    return lu, mapping


@transaction.atomic
def save_deck(player_id: int, name: str, tactic: str, team_card: int | None, slots: list[dict],
              deck_id: int | None = None) -> Deck:
    p = _locked(player_id)
    _lineup(p, tactic, team_card, slots)
    deck = Deck.objects.get(pk=deck_id, owner=p) if deck_id else Deck(owner=p)
    deck.name, deck.tactic, deck.team_card_id, deck.slots = name[:60], tactic, team_card, slots
    deck.save()
    return deck


def deck_preview(p: Player, deck: Deck) -> dict:
    lu, _ = _lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    cat = catalog()
    return {"potenciais": card_potentials(cat, lu), "build": forecast_build(cat, lu),
            "reparo": auto_repair_quote(p, deck)}


# --- PvE ---------------------------------------------------------------------

def starter_bot(rng: random.Random) -> Lineup:
    """Deck como o de um jogador novo: pros e heróis aleatórios, poucos itens baratos, tudo Comum."""
    cat = catalog()
    cheap_initial = sorted(i for i, it in cat.items.items() if it.tier == "initial" and it.cost <= R.STARTING_GOLD
                           and sum(it.attrs.values()) > 0)
    cheap_complete = sorted(i for i, it in cat.items.items() if it.tier == "complete" and it.required_rarity == "common")
    slots, heroes = [], set()
    for pos in R.POSITIONS:
        pro = rng.choice(sorted(x.id for x in cat.pros.values() if x.position == pos))
        hero = rng.choice(sorted(h.id for h in cat.heroes.values() if pos in h.positions and h.id not in heroes))
        heroes.add(hero)
        st = [ItemInstance(i, "common", 3) for i in rng.sample(cheap_initial, 1)]
        it = [ItemInstance(i, "common", 3) for i in rng.sample(cheap_complete, 1)]
        slots.append(Slot(pos, pro, hero, it, 1, st, "common", "common"))
    return Lineup(slots, None, rng.choice(sorted(R.TACTICS)), "bot", "common")   # sem carta de time


def bot_lineup(tier: int, rng: random.Random) -> tuple[Lineup, str]:
    cat = catalog()
    cap, level = PVE_TIERS[tier]
    if cap == "starter":
        return starter_bot(rng), "Bot iniciante (nível 0)"
    team = rng.choice(sorted(cat.teams))
    lu = smart_lineup(cat, team, rng, tactic=rng.choice(sorted(R.TACTICS)))

    def capped(req):
        return R.RARITIES[min(R.RARITIES.index(req), R.RARITIES.index(cap))]

    for s in lu.slots:
        s.pro_level = level
        s.pro_rarity = capped(cat.pros[s.pro_id].required_rarity)
        s.hero_rarity = capped(cat.heroes[s.hero_id].required_rarity)
        for inst in s.items + s.starting:
            inst.rarity = capped(cat.items[inst.item_id].required_rarity)
            inst.durability = R.RARITY_DURABILITY[inst.rarity]
    lu.team_rarity = capped(cat.teams[team].required_rarity)
    return lu, f"Bot {cat.teams[team].name} {cat.teams[team].edition} (nível {tier})"


@transaction.atomic
def battle_pve(player_id: int, deck_id: int, tier: int) -> Match:
    p = _locked(player_id)
    if tier not in PVE_TIERS:
        raise GameError("Nível de PvE inválido")
    deck = Deck.objects.get(pk=deck_id, owner=p)
    lu, mapping = _lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    seed = _rng.randrange(1 << 31)
    bot, bot_name = bot_lineup(tier, random.Random(seed))
    res = play_match(catalog(), lu, bot, seed=seed)
    won = res.winner == "A"

    # desgaste: só itens comprados (PLAN-002 Q5)
    worn = []
    for pos, b in res.bought["A"].items():
        for lst in ("starting", "items"):
            for idx in b[lst]:
                c = mapping[(pos, lst, idx)]
                c.durability = max(0, c.durability - R.DURABILITY_PER_MATCH)
                c.save(update_fields=["durability"])
                worn.append(c.pk)

    full = p.full_reward_matches < E.DAILY_FULL_REWARD_MATCHES
    p.full_reward_matches += 1
    mult = 1.0 if full else E.AFTER_CAP_MULT
    points = round((E.POINTS_WIN if won else E.POINTS_LOSS) * mult)
    frags = 0
    if won:
        frags = E.FRAGMENTS_WIN + (E.FRAGMENTS_THRONE_BONUS if res.throne_before_late else 0)
    xp = round((E.PRO_XP_WIN if won else E.PRO_XP_LOSS) * mult)
    for pos in R.POSITIONS:
        pro = Card.objects.select_for_update().get(pk=next(s["pro"] for s in deck.slots if int(s["position"]) == pos))
        _add_xp(pro, xp)
    rewards = {"points": points, "fragments": frags, "full_reward": full, "worn_cards": worn, "pro_xp": xp}
    _move(p, "match_reward", points=points, fragments=frags, seed=seed, won=won)
    return Match.objects.create(owner=p, deck=deck, mode="pve", opponent=bot_name, seed=seed, won=won,
                                reason=res.reason, ended_phase=res.ended_phase, log=res.log, rewards=rewards)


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
        raise GameError("Só pros treinam")
    if fragments <= 0:
        raise GameError("Informe quantos Fragmentos gastar")
    today = timezone.localdate()
    if c.trained_day != today:
        c.trained_day, c.trained_today = today, 0
    xp = fragments * E.TRAINING_XP_PER_FRAGMENT
    if c.trained_today + xp > E.DAILY_TRAINING_XP:
        raise GameError(f"Limite diário de treino: {E.DAILY_TRAINING_XP - c.trained_today} XP restantes")
    _move(p, "train", fragments=-fragments, card_id=c.card_id, xp=xp)
    c.trained_today += xp
    c.save(update_fields=["trained_day", "trained_today"])
    _add_xp(c, xp)
    return {"xp": c.xp, "level": c.level}


def deck_power(p: Player, deck: Deck) -> float:
    lu, _ = _lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    return effective_power(catalog(), lu)
