"""M5.1: o MMR separa os jogadores? (SPEC-DOTA86-019 §5).

Cada jogador tem um deck fixo (população de `pvp_sim.make_deck`). A "habilidade real" é a taxa de vitória do deck contra
decks sorteados da população, jogada no motor. Em cada rodada todo jogador desafia um oponente da lista que a regra real
daria (`--rule mmr`: `draw_opponent`, sorteado e sem escolha; `--rule forca`: a de antes); a partida é jogada no motor; só o desafiante muda de MMR. Sem oponente
humano na faixa, o desafio é contra bot e não conta. Não simula o limite de 3 por defensor por dia nem o deck evoluindo.

    python -B tools/mmr_sim.py [--rule mmr|forca] [--rev N]
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import strength as ST  # noqa: E402
from pvp_sim import make_deck  # noqa: E402

POOL = 500
ABILITY_MATCHES = 200
ROUNDS = 300
SIZES = ((10, 10), (50, 6), (500, 1))      # (jogadores, repetições para tirar o ruído)


def build_pool(cat, rng):
    decks = [make_deck(cat, rng) for _ in range(POOL)]
    for d in decks:
        d["index"] = ST.strength_index(cat, d["lineup"])
    for i, d in enumerate(decks):
        wins = 0
        for _ in range(ABILITY_MATCHES):
            j = rng.randrange(POOL - 1)
            o = decks[j + (j >= i)]
            wins += play_match(cat, d["lineup"], o["lineup"], seed=rng.randrange(1 << 31)).winner == "A"
        d["ability"] = wins / ABILITY_MATCHES
    return decks


def ranks(xs):
    order = sorted(range(len(xs)), key=xs.__getitem__)
    out = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def spearman(a, b):
    return statistics.correlation(ranks(a), ranks(b))


def run(cat, players, rng, pick, rule, mmr_range=None):
    n = len(players)
    mmr, played, wins = [E.MMR_START] * n, [0] * n, [0] * n
    cands = [(i, p["index"]) for i, p in enumerate(players)]
    snap, bots = {}, 0
    for rnd in range(1, ROUNDS + 1):
        for i in rng.sample(range(n), n):
            me = players[i]
            if rule == "forca":
                found = ST.find_opponents(me["index"], cands[:i] + cands[i + 1:], rng)["opponents"]
                j = None if not found else rng.choice(found) if pick == "sorteio" else min(found, key=lambda k: players[k]["index"])
            else:
                j = ST.draw_opponent(me["index"], mmr[i], [(k, c, mmr[k]) for k, c in cands if k != i], rng, mmr_range)
            if j is None:
                bots += 1                       # sem pessoa do mesmo nível: bot, não conta
                continue
            won = play_match(cat, me["lineup"], players[j]["lineup"], seed=rng.randrange(1 << 31)).winner == "A"
            mmr[i] = ST.mmr_update(mmr[i], mmr[j], won, calibrating=played[i] < E.MMR_CALIBRATION)
            played[i] += 1
            wins[i] += won
        if rnd in (100, ROUNDS):
            snap[rnd] = list(mmr)
    ability = [p["ability"] for p in players]
    order = sorted(range(n), key=ability.__getitem__)
    fifth = max(1, n // 5)
    mid = order[int(n * 0.3):max(int(n * 0.3) + 1, int(n * 0.7))]
    m100 = snap[100]
    rates = [wins[i] / played[i] for i in range(n) if played[i] >= 20]
    deciles = statistics.quantiles(rates, n=10) if len(rates) > 1 else [0.0]
    return {
        "S1": spearman(ability, m100),
        "S2": statistics.median(m100[i] for i in order[-fifth:]) - statistics.median(m100[i] for i in order[:fifth]),
        "S3": statistics.mean(m100) - E.MMR_START,
        "S4": statistics.median(snap[ROUNDS][i] for i in mid) - statistics.median(m100[i] for i in mid),
        "sem_humano": bots / (n * ROUNDS),
        "vitoria_p10": deciles[0],
        "vitoria_p90": deciles[-1],
        "mmr_min": min(m100),
        "mmr_mediana": statistics.median(m100),
        "mmr_max": max(m100),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--rev", type=int, default=0)
    ap.add_argument("--rule", choices=("mmr", "forca"), default="mmr", help="como a lista de oponentes é montada")
    ap.add_argument("--range", type=int, help="diferença máxima de MMR (padrão: economy.MMR_MATCH_RANGE)")
    a = ap.parse_args()
    cat, rng = load_catalog(), random.Random(a.seed)
    pool = build_pool(cat, rng)
    corr = spearman([d["ability"] for d in pool], [d["index"] for d in pool])
    print("correlação índice x habilidade:", round(corr, 3), flush=True)
    results = []
    for size, reps in SIZES:
        for pick in (("sorteio",) if a.rule == "mmr" else ("sorteio", "mais_fraco")):
            rs = [run(cat, rng.sample(pool, size), rng, pick, a.rule, a.range) for _ in range(reps)]
            row = {k: round(statistics.mean(r[k] for r in rs), 3) for k in rs[0]}
            row.update(jogadores=size, escolha=pick)
            row["passa"] = {"S1": row["S1"] >= 0.6, "S2": row["S2"] >= 400, "S3": row["S3"] <= 150, "S4": row["S4"] <= 200}
            results.append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
    if a.rev:
        out = ROOT / ".atena" / "evidence" / f"MMR-r{a.rev}.json"
        out.write_text(json.dumps({"date": date.today().isoformat(), "rule": a.rule, "seed": a.seed, "pool": POOL, "rounds": ROUNDS,
                                   "indice_x_habilidade": corr, "results": results}, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")


if __name__ == "__main__":
    main()
