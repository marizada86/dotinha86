"""Mostra uma partida do motor por lutas (SPEC-DOTA86-022), mesmo com a chave desligada.

Uso: python -B tools/fight_match.py [SEED] [--lojas]
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from dota86 import load_catalog  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402


def sample(cat, seed: int):
    """Dois times e seus decks sorteados pela seed: ((time A, deck A), (time B, deck B))."""
    rng = random.Random(seed)
    teams = sorted(t for t in cat.bot_teams() if sum(1 for p in cat.pros.values() if p.team == t) >= 5)
    decks = []
    for team in rng.sample(teams, len(teams)):
        try:
            decks.append((team, smart_lineup(cat, team, rng)))
        except StopIteration:       # time sem heróis suficientes para montar um deck
            continue
        if len(decks) == 2:
            break
    return decks


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    nums = [x for x in sys.argv[1:] if x.isdigit()]
    seed = int(nums[0]) if nums else 86
    cat = load_catalog()
    (ta, a), (tb, b) = sample(cat, seed)
    res = play_fight_match(cat, a, b, seed=seed)
    print(f"A = {cat.teams[ta].name} · B = {cat.teams[tb].name} · seed {seed}")
    for line in res.log:
        if "--lojas" in sys.argv or not line.startswith("[LOJA"):
            print(line)
    print(f"vence {res.winner} aos {res.minutes:.0f} min ({res.ended_phase}), {len(res.fights)} confrontos")


if __name__ == "__main__":
    main()
