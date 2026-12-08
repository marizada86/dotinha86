"""Previsão de build e de potencial para a tela de montagem do deck (SPEC-DOTA86-004 B8).

Usa o ouro médio da posição (renda base × farm do herói × tática), sem bônus de duelo nem
recuperação: é uma estimativa conservadora de quando cada item chega.
"""
from __future__ import annotations

from . import rules as R
from .builds import sale_problems, sales_by_target, slot_problems
from .catalog import Catalog
from .match_economy import lane_creeps
from .model import Lineup
from .power import effective_power, potential, pro_level_cap
from .shops import buy_queue, next_purchase

SHOP_LABEL = {None: "inicial", "early": "fim do early", "mid": "late"}


def expected_income(catalog: Catalog, lineup: Lineup, position: int, phase: str) -> float:
    slot = lineup.slot(position)
    hero = catalog.heroes[slot.hero_id]
    gmult = R.TACTICS[lineup.tactic]["gold_mult"][phase]
    return R.POSITION_GOLD[position][phase] * hero.farm * gmult


def expected_gold(catalog: Catalog, lineup: Lineup, position: int, minute: float) -> float:
    """Combate novo: ouro acumulado esperado até `minute`, só com passivo e creeps (sem abates nem torres)."""
    hero = catalog.heroes[lineup.slot(position).hero_id]
    gold = R.STARTING_GOLD + R.PASSIVE_GOLD * minute
    t, hits = 0.0, 0.0
    for end, total in zip(R.FORECAST_MINUTES, R.FORECAST_LAST_HITS[position]):
        if t >= minute:
            break
        step = min(minute, end) - t
        phase = "early" if t < R.FIGHT_V2_EARLY_END else "mid" if t < R.FIGHT_MID_END else "late"
        tactic = R.TACTICS[lineup.tactic]["gold_mult"].get(phase, 1.0)
        gold += (total - hits) * step / (end - t) * lane_creeps(t)[0] * hero.farm * tactic
        t, hits = end, total
    return gold


def _forecast_v2(catalog: Catalog, lineup: Lineup) -> dict:
    """Quando cada item deve chegar com a compra na hora, os 6 espaços, as vendas marcadas e os consumíveis.

    Os marcos usam os nomes das lojas que a tela já conhece: "inicial" (na saída), "fim do early" (até 25 min) e
    "late" (até 40 min)."""
    out = {}
    for slot in lineup.slots:
        pos = slot.position
        arrival = {queue: [None] * len(getattr(slot, queue)) for queue in R.BUILD_LISTS}
        ignored, sales = slot_problems(catalog, slot), sales_by_target(catalog, slot)
        nxt = dict.fromkeys(R.BUILD_LISTS, 0)
        held: list = []
        spent = 0.0                                          # compras menos o que as vendas devolveram
        full = None
        for minute in range(int(R.FORECAST_MINUTES[-1]) + 1):
            if minute == R.FIGHT_V2_EARLY_END:
                held = [x for x in held if x not in R.CONSUMABLES]
            lists = R.BUILD_LISTS[:1 if minute < R.FIGHT_V2_EARLY_END else 2 if minute < R.FIGHT_MID_END else 3]
            name = "inicial" if minute == 0 else "fim do early" if minute <= R.FIGHT_MID_END else "late"
            full = None
            for lst in lists:
                queue = getattr(slot, lst)
                while nxt[lst] < len(queue):
                    index, inst = nxt[lst], queue[nxt[lst]]
                    if index in ignored.get(lst, ()):
                        nxt[lst] += 1
                        continue
                    if inst.durability <= 0:
                        arrival[lst][index] = "quebrado"
                        nxt[lst] += 1
                        continue
                    cost, consumed, sold, value, fits = next_purchase(catalog, inst.item_id, held, sales)
                    if not fits:
                        full = (lst, index)
                        break
                    if expected_gold(catalog, lineup, pos, minute) - spent + value < cost:
                        break
                    for gone in (*sold, *consumed):
                        held.remove(gone)
                    held.append(inst.item_id)
                    spent += cost - value
                    arrival[lst][index] = name
                    nxt[lst] += 1
                if nxt[lst] < len(queue):
                    break
        if full:
            arrival[full[0]][full[1]] = "sem espaço"
        for lst, bad in ignored.items():
            for index in bad:
                arrival[lst][index] = "fora da regra"
        out[pos] = _rows(catalog, slot, arrival)
    return out


def build_sequence(catalog: Catalog, slot) -> dict:
    """A sequência de compra e venda de um herói, sem contar o ouro (SPEC-DOTA86-075-D S9): preço de cada passo, o que
    é vendido ou substituído e os espaços ocupados depois dele. `sales` traz o motivo de cada venda não valer."""
    ignored, sales = slot_problems(catalog, slot), sales_by_target(catalog, slot)
    held: list = []
    steps, full, consumed_done = [], False, False
    for queue in R.BUILD_LISTS:
        expired: list = []
        if queue != "starting" and not consumed_done:
            consumed_done = True
            expired = [x for x in held if x in R.CONSUMABLES]
            held = [x for x in held if x not in R.CONSUMABLES]
        for index, inst in enumerate(getattr(slot, queue)):
            step = {"queue": queue, "index": index, "item": inst.item_id, "price": None, "sold": [], "replaces": [],
                    "expired": expired, "problem": None}
            expired = []
            if index in ignored[queue]:
                step["problem"] = ignored[queue][index]
            elif inst.durability <= 0:
                step["problem"] = "quebrado"
            elif full:
                step["problem"] = "espera o item anterior"
            else:
                cost, consumed, sold, _, fits = next_purchase(catalog, inst.item_id, held, sales)
                step["price"] = cost
                if fits:
                    for gone in (*sold, *consumed):
                        held.remove(gone)
                    held.append(inst.item_id)
                    step["sold"] = [{"item": x, "value": catalog.items[x].sell} for x in sold]
                    step["replaces"] = list(consumed)
                else:
                    step["problem"], full = "sem espaço", True
            step["inventory"] = list(held)
            steps.append(step)
    return {"steps": steps, "sales": sale_problems(catalog, slot)}


def _rows(catalog: Catalog, slot, arrival) -> dict:
    return {lst: [{"item": inst.item_id, "loja": arrival[lst][i] or "não chega",
                   "potencial": potential(inst.rarity, catalog.items[inst.item_id].required_rarity)}
                  for i, inst in enumerate(getattr(slot, lst))]
            for lst in R.BUILD_LISTS}


def forecast_build(catalog: Catalog, lineup: Lineup) -> dict:
    """Para cada posição: em qual loja cada item deve ser comprado (ou "não chega")."""
    if catalog.combat_v2:
        return _forecast_v2(catalog, lineup)
    out = {}
    for slot in lineup.slots:
        pos = slot.position
        gold = float(R.STARTING_GOLD)
        nxt = dict.fromkeys(R.BUILD_LISTS, 0)
        arrival = {queue: [None] * len(getattr(slot, queue)) for queue in R.BUILD_LISTS}
        for name, after, _tier in R.SHOPS:
            if after is not None:
                gold += expected_income(catalog, lineup, pos, after)
            for lst in R.SHOP_QUEUES[name]:
                queue = getattr(slot, lst)
                gold, nxt[lst], bought, skipped = buy_queue(catalog, queue, nxt[lst], gold)
                for index in bought:
                    arrival[lst][index] = name
                for index in skipped:
                    arrival[lst][index] = "quebrado"
        out[pos] = _rows(catalog, slot, arrival)
    return out


def card_potentials(catalog: Catalog, lineup: Lineup) -> dict:
    """Potencial de pro (teto de nível), herói e time, para destacar o que ainda não rende 100%."""
    slots = {}
    for s in lineup.slots:
        pro = catalog.pro(s.pro_id)
        hero = catalog.heroes[s.hero_id]
        slots[s.position] = {
            "pro": {"id": pro.id, "raridade": s.pro_rarity, "requisito": pro.required_rarity,
                    "teto_nivel": pro_level_cap(s.pro_rarity, pro.required_rarity), "nivel": s.pro_level},
            "hero": {"id": hero.id, "raridade": s.hero_rarity, "requisito": hero.required_rarity,
                     "potencial": potential(s.hero_rarity, hero.required_rarity)},
        }
    team = None
    if lineup.team_id:
        t = catalog.teams[lineup.team_id]
        team = {"id": t.id, "raridade": lineup.team_rarity, "requisito": t.required_rarity,
                "potencial": potential(lineup.team_rarity, t.required_rarity)}
    return {"slots": slots, "team": team, "poder_efetivo": round(effective_power(catalog, lineup), 1)}
