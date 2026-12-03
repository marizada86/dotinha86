"""Gera tests/fixtures/trace_sample.json: partidas com trace do motor para conferir o console do front.

O front confere `web/src/trace.js` (conta de cada duelo, filtros) contra este arquivo
(web/scripts/check_trace.mjs). SPEC-DOTA86-012 PT3b, critério U5.

Uso: python tools/trace_fixture.py
"""
from __future__ import annotations

import json
import random
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import random_lineup  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "trace_sample.json"


@mock.patch.object(R, "MATCH_ENGINE", "duels")      # o console do playtester só lê duelos
def build() -> dict:
    cat = load_catalog()
    rng = random.Random(8612)
    matches = []
    want_throne = True
    tries = 0
    # 2 partidas comuns (com e sem rolagem) e 1 que termina no trono
    while len(matches) < 3 and tries < 500:
        tries += 1
        a, b = random_lineup(cat, rng), random_lineup(cat, rng)
        seed = None if len(matches) == 1 else 5000 + tries
        res = play_match(cat, a, b, seed=seed, trace=True)
        if len(matches) == 2 and want_throne and res.reason != "throne":
            continue
        if len(matches) < 2 and res.reason == "throne":      # as 2 comuns não terminam no trono (só a 3ª)
            continue
        matches.append({"seed": seed, "winner": res.winner, "reason": res.reason, "trace": res.trace})
    heroes = {h.id: h.name for h in cat.heroes.values()}
    return {"heroes": heroes, "matches": matches}


if __name__ == "__main__":
    OUT.write_text(json.dumps(build(), ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"ok: {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} KB)")
