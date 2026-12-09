"""Catálogo e regras no formato que o front consome (GET /api/catalog).

Fica no motor para que a API e o fixture de paridade das cartas (SPEC-DOTA86-010 C1) usem a mesma fonte:
o front nunca copia constante de regra à mão.
"""
from __future__ import annotations

from . import economy as E
from . import rules as R
from .catalog import Catalog, item_fits_build_list


def rules_json() -> dict:
    """Constantes que a carta precisa para mostrar números efetivos."""
    return {
        "potential_step": R.POTENTIAL_STEP,
        "max_level": R.MAX_LEVEL,
        "pro_level_cap_step": R.PRO_LEVEL_CAP_STEP,
        "pro_level_bonus": R.PRO_LEVEL_BONUS,
        "syn_signature": R.SYN_SIGNATURE,
        "team_bonus": {str(k): v for k, v in R.TEAM_BONUS.items()},
        "team_signature_tactic_bonus": R.TEAM_SIGNATURE_TACTIC_BONUS,
        "team_signature_balanced_bonus": R.TEAM_SIGNATURE_BALANCED_BONUS,
        "tactic_favored": {k: v["favored"] for k, v in R.TACTICS.items()},
        "rarity_durability": dict(R.RARITY_DURABILITY),                       # meio da faixa
        "rarity_durability_range": {r: list(v) for r, v in R.RARITY_DURABILITY_RANGE.items()},
        # números de cada tática, para o front descrever o que ela faz sem copiar constante (SPEC-009 fase 2)
        "tactics": {k: {"mult": v["mult"], "push_mult": v["push_mult"], "gold_mult": v["gold_mult"],
                        "tower_gold": v["tower_gold"], "mid_lane_weight": v["mid_lane_weight"],
                        "favored": v["favored"]} for k, v in R.TACTICS.items()},
        "syn_apt": R.SYN_APT, "syn_inapt": R.SYN_INAPT, "pro_off_position": R.PRO_OFF_POSITION,
        "starting_gold": R.STARTING_GOLD,
        "max_items": R.MAX_ITEMS,
        "xp_per_level_step": E.XP_PER_LEVEL_STEP,   # subir do nível n para n+1 custa este × n XP (prévia do treino)
    }


def build_rules_json() -> dict:
    """Regras de build para as lojas e o editor de deck (a conta é a mesma de dota86/builds.py)."""
    return {"basic_boot": R.BASIC_BOOT, "boot_upgrades": sorted(R.BOOT_UPGRADES), "basic_blink": R.BASIC_BLINK,
            "blink_upgrades": sorted(R.BLINK_UPGRADES), "upgrades": {k: list(v) for k, v in R.UPGRADES.items()}}


def catalog_json(cat: Catalog) -> dict:
    return {
        "heroes": [{"id": h.id, "name": h.name, "attr": h.attr, "positions": list(h.positions),
                    "profile": h.profile, "base": h.base, "push": h.push, "farm": h.farm,
                    "required_rarity": h.required_rarity, "art_key": h.art_key}
                   for h in cat.heroes.values()],
        "items": [{"id": i.id, "name": i.name, "category": i.category, "tier": i.tier, "cost": i.cost,
                   "attrs": i.attrs, "push": i.push, "passive": i.passive, "required_rarity": i.required_rarity,
                   "art_key": i.art_key, "build_lists": [queue for queue in R.BUILD_LISTS if item_fits_build_list(i, queue)],
                   **({} if i.sell is None else {"sell": i.sell}),
                   **({} if i.positions is None else {"positions": list(i.positions)})}
                  for i in cat.items.values()],
        "pros": [{"id": x.id, "name": x.name, "team": x.team, "position": x.position,
                  "signature_pool": list(x.signature_pool), "edition": x.edition,
                  "required_rarity": x.required_rarity, "art_key": x.art_key}
                 for x in cat.pros.values()],
        "teams": [{"id": t.id, "name": t.name, "edition": t.edition, "signature_tactic": t.signature_tactic,
                   "required_rarity": t.required_rarity, "art_key": t.art_key, "colors": list(t.colors)}
                  for t in cat.teams.values()],
        "tactics": {k: v["label"] for k, v in R.TACTICS.items()},
        "rarities": list(R.RARITIES),
        "rules": {**rules_json(), **({"builds": build_rules_json()} if cat.combat_v2 else {})},
        # vantagens entre heróis (PLAN-075 lote F): só com o combate novo; as telas mostram antes da luta
        **({"counters": {"cap": R.COUNTER_CAP, "force": dict(R.COUNTER_FORCE),
                         "pairs": [{"adv": a, "vs": v, "force": next(k for k, x in R.COUNTER_FORCE.items() if x == f),
                                    "reason": cat.counter_notes.get((a, v), "")} for (a, v), f in cat.counters.items()]}}
           if cat.combat_v2 else {}),
    }
