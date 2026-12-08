"""Gera tests/fixtures/build_rules.json: catálogo do combate novo e casos resolvidos pelo motor, para o front conferir
que aplica as mesmas regras de build (SPEC-DOTA86-075-A). Uso: python -B tools/build_rules_fixture.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog  # noqa: E402
from dota86.builds import price, problems  # noqa: E402
from dota86.export import catalog_json  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "build_rules.json"
# famílias que o sorteio visita mais, para os casos baterem nas regras
FOCUS = ("boots_of_speed", "power_treads", "phase_boots", "guardian_greaves", "boots_of_travel", "mekansm",
         "blink_dagger", "swift_blink", "arcane_blink", "sange", "yasha", "kaya", "sange_and_yasha", "kaya_and_sange",
         "urn_of_shadows", "spirit_vessel", "vanguard", "crimson_guard", "diffusal_blade", "disperser")


def case(cat, position, ids) -> dict:
    why = problems(cat, position, ids)
    held, paid = [], []
    for item_id, reason in zip(ids, why):
        if reason:
            paid.append(None)
            continue
        cost, consumed = price(cat, item_id, held)
        for base in consumed:
            held.remove(base)
        held.append(item_id)
        paid.append(cost)
    return {"position": position, "items": ids, "problems": why, "paid": paid}


def build() -> dict:
    cat = load_catalog(combat_v2=True)
    data = catalog_json(cat)
    rng = random.Random(75)
    every = sorted(cat.items)
    cases = []
    for _ in range(300):
        position = rng.randint(1, 5)
        mine = [i for i in every if position in cat.items[i].positions]
        family = [i for i in FOCUS if position in cat.items[i].positions]
        ids = [rng.choice(rng.choices([every, mine, family], [1, 3, 6])[0]) for _ in range(rng.randint(2, 9))]
        cases.append(case(cat, position, ids))
    return {"catalog": {"items": sorted(data["items"], key=lambda item: item["id"]), "heroes": [], "pros": [],
                        "teams": [], "rules": {k: data["rules"][k] for k in ("starting_gold", "max_items", "builds")}},
            "cases": cases}


if __name__ == "__main__":
    OUT.write_text(json.dumps(build(), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8",
                   newline="\n")
    print(f"gravado: {OUT}")
