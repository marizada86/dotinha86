"""Gera as amostras de replay versão 2 usadas por `npm run test:battle` (SPEC-DOTA86-023).

Uso: python -B tools/battle_fixture.py        →   tests/fixtures/battle_sample.json
     python -B tools/battle_fixture.py --v2   →   tests/fixtures/battle_sample_v2.json (quatro fases)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402
from fight_match import sample  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "battle_sample.json"
OUT_V2 = ROOT / "tests" / "fixtures" / "battle_sample_v2.json"
SEEDS_V2 = (8, 70)         # chave do combate novo ligada; as duas passam do super-late
SEEDS = (8, 259, 70)        # derrota comum, trono no mid, partida longa (com o catálogo de quando foram escolhidas)


def main() -> None:
    v2 = "--v2" in sys.argv[1:]
    cat = load_catalog(combat_v2=v2)
    out = OUT_V2 if v2 else OUT
    replays = []
    for seed in SEEDS_V2 if v2 else SEEDS:
        (_, a), (_, b) = sample(cat, seed)
        replays.append(play_fight_match(cat, a, b, seed=seed).replay())
    out.write_text(json.dumps(replays, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
