"""Catálogo e regras no formato que o front consome (GET /api/catalog).

Fica no motor para que a API e o fixture de paridade das cartas (SPEC-DOTA86-010 C1) usem a mesma fonte:
o front nunca copia constante de regra à mão.
"""
from __future__ import annotations

from . import rules as R
from .catalog import Catalog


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
        "rarity_durability": dict(R.RARITY_DURABILITY),
    }


def catalog_json(cat: Catalog) -> dict:
    return {
        "heroes": [{"id": h.id, "name": h.name, "attr": h.attr, "positions": list(h.positions),
                    "profile": h.profile, "base": h.base, "push": h.push, "farm": h.farm,
                    "required_rarity": h.required_rarity, "art_key": h.art_key}
                   for h in cat.heroes.values()],
        "items": [{"id": i.id, "name": i.name, "category": i.category, "tier": i.tier, "cost": i.cost,
                   "attrs": i.attrs, "push": i.push, "passive": i.passive, "required_rarity": i.required_rarity,
                   "art_key": i.art_key}
                  for i in cat.items.values()],
        "pros": [{"id": x.id, "name": x.name, "team": x.team, "position": x.position,
                  "signature_pool": list(x.signature_pool), "edition": x.edition,
                  "required_rarity": x.required_rarity}
                 for x in cat.pros.values()],
        "teams": [{"id": t.id, "name": t.name, "edition": t.edition, "signature_tactic": t.signature_tactic,
                   "required_rarity": t.required_rarity} for t in cat.teams.values()],
        "tactics": {k: v["label"] for k, v in R.TACTICS.items()},
        "rarities": list(R.RARITIES),
        "rules": rules_json(),
    }
