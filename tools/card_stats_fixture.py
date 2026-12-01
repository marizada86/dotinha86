"""Gera tests/fixtures/card_stats.json: casos de carta com os números esperados calculados pelo motor.

O front confere `cardStats` contra este arquivo (web/scripts/check_card_stats.mjs); o teste
tests/test_card_stats.py falha se o arquivo ficar velho em relação ao motor. SPEC-DOTA86-010 C1 (K1).

Uso: python tools/card_stats_fixture.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.export import catalog_json  # noqa: E402
from dota86.power import potential, pro_level_cap  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "card_stats.json"


def _below(required: str, steps: int) -> str:
    return R.RARITIES[max(0, R.RARITIES.index(required) - steps)]


def build() -> dict:
    cat = load_catalog()
    heroes = sorted(cat.heroes.values(), key=lambda h: h.id)
    items = sorted(cat.items.values(), key=lambda i: i.id)
    pros = sorted(cat.pros.values(), key=lambda p: p.id)
    teams = sorted(cat.teams.values(), key=lambda t: t.id)

    hero_hi = next(h for h in heroes if h.required_rarity != "common")
    hero_lo = next(h for h in heroes if h.required_rarity == "rare")
    item_flat = next(i for i in items if i.passive and i.passive["type"] == "phase_flat")
    item_mult = next(i for i in items if i.passive and i.passive["type"] == "phase_mult"
                     and i.required_rarity != "common")
    pro = next(p for p in pros if R.RARITIES.index(p.required_rarity) >= 2)
    team_fav = next(t for t in teams if R.TACTICS[t.signature_tactic]["favored"])
    team_bal = next(t for t in teams if not R.TACTICS[t.signature_tactic]["favored"])

    cases = []

    def hero_case(h, rarity):
        pot = potential(rarity, h.required_rarity)
        cases.append({"card": {"kind": "hero", "card_id": h.id, "rarity": rarity},
                      "expected": {"potential": pot,
                                   "phases": {ph: h.base[ph] * pot for ph in R.PHASES},
                                   "push": h.push, "farm": h.farm}})

    def item_case(i, rarity):
        pot = potential(rarity, i.required_rarity)
        cases.append({"card": {"kind": "item", "card_id": i.id, "rarity": rarity},
                      "expected": {"potential": pot,
                                   "attrs": {k: v * pot for k, v in i.attrs.items() if v},
                                   "push": i.push * pot,
                                   "passive_value": i.passive["value"] * pot if i.passive else None}})

    def pro_case(p, rarity, level):
        cap = pro_level_cap(rarity, p.required_rarity)
        cases.append({"card": {"kind": "pro", "card_id": p.id, "rarity": rarity, "level": level, "xp": 0},
                      "expected": {"potential": potential(rarity, p.required_rarity), "cap": cap,
                                   "levelBonus": min(level, cap) * R.PRO_LEVEL_BONUS,
                                   "signatureBonus": R.SYN_SIGNATURE - 1}})

    def team_case(t, rarity):
        pot = potential(rarity, t.required_rarity)
        fav = R.TACTICS[t.signature_tactic]["favored"]
        sig = R.TEAM_SIGNATURE_TACTIC_BONUS if fav else R.TEAM_SIGNATURE_BALANCED_BONUS
        cases.append({"card": {"kind": "team", "card_id": t.id, "rarity": rarity},
                      "expected": {"potential": pot, "favored": fav, "signatureBonus": sig * pot,
                                   "bonusByCount": {str(n): R.TEAM_BONUS[n] * pot for n in (2, 3, 4, 5)}}})

    hero_case(hero_hi, hero_hi.required_rarity)
    hero_case(hero_hi, _below(hero_hi.required_rarity, 1))
    hero_case(hero_lo, "legendary")
    item_case(item_flat, item_flat.required_rarity)
    item_case(item_mult, _below(item_mult.required_rarity, 2))
    pro_case(pro, _below(pro.required_rarity, 2), R.MAX_LEVEL - 2)
    pro_case(pro, pro.required_rarity, 7)
    team_case(team_fav, _below(team_fav.required_rarity, 1))
    team_case(team_bal, team_bal.required_rarity)

    full = catalog_json(cat)
    used = {c["card"]["card_id"] for c in cases} | set(pro.signature_pool) | {pro.team}
    subset = {k: ([x for x in v if x["id"] in used] if isinstance(v, list) and k != "rarities" else v)
              for k, v in full.items()}
    return {"generated_by": "tools/card_stats_fixture.py", "catalog": subset, "cases": cases}


def dumps(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(dumps(build()), encoding="utf-8", newline="\n")
    print(f"ok: {OUT.relative_to(ROOT)}")
