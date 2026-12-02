"""Segunda rodada: por que "torres" desequilibra as táticas, e variantes que corrigem."""
from collections import defaultdict
from pathlib import Path

src = Path(__file__).with_name("lanes.py").read_text(encoding="utf-8")
g = {}
exec(src[:src.index("for sname, data in sets.items():")], g)
sets, params, lanes_match, run = g["sets"], g["params"], g["lanes_match"], g["run"]


def scaled(score, mode3, mode5, **sc):
    P = params(score, mode3, mode5)
    P["scale"].update(sc)
    return P


V = {
    "H1 soma, 5v5 adiantada": scaled("soma", "meio", "adiantada"),
    "H2 soma, trilhas 1.2, 5v5 1.3": scaled("soma", "adiantada", "adiantada", safe=1.2, mid=1.2, off=1.2, fight5=1.3),
    "H3 soma, 3v3 1.2, 5v5 1.6": scaled("soma", "adiantada", "adiantada", fight3=1.2, fight5=1.6),
    "H4 soma, trilhas .9, 5v5 2.0": scaled("soma", "adiantada", "adiantada", safe=.9, mid=.9, off=.9, fight3=1.2, fight5=2.0),
}


def tactic(data, fn):
    t = defaultdict(lambda: [0, 0])
    for real, duels, pw, tac in data:
        if tac["A"] == tac["B"]:
            continue
        w = fn(real, duels, pw)
        for s in "AB":
            t[tac[s]][0] += w == s
            t[tac[s]][1] += 1
    return " ".join(f"{k}={100 * v[0] / v[1]:.0f}" for k, v in sorted(t.items()))


for sname, data in sets.items():
    print(f"\n===== {sname}")
    if sname != "bot n-1 x n":
        print("  táticas hoje:", tactic(data, lambda r, d, p: r.winner))
    for name, P in V.items():
        run(name, data, P)
        if sname != "bot n-1 x n":
            print("     táticas:", tactic(data, lambda r, d, p: lanes_match(d, p, P)["w"]))
