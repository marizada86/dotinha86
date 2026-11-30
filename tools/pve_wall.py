"""Muro Amador → Regional (SPEC-DOTA86-005 §9 item 1): quantos dias até vencer a etapa 6.

Jogador gratuito ativo: fecha o Amador no dia 1; depois, por dia, joga as partidas com recompensa
cheia na etapa 5 (o Amador não gasta durabilidade) e, se o deck já passa, desafia a etapa 6. Gasta
Pontos em baús (grátis + comprados, até o limite do dia) e remonta o deck com "Preencher com a
coleção". Sem fusão nem carta avulsa (estimativa conservadora). Mede a vitória do deck do fim de
cada dia contra o bot da etapa 6 (sem desgaste) e conta os dias até ≥ 50%.

    python -B tools/pve_wall.py --players 200 --days 21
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

from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from pve_sim import new_collection, pct  # noqa: E402

WALL = 6               # 1ª etapa do Regional
GOAL = 0.5
EVAL = 40              # partidas para medir a vitória do deck do dia


def chest(cat, rng, cards):
    pools = {
        "item_complete": sorted(i for i, it in cat.items.items() if it.tier == "complete"),
        "item_initial": sorted(i for i, it in cat.items.items() if it.tier == "initial"),
        "hero": sorted(cat.heroes), "pro": sorted(cat.pros), "team": sorted(cat.teams),
    }
    for key, rar in E.draw_chest_slots(rng):
        kind = "item" if key.startswith("item") else key
        cards.append([kind, rng.choice(pools[key]), rar, R.RARITY_DURABILITY[rar] if kind == "item" else None])


def wr(cat, lu, stage, rng, n=EVAL):
    return sum(play_match(cat, lu, pve.stage_bot(cat, stage), seed=rng.randrange(1 << 31)).winner == "A"
               for _ in range(n)) / n


def run(cat, seed, days):
    rng = random.Random(seed)
    cards = new_collection(cat, rng)
    points = 0
    # dia 1: fecha o Amador (1ª vitória paga 5 × 20 Pontos e o baú do circuito)
    points += 5 * E.PVE_FIRST_CLEAR[1][0]
    for _ in range(E.PVE_CIRCUIT_CLEAR[1][0]):
        chest(cat, rng, cards)
    curve = []
    for day in range(1, days + 1):
        lu = pve.collection_deck(cat, [tuple(c) for c in cards])
        matches = E.DAILY_FULL_REWARD_MATCHES - (5 if day == 1 else 0)
        for _ in range(matches):              # farm na etapa 5 (sem desgaste)
            won = play_match(cat, lu, pve.stage_bot(cat, 5), seed=rng.randrange(1 << 31)).winner == "A"
            points += E.POINTS_WIN if won else E.POINTS_LOSS
        chest(cat, rng, cards)                 # baú grátis do dia
        for _ in range(E.DAILY_CHESTS["free"]):
            if points < E.CHEST_PRICE:
                break
            points -= E.CHEST_PRICE
            chest(cat, rng, cards)
        lu = pve.collection_deck(cat, [tuple(c) for c in cards])
        w = wr(cat, lu, WALL, rng)
        curve.append(w)
        if w >= GOAL:
            return day, curve
    return None, curve


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--players", type=int, default=200)
    ap.add_argument("--days", type=int, default=21)
    ap.add_argument("--seed", type=int, default=86)
    a = ap.parse_args()
    cat = load_catalog()
    results = [run(cat, a.seed * 1000 + i, a.days) for i in range(a.players)]
    days = [d for d, _ in results if d is not None]
    reached = len(days) / len(results)
    print(f"jogadores: {a.players} · alcançaram {GOAL:.0%} na etapa {WALL} em até {a.days} dias: {reached:.0%}")
    if days:
        print(f"dias (entre os que alcançaram): mediana {statistics.median(days)} · P25 {pct(days, .25)} · "
              f"P75 {pct(days, .75)} · P90 {pct(days, .9)}")
    for d in (1, 3, 7, 14):
        vals = [c[min(d, len(c)) - 1] for _, c in results]
        print(f"vitória média na etapa {WALL} no fim do dia {d}: {statistics.mean(vals):.0%}")


if __name__ == "__main__":
    main()
