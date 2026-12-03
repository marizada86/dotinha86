"""O índice de força prevê quem vence? Mede a vitória real por diferença de índice e a melhor escala da logística
(`strength.LOGISTIC_SCALE`; SPEC-DOTA86-040).

    python -B tools/index_sim.py [--seed N]      # sai com 1 se o erro da escala atual passar de MAX_ERROR
"""
from __future__ import annotations

import argparse
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import strength as ST  # noqa: E402
import pve_sim  # noqa: E402

PER_REFERENCE = 60          # decks de cada referência da calibração do circuito
PAIRS = 500
MATCHES = 20                # partidas por par
MAX_ERROR = 0.01            # erro quadrático médio aceito
GAPS = ((0, 0.5), (0.5, 1.5), (1.5, 3), (3, 6), (6, 12), (12, 25))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=86)
    a = ap.parse_args()
    cat = load_catalog()
    decks = [(d, ST.strength_index(cat, d)) for name in pve_sim.REF_LABEL
             for d in pve_sim.ref_pool(cat, name, a.seed * 100, PER_REFERENCE)]
    rng = random.Random(a.seed)
    data = []
    for _ in range(PAIRS):
        (x, ix), (y, iy) = rng.sample(decks, 2)
        wins = sum(play_match(cat, x, y, seed=rng.randrange(1 << 31)).winner == "A" for _ in range(MATCHES))
        data.append((ix - iy, wins / MATCHES))

    def error(scale: float) -> float:
        return sum((ST.expected_win(d, 0, scale) - w) ** 2 for d, w in data) / len(data)

    best = min((x / 100 for x in range(20, 801, 2)), key=error)
    now = error(ST.LOGISTIC_SCALE)
    print(f"seed {a.seed} · {len(decks)} decks · {PAIRS} pares × {MATCHES} partidas")
    print(f"escala atual {ST.LOGISTIC_SCALE}: erro {now:.4f} · melhor escala {best}: erro {error(best):.4f}")
    for lo, hi in GAPS:
        won = [w if d >= 0 else 1 - w for d, w in data if lo <= abs(d) < hi]
        if won:
            print(f"diferença {lo}–{hi}: {len(won)} pares, o de maior índice vence {statistics.mean(won):.0%}")
    return 0 if now <= MAX_ERROR else 1


if __name__ == "__main__":
    sys.exit(main())
