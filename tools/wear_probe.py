"""Sonda de desgaste (PLAN-DOTA86-022 E0): quanta durabilidade uma partida REAL gasta, contra o que o simulador de economia supõe.

O `tools/economy_sim.py` não joga partidas: cada item do deck-alvo perde 1 ponto por partida com chance fixa (`USE_P`:
0,75 para inicial e 0,34 para completo; "F1"). O motor decide a compra de verdade (ouro, ordem de build, fases). Esta sonda
joga partidas do motor entre line-ups completas (`smart_lineup`, os mesmos decks-alvo do simulador) e conta os itens
comprados por lado: cada um perde `DURABILITY_PER_MATCH`. Compara com o desgaste que o simulador espera do MESMO deck.

    python -B tools/wear_probe.py                       # imprime
    python -B tools/wear_probe.py --matches 400 --json caminho.json
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402

USE_P = {"initial": 0.75, "complete": 0.34}      # iguais aos de tools/economy_sim.py


def sim_expected(lineup) -> float:
    """Pontos de desgaste por partida que o simulador espera deste deck."""
    return sum(USE_P["initial"] * len(s.starting) + USE_P["complete"] * len(s.items) for s in lineup.slots)


def probe(matches: int, seed: int, rarity: str | None) -> dict:
    cat = load_catalog()
    rng = random.Random(seed)
    teams = sorted(cat.bot_teams())
    real, sim, ini, comp, owned, wins = [], [], [], [], [], 0
    for i in range(matches):
        a = smart_lineup(cat, rng.choice(teams), rng, rarity=rarity)
        b = smart_lineup(cat, rng.choice(teams), rng, rarity=rarity)
        res = play_match(cat, a, b, seed=seed * 1000 + i)
        got = res.bought["A"]
        n_ini = sum(len(v.get("starting", [])) for v in got.values())
        n_comp = sum(len(v.get("items", [])) for v in got.values())
        real.append((n_ini + n_comp) * R.DURABILITY_PER_MATCH)
        ini.append(n_ini)
        comp.append(n_comp)
        sim.append(sim_expected(a))
        owned.append(sum(len(s.starting) + len(s.items) for s in a.slots))
        wins += res.winner == "A"
    m = statistics.mean
    return {"rarity": rarity or "requisito", "matches": matches, "wins": round(wins / matches, 3),
            "items_in_deck": round(m(owned), 1), "bought_initial": round(m(ini), 2), "bought_complete": round(m(comp), 2),
            "wear_real": round(m(real), 2), "wear_sim": round(m(sim), 2),
            "ratio_sim_over_real": round(m(sim) / m(real), 2) if m(real) else None}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--matches", type=int, default=300)
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--json")
    a = ap.parse_args()
    rows = [probe(a.matches, a.seed, r) for r in (None, "common", "rare", "epic")]
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(f"{'carta':>10} {'itens':>6} {'ini':>6} {'comp':>6} {'real':>6} {'sim':>6} {'sim/real':>9}")
    for r in rows:
        print(f"{r['rarity']:>10} {r['items_in_deck']:>6} {r['bought_initial']:>6} {r['bought_complete']:>6} "
              f"{r['wear_real']:>6} {r['wear_sim']:>6} {r['ratio_sim_over_real']:>9}")
    if a.json:
        Path(a.json).write_text(json.dumps({"seed": a.seed, "rows": rows}, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
