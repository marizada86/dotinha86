"""Previsão de build e de potencial para a tela de montagem do deck (SPEC-DOTA86-004 B8).

Usa o ouro médio da posição (renda base × farm do herói × tática), sem bônus de duelo nem
recuperação: é uma estimativa conservadora de quando cada item chega.
"""
from __future__ import annotations

from . import rules as R
from .builds import slot_problems
from .catalog import Catalog
from .model import Lineup
from .power import effective_power, potential, pro_level_cap
from .shops import buy_queue

SHOP_LABEL = {None: "inicial", "early": "fim do early", "mid": "late"}


def expected_income(catalog: Catalog, lineup: Lineup, position: int, phase: str) -> float:
    slot = lineup.slot(position)
    hero = catalog.heroes[slot.hero_id]
    gmult = R.TACTICS[lineup.tactic]["gold_mult"][phase]
    return R.POSITION_GOLD[position][phase] * hero.farm * gmult


def forecast_build(catalog: Catalog, lineup: Lineup) -> dict:
    """Para cada posição: em qual loja cada item deve ser comprado (ou "não chega")."""
    out = {}
    for slot in lineup.slots:
        pos = slot.position
        gold = float(R.STARTING_GOLD)
        nxt = dict.fromkeys(R.BUILD_LISTS, 0)
        arrival = {queue: [None] * len(getattr(slot, queue)) for queue in R.BUILD_LISTS}
        ignored = slot_problems(catalog, slot) if catalog.combat_v2 else {}
        held: list = []
        for name, after, _tier in R.SHOPS:
            if after is not None:
                gold += expected_income(catalog, lineup, pos, after)
            for lst in (R.SHOP_QUEUES_V2 if catalog.combat_v2 else R.SHOP_QUEUES)[name]:
                queue = getattr(slot, lst)
                gold, nxt[lst], bought, skipped = buy_queue(catalog, queue, nxt[lst], gold, ignored.get(lst, ()), held)
                for index in bought:
                    arrival[lst][index] = name
                for index in skipped:
                    arrival[lst][index] = "quebrado"
                if catalog.combat_v2 and nxt[lst] < len(queue):
                    break
        for lst, bad in ignored.items():
            for index in bad:
                arrival[lst][index] = "fora da regra"
        out[pos] = {
            lst: [{"item": inst.item_id, "loja": arrival[lst][i] or "não chega",
                   "potencial": potential(inst.rarity, catalog.items[inst.item_id].required_rarity)}
                  for i, inst in enumerate(getattr(slot, lst))]
            for lst in R.BUILD_LISTS
        }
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
