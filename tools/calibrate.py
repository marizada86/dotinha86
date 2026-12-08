"""Calibração das curvas de herói por simulação.

Mede a taxa de vitória de cada herói em metade das partidas com build otimizada (pro aleatório da
posição jogando um herói do próprio pool assinatura, melhores itens, tática e time aleatórios)
e metade com times aleatórios (como no critério A2), e
escala early/mid/late do herói para aproximá-lo de 50%. O perfil (forma da curva) é
mantido; só a altura muda.

    python -B tools/calibrate.py                  # só mostra as sugestões
    python -B tools/calibrate.py --apply --iterations 4

`--apply` reescreve data/seed/heroes.json. Revise o diff antes de aceitar.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import Lineup, Slot, load_catalog, play_match  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import random_lineup, smart_slot_items  # noqa: E402

HEROES_JSON = ROOT / "data" / "seed" / "heroes.json"


def built_lineup(cat, rng) -> Lineup:
    """Pro aleatório da posição jogando um herói do próprio pool assinatura (apto), melhores itens."""
    slots = []
    taken = set()                       # um herói por time
    for pos in R.POSITIONS:
        pro = cat.pros[rng.choice(sorted(p.id for p in cat.pros.values() if p.position == pos))]
        pool = sorted(h for h in pro.signature_pool if pos in cat.heroes[h].positions and h not in taken)
        hero = rng.choice(pool or sorted(h.id for h in cat.heroes.values() if pos in h.positions and h.id not in taken))
        taken.add(hero)
        items, starting = smart_slot_items(cat, hero, position=pos)
        slots.append(Slot(pos, pro.id, hero, items, 10, starting))
    return Lineup(slots, rng.choice(sorted(cat.bot_teams())), rng.choice(sorted(R.TACTICS)), "build otimizada")


def hero_win_rates(cat, matches: int, seed: int) -> dict:
    rng = random.Random(seed)
    w = defaultdict(lambda: [0, 0])
    for i in range(matches):
        # metade com build otimizada no contexto assinatura, metade com times aleatórios
        make = built_lineup if i % 2 == 0 else random_lineup
        a, b = make(cat, rng), make(cat, rng)
        res = play_match(cat, a, b, seed=rng.randrange(1 << 30))
        ha = {s.hero_id for s in a.slots}
        hb = {s.hero_id for s in b.slots}
        for h in ha ^ hb:
            s = "A" if h in ha else "B"
            w[h][1] += 1
            w[h][0] += res.winner == s
    return {h: v[0] / v[1] for h, v in w.items()}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--matches", type=int, default=8000)
    ap.add_argument("--iterations", type=int, default=1)
    ap.add_argument("--gain", type=float, default=0.5, help="fator = 1 + gain × (0.5 − win rate)")
    ap.add_argument("--max-step", type=float, default=0.04, help="limite de mudança por iteração")
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()

    cat = load_catalog()
    total = {h: 1.0 for h in cat.heroes}
    for it in range(args.iterations):
        wr = hero_win_rates(cat, args.matches, args.seed + it)
        spread = (min(wr.values()), max(wr.values()))
        print(f"iteração {it + 1}: win rate de {spread[0]:.3f} a {spread[1]:.3f}")
        for hid, h in cat.heroes.items():
            k = 1 + args.gain * (0.5 - wr[hid])
            k = max(1 - args.max_step, min(1 + args.max_step, k))
            total[hid] *= k
            cat.heroes[hid] = dataclasses.replace(h, base={p: v * k for p, v in h.base.items()})
    wr = hero_win_rates(cat, args.matches, args.seed + 999)
    print(f"final: win rate de {min(wr.values()):.3f} a {max(wr.values()):.3f}")
    for hid in sorted(total, key=lambda x: total[x]):
        if abs(total[hid] - 1) >= 0.01:
            print(f"  {hid:20} ×{total[hid]:.3f}  (win rate final {wr[hid]:.3f})")

    if args.apply:
        rows = json.loads(HEROES_JSON.read_text(encoding="utf-8"))
        for r in rows:
            r["base"] = {p: round(v, 1) for p, v in cat.heroes[r["id"]].base.items()}
        HEROES_JSON.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
        print("heroes.json atualizado")


if __name__ == "__main__":
    main()
