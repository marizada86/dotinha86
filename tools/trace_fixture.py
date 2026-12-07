"""Gera tests/fixtures/trace_sample.json: partidas com trace do motor para conferir o console do front.

O front confere `web/src/trace.js` (conta de cada duelo, filtros) contra este arquivo
(web/scripts/check_trace.mjs). SPEC-DOTA86-012 PT3b, critério U5.

Uso: python tools/trace_fixture.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.snapshot import lineup_from_json  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "trace_sample.json"
INPUTS = OUT.with_name("trace_inputs.json")


@mock.patch.object(R, "MATCH_ENGINE", "duels")      # o console do playtester só lê duelos
def build() -> dict:
    cat = load_catalog()
    matches = []
    for match in json.loads(INPUTS.read_text(encoding="utf-8")):
        a, b = lineup_from_json(match["a"]), lineup_from_json(match["b"])
        seed = match["seed"]
        res = play_match(cat, a, b, seed=seed, trace=True)
        matches.append({"seed": seed, "winner": res.winner, "reason": res.reason, "trace": res.trace})
    heroes = {h.id: h.name for h in cat.heroes.values()}
    return {"heroes": heroes, "matches": matches}


if __name__ == "__main__":
    OUT.write_text(json.dumps(build(), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"ok: {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
