"""Gera as amostras de replay versão 2 usadas por `npm run test:battle` (SPEC-DOTA86-023).

Uso: python -B tools/battle_fixture.py   →   tests/fixtures/battle_sample.json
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
SEEDS = (8, 259, 70)        # derrota comum, trono no mid, partida longa (com o catálogo de quando foram escolhidas)


def main() -> None:
    cat = load_catalog()
    replays = []
    for seed in SEEDS:
        (_, a), (_, b) = sample(cat, seed)
        replays.append(play_fight_match(cat, a, b, seed=seed).replay())
    OUT.write_text(json.dumps(replays, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
