"""Calibra a chance estimada de vitória (PLAN-DOTA86-060 B-017) com partidas simuladas pelo motor por lutas.

Treina numa faixa de seeds e mede numa faixa separada, que o ajuste nunca vê. Por instante da partida (cada loja e
cada confronto) a variável é só o que já aconteceu (engine/dota86/winchance.py); o rótulo é quem venceu no fim.

Uso: python -B tools/win_chance_fit.py [--train N] [--valid N] [--write]
  --write  grava os coeficientes em engine/dota86/winchance_data.py (sem ele, só mostra o relatório)
  --v2     calibra com o combate novo ligado (R.COMBAT_V2) e grava MODEL_V2, mantendo o MODEL como está
"""
from __future__ import annotations

import argparse
import math
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

import random  # noqa: E402

from dota86 import load_catalog, pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86 import winchance as W  # noqa: E402
from dota86.builders import random_lineup  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402
from fight_match import sample  # noqa: E402

TRAIN_FIRST, VALID_FIRST = 1, 1_000_001          # faixas de seed que nunca se cruzam
RIDGE = 1e-3


def mixed(cat, seed: int):
    """Segunda população: decks aleatórios, com um terço dos adversários sendo bots da Carreira (como nos testes)."""
    rng = random.Random(seed)
    a = random_lineup(cat, rng)
    b = pve.stage_bot(cat, 1 + seed % pve.STAGE_COUNT) if seed % 3 == 0 else random_lineup(cat, rng)
    return a, b


def simulate(cat, first: int, count: int, population: str = "times"):
    """Partidas jogadas pela seed: uma lista de (instantes, A venceu), onde cada instante é (fase, variáveis, é o último).
    `population`: "times" (times de bot montados por smart_lineup) ou "mistos" (decks aleatórios e bots da Carreira)."""
    out, seed = [], first
    while len(out) < count:
        seed += 1
        if population == "mistos":
            a, b = mixed(cat, seed - 1)
        else:
            decks = sample(cat, seed - 1)
            if len(decks) < 2:
                continue
            (_, a), (_, b) = decks
        replay = play_fight_match(cat, a, b, seed=seed - 1).replay()
        f = W.replay_features(replay)
        points = [(p, x, False) for p, x in f["events"]]
        points[-1] = (*points[-1][:2], True)
        points += [(p, x, False) for p, x in f["shops"].values()]
        out.append((points, replay["winner"] == "A"))
    return out


def solve(m, v):
    n = len(v)
    a = [row[:] + [v[i]] for i, row in enumerate(m)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(a[r][c]))
        a[c], a[p] = a[p], a[c]
        for r in range(n):
            if r != c:
                f = a[r][c] / a[c][c]
                for k in range(c, n + 1):
                    a[r][k] -= f * a[c][k]
    return [a[i][n] / a[i][i] for i in range(n)]


def newton(data, use):
    """Regressão logística sem termo fixo, por Newton, só com as variáveis de `use` (as demais ficam em zero)."""
    n = len(W.NAMES)
    w = [0.0] * n
    for _ in range(25):
        g, h = [-RIDGE * v for v in w], [[RIDGE if i == j else 0.0 for j in range(n)] for i in range(n)]
        for x, y in data:
            z = max(-30.0, min(30.0, sum(w[i] * x[i] for i in use)))
            p = 1 / (1 + math.exp(-z))
            for i in use:
                g[i] += (y - p) * x[i]
                for j in use:
                    h[i][j] += p * (1 - p) * x[i] * x[j]
        sub = solve([[h[i][j] for j in use] for i in use], [g[i] for i in use])
        for k, i in enumerate(use):
            w[i] += sub[k]
        if max(abs(s) for s in sub) < 1e-8:
            break
    return w


def fit(rows):
    """Cada linha entra também espelhada (lados trocados). Vantagem nunca reduz a chance: pesos negativos saem do
    modelo e o resto é ajustado de novo, até todos serem zero ou mais."""
    data = [(x, 1.0 if y else 0.0) for x, y in rows] + [(tuple(-v for v in x), 0.0 if y else 1.0) for x, y in rows]
    use = list(range(len(W.NAMES)))
    while True:
        w = newton(data, use)
        bad = [i for i in use if w[i] < 0]
        if not bad:
            return tuple(round(v, 4) for v in w)
        use = [i for i in use if i != min(bad, key=lambda i: w[i])]


def predict(coef, phase, x):
    z = sum(a * b for a, b in zip(coef[phase], x))
    return min(W.MAX_PCT, max(W.MIN_PCT, 100 / (1 + math.exp(-max(-30.0, min(30.0, z)))))) / 100


def report(title, rows):
    """rows: (p, y). Brier, log-loss e calibração por faixa de 10 pontos."""
    n = len(rows)
    brier = sum((p - y) ** 2 for p, y in rows) / n
    loss = -sum(math.log(p if y else 1 - p) for p, y in rows) / n
    hit = sum((p >= 0.5) == bool(y) for p, y in rows) / n
    print(f"  {title}: {n} instantes · Brier {brier:.4f} · log-loss {loss:.4f} · acerto do favorito {hit:.1%}")
    return brier


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--train", type=int, default=4000)
    ap.add_argument("--valid", type=int, default=2000)
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--v2", action="store_true")
    args = ap.parse_args()
    if args.v2:
        R.COMBAT_V2 = True
    cat = load_catalog()
    pops = ("times", "mistos")
    train = [m for pop in pops for m in simulate(cat, TRAIN_FIRST, args.train // 2, pop)]
    valid_by = {pop: simulate(cat, VALID_FIRST, args.valid // 2, pop) for pop in pops}
    valid = [m for pop in pops for m in valid_by[pop]]
    print(f"treino: {len(train)} partidas (seeds a partir de {TRAIN_FIRST}, metade de cada população) · validação: "
          f"{len(valid)} (a partir de {VALID_FIRST})")
    coef = {}
    for phase in W.PHASES:
        coef[phase] = fit([(x, y) for pts, y in train for p, x, _ in pts if R.power_phase(p) == phase])
        print(f"  {phase}: " + ", ".join(f"{n} {v:+.3f}" for n, v in zip(W.NAMES, coef[phase])))

    flat = [(predict(coef, R.power_phase(p), x), y, last, p) for pts, y in valid for p, x, last in pts]
    print("\nvalidação (partidas que o ajuste não viu)")
    base = report("sem modelo (50%)", [(0.5, y) for _, y, _, _ in flat])
    full = report("todos os instantes", [(p, y) for p, y, _, _ in flat])
    report("sem o último confronto", [(p, y) for p, y, last, _ in flat if not last])
    for phase in W.PHASES:
        report(f"fase {phase}", [(p, y) for p, y, _, ph in flat if R.power_phase(ph) == phase])
    print(f"  ganho de Brier sobre 50%: {base - full:.4f}")
    for pop in pops:
        sub = [(predict(coef, R.power_phase(p), x), y) for pts, y in valid_by[pop] for p, x, last in pts if not last]
        report(f"população {pop} (sem o último)", sub)

    print("\ncalibração (sem o último confronto): previsto × realizado por faixa")
    bins = [[0, 0.0, 0] for _ in range(10)]
    for p, y, last, _ in flat:
        if last:
            continue
        k = min(9, int(p * 10))
        bins[k][0] += 1
        bins[k][1] += p
        bins[k][2] += 1 if y else 0
    worst = 0.0
    for k, (n, sp, wins) in enumerate(bins):
        if n:
            gap = abs(sp / n - wins / n)
            worst = max(worst, gap) if n >= 200 else worst
            print(f"  {k * 10:>3}–{k * 10 + 10:<3}%: {n:>6} instantes · previsto {sp / n:6.1%} · realizado {wins / n:6.1%}")
    print(f"  maior diferença em faixa com 200 instantes ou mais: {worst:.1%}")

    if args.write:
        path = ROOT / "engine" / "dota86" / "winchance_data.py"
        from dota86 import winchance_data as D
        models = {"MODEL": D.MODEL, "MODEL_V2": getattr(D, "MODEL_V2", D.MODEL)}
        models["MODEL_V2" if args.v2 else "MODEL"] = {"coef": coef}
        notes = [l for l in path.read_text(encoding="utf-8").splitlines() if l.startswith("# calibrado")]
        note = (f"# calibrado em {date.today().isoformat()} ({'MODEL_V2, combate novo' if args.v2 else 'MODEL'}): {len(train)} partidas "
                f"de treino (seeds a partir de {TRAIN_FIRST}, times de bot e decks mistos), validadas em {len(valid)} (a partir de {VALID_FIRST})")
        keep = [l for l in notes if ("MODEL_V2" in l) != args.v2]
        path.write_text(
            '"""Coeficientes da chance de vitória. Reescrito por `python -B tools/win_chance_fit.py [--v2] --write`; '
            'não editar à mão."""\n'
            + "\n".join(keep + [note]) + "\n"
            f"# variáveis: {', '.join(W.NAMES)}\n"
            f"MODEL = {{\"coef\": {models['MODEL']['coef']!r}}}\n"
            f"MODEL_V2 = {{\"coef\": {models['MODEL_V2']['coef']!r}}}\n", encoding="utf-8", newline="\n")
        print(f"\ngravado: {path}")


if __name__ == "__main__":
    main()
