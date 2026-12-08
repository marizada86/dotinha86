"""Montagem de lineups para simulação: aleatória e com critério."""
from __future__ import annotations

import random

from . import rules as R
from .builds import compatible, room_sales
from .catalog import Catalog
from .model import ItemInstance, Lineup, Slot
from .power import item_attr_value

RARITY_WEIGHTS = (("common", 0.6), ("rare", 0.25), ("epic", 0.1), ("legendary", 0.05))
SMART_STARTING = 4          # quantos iniciais o montador com critério coloca
RANDOM_STARTING = 3


def fresh(catalog: Catalog, item_id: str, rarity: str | None = None) -> ItemInstance:
    """Carta de item nova. rarity=None → no requisito do item (potencial 100%)."""
    if item_id not in catalog.items:
        raise KeyError(item_id)
    rarity = rarity or catalog.items[item_id].required_rarity
    return ItemInstance(item_id, rarity, R.RARITY_DURABILITY[rarity])


def random_rarity(rng: random.Random, at_least: str = "common") -> str:
    """Raridade aleatória, nunca abaixo de `at_least` (simulações de deck a 100%)."""
    pairs = [(r, w) for r, w in RARITY_WEIGHTS if R.RARITIES.index(r) >= R.RARITIES.index(at_least)]
    if not pairs:
        return at_least
    return rng.choices([r for r, _ in pairs], [w for _, w in pairs])[0]


def as_common(lineup: Lineup) -> Lineup:
    """Cópia do lineup com todas as cartas Comuns (coleção inicial)."""
    import copy
    lu = copy.deepcopy(lineup)
    lu.team_rarity = "common"
    for s in lu.slots:
        s.pro_rarity = s.hero_rarity = "common"
        for inst in s.items + s.starting + s.mid_items:
            inst.rarity = "common"
            inst.max_durability = min(inst.max_durability, R.RARITY_DURABILITY_RANGE["common"][1])
            inst.durability = min(inst.durability, inst.max_durability)
    return lu


def ids_of_tier(catalog: Catalog, tier: str) -> list[str]:
    return sorted(i for i, it in catalog.items.items() if it.tier == tier)


def random_lineup(catalog: Catalog, rng: random.Random, level: int = 10,
                  tactic: str | None = None, team_id: str | None = "random") -> Lineup:
    """Pro aleatório de cada posição, herói apto aleatório, iniciais e completos aleatórios em ordem aleatória."""
    complete = ids_of_tier(catalog, "complete")
    initial = ids_of_tier(catalog, "initial")
    slots = []
    taken = set()                       # um herói por time
    for pos in R.POSITIONS:
        pro = rng.choice(sorted(p.id for p in catalog.bot_pros().values() if p.position == pos))
        hero = rng.choice(sorted(h.id for h in catalog.heroes.values() if pos in h.positions and h.id not in taken))
        taken.add(hero)
        items = [fresh(catalog, i, random_rarity(rng, catalog.items[i].required_rarity))
                 for i in rng.sample(complete, R.MAX_ITEMS)]
        starting = [fresh(catalog, i, random_rarity(rng, catalog.items[i].required_rarity))
                    for i in rng.sample(initial, RANDOM_STARTING)]
        slots.append(Slot(pos, pro, hero, items, level, starting))
    if team_id == "random":
        team_id = rng.choice(sorted(catalog.bot_teams()))
    return Lineup(slots, team_id, tactic or rng.choice(sorted(R.TACTICS)), "aleatório")


def _value(hero, item) -> float:
    """Valor aproximado do item para o herói: atributo + passiva fixa (para itens iniciais)."""
    v = item_attr_value(hero, item)
    if item.passive and item.passive["type"] == "phase_flat":
        v += item.passive["value"]
    return v


def pick_for(catalog: Catalog, position: int | None, ranked, n: int, taken=()) -> list[str]:
    """Os primeiros `n` de `ranked` que valem juntos (e junto de `taken`) para a posição; sem o combate novo, os
    primeiros `n`."""
    if not catalog.combat_v2:
        return list(ranked)[:n]
    if position is None:
        raise ValueError("o combate novo escolhe itens por posição")
    chosen: list[str] = []
    for item_id in ranked:
        if len(chosen) == n:
            break
        if compatible(catalog, position, [*taken, *chosen], item_id):
            chosen.append(item_id)
    return chosen


def best_items(catalog: Catalog, hero_id: str, n: int = R.MAX_ITEMS, tier: str = "complete",
               position: int | None = None, taken=()) -> list[str]:
    """Os n itens do tipo de maior valor para o herói, comprados do mais barato ao mais caro.

    (Ordenar por valor por ouro favorece consumíveis baratos com passiva; por isso usa o valor total.)
    """
    hero = catalog.heroes[hero_id]
    pool = ids_of_tier(catalog, tier)
    ranked = sorted(pool, key=lambda i: (-_value(hero, catalog.items[i]), catalog.items[i].cost, i))
    chosen = pick_for(catalog, position, ranked, n, taken)
    return sorted(chosen, key=lambda i: (catalog.items[i].cost, i))


BOOTS = {"boots_of_speed", "tranquil_boots", "arcane_boots", "phase_boots", "power_treads"}


def best_starting(catalog: Catalog, hero_id: str, n: int = SMART_STARTING, position: int | None = None) -> list[str]:
    """Iniciais com critério: o primeiro cabe no ouro inicial; no máximo uma bota; depois do mais barato ao mais caro."""
    hero = catalog.heroes[hero_id]
    ranked = sorted(ids_of_tier(catalog, "initial"),
                    key=lambda i: (-_value(hero, catalog.items[i]), catalog.items[i].cost, i))
    if catalog.combat_v2:
        ranked = [i for i in ranked if position in catalog.items[i].positions]
    first = next(i for i in ranked if catalog.items[i].cost <= R.STARTING_GOLD)
    rest, boots = [], first in BOOTS
    for i in ranked:
        if i == first or (i in BOOTS and boots) or not compatible(catalog, position or 0, [first, *rest], i):
            continue
        boots = boots or i in BOOTS
        rest.append(i)
        if len(rest) == n - 1:
            break
    return [first] + sorted(rest, key=lambda i: (catalog.items[i].cost, i))


def smart_slot_items(catalog: Catalog, hero_id: str, rarity: str | None = None, position: int | None = None):
    start_ids = best_starting(catalog, hero_id, position=position)
    items = [fresh(catalog, i, rarity) for i in best_items(catalog, hero_id, position=position, taken=start_ids)]
    return items, [fresh(catalog, i, rarity) for i in start_ids]


def smart_lineup(catalog: Catalog, team_id: str, rng: random.Random, level: int = 10,
                 tactic: str | None = None, rarity: str | None = None) -> Lineup:
    """Line-up completa de um time, herói do pool assinatura apto, itens de melhor valor por ouro.

    Tática: a assinatura do time, salvo se `tactic` for informada.
    """
    slots = []
    taken = set()                       # um herói por time
    for pos in R.POSITIONS:
        pro = next(p for p in catalog.pros.values() if p.team == team_id and p.position == pos)
        pool = [h for h in pro.signature_pool if pos in catalog.heroes[h].positions and h not in taken] \
            or [h.id for h in catalog.heroes.values() if pos in h.positions and h.id not in taken]
        hero = rng.choice(sorted(pool))
        taken.add(hero)
        items, starting = smart_slot_items(catalog, hero, rarity, pos)
        slot = Slot(pos, pro.id, hero, items, level, starting)
        slot.sales = room_sales(catalog, slot)
        slots.append(slot)
    return Lineup(slots, team_id, tactic or catalog.teams[team_id].signature_tactic, f"critério {team_id}")
