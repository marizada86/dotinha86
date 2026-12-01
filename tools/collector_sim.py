"""Dia 1 do caminho do colecionador (PLAN-DOTA86-013, critério E7′).

Jogador novo: abre os 5 baús iniciais aleatórios e o baú grátis do dia, depois segue as dicas do guia
(`collector.tips`) com o kit inicial: Forja, Baú de Posição e carta avulsa, até o deck ficar completo
ou as ferramentas do dia acabarem. Sem PvE (o Capítulo 1 fecha antes da Missão 1).

    python -B tools/collector_sim.py                       # com as constantes de economy.py
    python -B tools/collector_sim.py --grid                # piso × kit (calibração)
    python -B tools/collector_sim.py --rev 6               # grava .atena/evidence/ECON-r6-collector.{md,json}
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import collector  # noqa: E402
from dota86 import economy as E  # noqa: E402
from dota86.catalog import load_catalog  # noqa: E402

SEEDS = 1000


def day_one(cat, seed: int, floor: dict, kit_points: int, kit_frags: int) -> dict:
    _, info = collector.new_player_day_one(cat, random.Random(seed), floor, kit_points, kit_frags)
    tools = {k: v for k, v in info.items() if k not in ("points_left", "gaps_after_pack", "complete")}
    return {"gaps_after_pack": info["gaps_after_pack"], "complete": info["complete"],
            "points_left": info["points_left"], "tools": tools}


def run(cat, floor, kit_points, kit_frags, seeds=SEEDS) -> dict:
    rows = [day_one(cat, s, floor, kit_points, kit_frags) for s in range(seeds)]
    tools = Counter()
    for r in rows:
        tools.update(r["tools"])
    gaps = [r["gaps_after_pack"] for r in rows]
    return {
        "floor": floor, "kit_points": kit_points, "kit_fragments": kit_frags, "seeds": seeds,
        "complete_rate": sum(r["complete"] for r in rows) / seeds,
        "gaps_after_pack": {"median": statistics.median(gaps), "p90": sorted(gaps)[int(0.9 * seeds)],
                            "max": max(gaps), "zero": sum(g == 0 for g in gaps) / seeds},
        "tools_per_player": {k: round(v / seeds, 2) for k, v in sorted(tools.items())},
        "points_left_median": statistics.median(r["points_left"] for r in rows),
    }


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", action="store_true")
    ap.add_argument("--seeds", type=int, default=SEEDS)
    ap.add_argument("--rev", type=int)
    a = ap.parse_args()
    cat = load_catalog()
    if a.grid:
        for fl in (0, 2, 3, 4, 5):
            for kit in (80, 120, 160, 200, 240):
                r = run(cat, {"pro": fl, "hero": fl}, kit, E.STARTER_KIT_FRAGMENTS, a.seeds)
                print(f"piso {fl}  kit {kit:3d}  completo {r['complete_rate']:.1%}  "
                      f"buracos após o pacote med {r['gaps_after_pack']['median']} p90 {r['gaps_after_pack']['p90']} "
                      f"max {r['gaps_after_pack']['max']}  sobra {r['points_left_median']}")
        return
    r = run(cat, E.STARTER_FLOOR, E.STARTER_KIT_POINTS, E.STARTER_KIT_FRAGMENTS, a.seeds)
    print(json.dumps(r, ensure_ascii=False, indent=2))
    if a.rev:
        out = ROOT / ".atena" / "evidence" / f"ECON-r{a.rev}-collector.json"
        out.write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"gravado {out}")


if __name__ == "__main__":
    main()
