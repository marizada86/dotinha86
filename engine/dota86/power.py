"""Cálculo de poder (PW) por slot e fase (R3–R5)."""
from __future__ import annotations

from dataclasses import dataclass

from . import rules as R
from .builds import replaced, slot_problems
from .catalog import Catalog
from .model import Hero, Item, Lineup, Slot


def potential(owned: str, required: str) -> float:
    """100% no requisito ou acima; −15% por degrau abaixo (PLAN-DOTA86-003 §3.1)."""
    gap = R.RARITIES.index(required) - R.RARITIES.index(owned)
    return 1.0 if gap <= 0 else max(0.0, 1.0 - R.POTENTIAL_STEP * gap)


def pro_level_cap(owned: str, required: str) -> int:
    gap = max(0, R.RARITIES.index(required) - R.RARITIES.index(owned))
    return R.MAX_LEVEL - R.PRO_LEVEL_CAP_STEP * gap


def item_attr_value(hero: Hero, item: Item) -> float:
    """Valor de atributo que um item entrega a um herói (antes do multiplicador de fase)."""
    a = item.attrs
    if hero.attr == "uni":
        return sum(a.values()) * R.UNIVERSAL_SUM_WEIGHT + max(a.values()) * R.UNIVERSAL_MAX_WEIGHT
    main = a.get(hero.attr, 0) * R.MAIN_ATTR_WEIGHT
    off = sum(v for k, v in a.items() if k != hero.attr) * R.OFF_ATTR_WEIGHT
    return main + off


def synergy(catalog: Catalog, slot: Slot) -> tuple[float, str]:
    pro = catalog.pro(slot.pro_id)
    hero = catalog.heroes[slot.hero_id]
    if hero.id in pro.signature_pool:
        mult, label = R.SYN_SIGNATURE, "assinatura"
    elif slot.position in hero.positions:
        mult, label = R.SYN_APT, "apto"
    else:
        mult, label = R.SYN_INAPT, "fora de posição"
    if pro.position != slot.position:
        mult *= R.PRO_OFF_POSITION
        label += ", pro deslocado"
    return mult, label


def team_bonus(catalog: Catalog, lineup: Lineup, phase: str) -> float:
    if lineup.team_id is None:
        return 0.0
    count = sum(1 for s in lineup.slots if catalog.pro(s.pro_id).team == lineup.team_id)
    bonus = R.TEAM_BONUS[count]
    team = catalog.teams[lineup.team_id]
    pot = potential(lineup.team_rarity, team.required_rarity)
    favored = R.TACTICS[lineup.tactic]["favored"]
    if lineup.tactic == team.signature_tactic:
        if favored is None:
            bonus += R.TEAM_SIGNATURE_BALANCED_BONUS
        elif favored == phase:
            bonus += R.TEAM_SIGNATURE_TACTIC_BONUS
    return bonus * pot


def effective_power(catalog: Catalog, lineup: Lineup) -> float:
    """Poder efetivo do deck (build completa, com potencial e níveis): base do matchmaking por categoria."""
    return sum(slot_power(catalog, lineup, s, ph).pw for s in lineup.slots for ph in R.PHASES)


@dataclass(frozen=True)
class SlotPower:
    position: int
    hero: str
    phase: str
    pw: float
    push: float          # push do herói + itens ativos
    synergy_label: str
    factors: dict | None = None   # conta do poder (só com explain=True; console do playtester, PLAN-DOTA86-011)


def inventory(slot: Slot, phase: str, starting_idx=None, items_idx=None, mid_idx=None, catalog=None) -> list:
    """Itens ativos na fase (inventário de 6 slots).

    Itens comprados no Mid entram a partir do Mid. No Late, a fila do Late ocupa os slots primeiro.
    Índices None = tudo (potencial da build). Com o combate novo (`catalog.combat_v2`) ficam de fora os itens que
    ferem as regras e os já substituídos por uma evolução.
    """
    v2 = catalog is not None and catalog.combat_v2
    ignored = slot_problems(catalog, slot) if v2 else {}

    def take(queue, picked):
        rows = getattr(slot, queue)
        wanted = range(len(rows)) if picked is None else sorted(picked)
        return [rows[i] for i in wanted if i not in ignored.get(queue, ())]

    starting = take("starting", starting_idx)
    mid = [] if phase == "early" else take("mid_items", mid_idx)
    complete = take("items", items_idx) if phase == "late" else []
    if v2:
        gone = replaced(starting + mid + complete)
        starting, mid, complete = ([x for x in rows if id(x) not in gone] for rows in (starting, mid, complete))
    if phase == "early":
        return starting[:R.MAX_ITEMS]
    early_build = mid + starting
    if phase == "mid":
        return early_build[:R.MAX_ITEMS]
    complete = complete[:R.MAX_ITEMS]
    return complete + early_build[:R.MAX_ITEMS - len(complete)]


def slot_power(catalog: Catalog, lineup: Lineup, slot: Slot, phase: str,
               active: list | None = None, explain: bool = False) -> SlotPower:
    """PW do slot na fase. `active` = itens ativos (None = inventário da build completa, para previsões).

    explain=True devolve também `factors`, a conta completa (não muda o valor de pw)."""
    hero = catalog.heroes[slot.hero_id]
    pro = catalog.pro(slot.pro_id)
    base = hero.base[phase] * potential(slot.hero_rarity, hero.required_rarity)
    item_sum = 0.0
    flat = 0.0
    mult_passive = 1.0
    push = hero.push
    items = [] if explain else None
    for inst in (inventory(slot, phase, catalog=catalog) if active is None else active):
        if inst.durability <= 0:
            continue  # carta quebrada não entra
        item = catalog.items[inst.item_id]
        pot = potential(inst.rarity, item.required_rarity)
        if explain:
            items.append({"id": inst.item_id, "name": item.name, "rarity": inst.rarity, "potential": pot,
                          "attr": item_attr_value(hero, item) * pot, "push": item.push * pot,
                          "passive": item.passive if item.passive and item.passive["phase"] == phase else None})
        item_sum += item_attr_value(hero, item) * pot
        push += item.push * pot
        p = item.passive
        if p and p["phase"] == phase:
            if p["type"] == "phase_flat":
                flat += p["value"] * pot
            else:
                mult_passive += p["value"] * pot
    raw = base + item_sum + flat
    syn, label = synergy(catalog, slot)
    level = 1 + min(slot.pro_level, pro_level_cap(slot.pro_rarity, pro.required_rarity)) * R.PRO_LEVEL_BONUS
    tactic = R.TACTICS[lineup.tactic]["mult"][phase]
    team = 1 + team_bonus(catalog, lineup, phase)
    pw = raw * mult_passive * level * syn * tactic * team
    factors = None
    if explain:
        factors = {"hero": slot.hero_id, "hero_rarity": slot.hero_rarity, "pro": slot.pro_id,
                   "pro_rarity": slot.pro_rarity, "pro_level": slot.pro_level,
                   "base": hero.base[phase], "hero_potential": potential(slot.hero_rarity, hero.required_rarity),
                   "items": items, "item_sum": item_sum, "flat": flat, "raw": raw, "passive_mult": mult_passive,
                   "level_mult": level, "synergy": syn, "synergy_label": label, "tactic_mult": tactic,
                   "team_mult": team, "pw": pw, "push": push}
    return SlotPower(slot.position, hero.name, phase, pw, push, label, factors)
