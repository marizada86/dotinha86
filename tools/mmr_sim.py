"""M5.1: o MMR separa os jogadores? (SPEC-DOTA86-019 §5).

Cada jogador tem um deck fixo (população de `pvp_sim.make_deck`). A "habilidade real" é a taxa de vitória do deck contra
decks sorteados da população, jogada no motor. Em cada rodada todo jogador desafia um oponente da lista que a regra real
daria (`--rule mmr`: `draw_opponent`, sorteado e sem escolha); a partida é jogada no motor; só o desafiante muda de MMR. Sem oponente
humano na faixa, joga o bot do circuito de índice mais próximo (±10 de MMR). Não simula o limite de 3 por defensor por dia nem o deck evoluindo.

    python -B tools/mmr_sim.py [--index-bands 2,3,4,8] [--jobs 6] [--rev N]
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog, play_match, pve  # noqa: E402
from dota86 import strength as ST  # noqa: E402
from pvp_sim import make_deck  # noqa: E402

POOL = 500
ABILITY_MATCHES = 200
ROUNDS = 300
SIZES = ((5, 20), (10, 10), (50, 6), (500, 1))      # (jogadores, repetições para tirar o ruído)
EARLY = 30                                  # buscas olhadas para ver quem termina a calibração


_W: dict = {}                # estado de cada processo: catálogo, decks e bots


def _cat():
    if "cat" not in _W:
        _W["cat"] = load_catalog()
    return _W["cat"]


def _index(lineup) -> float:
    return ST.strength_index(_cat(), lineup)


def _init(pool, bots):
    _W.update(pool=pool, bots=bots)


def _ability(job) -> float:
    i, seed = job
    rng, pool, cat = random.Random(seed * 1000 + i), _W["pool"], _cat()
    wins = 0
    for _ in range(ABILITY_MATCHES):
        j = rng.randrange(POOL - 1)
        o = pool[j + (j >= i)]
        wins += play_match(cat, pool[i]["lineup"], o["lineup"], seed=rng.randrange(1 << 31)).winner == "A"
    return wins / ABILITY_MATCHES


def build_pool(cat, rng, seed: int, jobs: int):
    decks = []
    while len(decks) < POOL:
        try:
            decks.append(make_deck(cat, rng))
        except ValueError:                  # coleção nova sem as 5 posições (~1%, ECON-r16): sorteia outra
            continue
    lineups = [d["lineup"] for d in decks] + [pve.stage_bot(cat, n) for n in range(1, pve.STAGE_COUNT + 1)]
    with ProcessPoolExecutor(jobs) as ex:
        indexes = list(ex.map(_index, lineups, chunksize=4))
    for d, ix in zip(decks, indexes):
        d["index"] = ix
    bots = [(ix, lu) for ix, lu in zip(indexes[POOL:], lineups[POOL:])]
    with ProcessPoolExecutor(jobs, initializer=_init, initargs=(decks, bots)) as ex:
        for d, ab in zip(decks, ex.map(_ability, [(i, seed) for i in range(POOL)], chunksize=2)):
            d["ability"] = ab
    return decks, bots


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


def run(cat, players, rng, bot_pool, mmr_range=None):
    n = len(players)
    mmr, played, wins = [E.MMR_START] * n, [0] * n, [0] * n
    early_people, early_all = [0] * n, [0] * n
    cands = [(i, p["index"]) for i, p in enumerate(players)]
    snap, bots = {}, 0
    for rnd in range(1, ROUNDS + 1):
        for i in rng.sample(range(n), n):
            me = players[i]
            j = ST.draw_opponent(me["index"], mmr[i], [(k, c, mmr[k]) for k, c in cands if k != i], rng, mmr_range)
            if rnd <= EARLY:
                early_all[i] += 1
                early_people[i] += j is not None
            if j is None:                       # sem pessoa do mesmo nível: bot de índice mais próximo, ±10
                bots += 1
                bot = min(bot_pool, key=lambda x: abs(x[0] - me["index"]))[1]
                won = play_match(cat, me["lineup"], bot, seed=rng.randrange(1 << 31)).winner == "A"
                mmr[i] = ST.mmr_vs_bot(mmr[i], won)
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
        f"calibrou_{EARLY}_so_pessoas": sum(x >= E.MMR_CALIBRATION for x in early_people) / n,
        f"calibrou_{EARLY}_com_bot": sum(x >= E.MMR_CALIBRATION for x in early_all) / n,
        "vitoria_p10": deciles[0],
        "vitoria_p90": deciles[-1],
        "mmr_min": min(m100),
        "mmr_mediana": statistics.median(m100),
        "mmr_max": max(m100),
    }


def _scenario(job) -> tuple:
    band, size, rep, seed, mmr_range = job
    E.MMR_INDEX_BAND = band
    rng = random.Random(seed * 100_000 + size * 100 + rep)      # os mesmos jogadores em todas as faixas
    return band, size, run(_cat(), rng.sample(_W["pool"], size), rng, _W["bots"], mmr_range)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--rev", type=int, default=0)
    ap.add_argument("--index-bands", default=str(E.MMR_INDEX_BAND), help="faixas de força a comparar, ex.: 2,3,4,8")
    ap.add_argument("--range", type=int, help="diferença máxima de MMR (padrão: economy.MMR_MATCH_RANGE)")
    ap.add_argument("--jobs", type=int, default=1)
    a = ap.parse_args()
    cat, rng = load_catalog(), random.Random(a.seed)
    pool, bots = build_pool(cat, rng, a.seed, a.jobs)
    corr = spearman([d["ability"] for d in pool], [d["index"] for d in pool])
    print("correlação índice x habilidade:", round(corr, 3), flush=True)
    bands = [float(x) for x in a.index_bands.split(",")]
    todo = [(band, size, r, a.seed, a.range) for size, reps in sorted(SIZES, reverse=True) for band in bands for r in range(reps)]
    done: dict = {}
    with ProcessPoolExecutor(a.jobs, initializer=_init, initargs=(pool, bots)) as ex:
        for band, size, res in ex.map(_scenario, todo):
            done.setdefault((band, size), []).append(res)
    results = []
    for band in bands:
        for size, _ in SIZES:
            rs = done[(band, size)]
            row = {k: round(statistics.mean(r[k] for r in rs), 3) for k in rs[0]}
            row.update(faixa=band, jogadores=size)
            row["passa"] = {"S1": row["S1"] >= 0.6, "S2": row["S2"] >= 400, "S3": row["S3"] <= 150, "S4": row["S4"] <= 200}
            results.append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
    if a.rev:
        out = ROOT / ".atena" / "evidence" / f"MMR-r{a.rev}.json"
        out.write_text(json.dumps({"date": date.today().isoformat(), "seed": a.seed, "pool": POOL, "rounds": ROUNDS,
                                   "indice_x_habilidade": corr, "results": results}, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")


if __name__ == "__main__":
    main()
