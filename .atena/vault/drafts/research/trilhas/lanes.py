"""Protótipo de 3 trilhas por cima dos duelos do motor atual (só leitura; nada no repositório muda).

Cada partida é resolvida duas vezes com a mesma seed: a regra de hoje (referência) e com o limite da barra
desligado, para obter os 8 duelos; os empurrões brutos (antes do high ground) alimentam as variantes.
"""
import random
import sys
from collections import Counter, defaultdict

sys.path.insert(0, r"D:\dev\marizverso\games\dota86\engine")
from dota86 import load_catalog, play_match, pve, rules as R  # noqa: E402
from dota86.builders import random_lineup, smart_lineup  # noqa: E402

cat = load_catalog()
LANES = ("safe", "mid", "off")          # do ponto de vista de A: safe = baixo, off = topo
SGN = {"A": 1, "B": -1}


def resolve(a, b, seed):
    real = play_match(cat, a, b, seed=seed)
    keep = R.PUSH_LIMIT
    R.PUSH_LIMIT = 1e9
    try:
        full = play_match(cat, a, b, seed=seed, trace=True)
    finally:
        R.PUSH_LIMIT = keep
    duels = [(e["phase"], e["detail"]["duel"], e["detail"]["winner"], e["detail"]["push_before_high_ground"])
             for e in full.trace if e["type"] == "duelo"]
    pw = full.pw_total
    return real, duels, pw


def push_lane(front, down, lane, side, amount, P):
    """Anda a frente da trilha; além da T3 (high ground) rende menos; torres derrubadas ficam derrubadas."""
    s = SGN[side]
    pos = front[lane] * s
    hg = P["towers"][2]
    if pos >= hg:
        amount *= P["hg_mult"]
    elif pos + amount > hg:
        amount = (hg - pos) + (pos + amount - hg) * P["hg_mult"]
    front[lane] = max(-100.0, min(100.0, front[lane] + s * amount))
    for i, t in enumerate(P["towers"]):
        if front[lane] * s >= t:
            down[side].add((lane, i))
    return front[lane] * s >= 100.0


def pick_lane(front, side, mode, rng):
    s = SGN[side]
    if mode == "adiantada":              # onde o vencedor está mais perto do Ancião inimigo
        return max(LANES, key=lambda l: (front[l] * s, l == "mid"))
    if mode == "meio":
        return "mid"
    return max(LANES, key=lambda l: (-front[l] * s, l == "mid"))    # "defesa": a trilha mais ameaçada


def lanes_match(duels, pw, P):
    front = {l: 0.0 for l in LANES}
    down = {"A": set(), "B": set()}
    history = []                           # quem está na frente depois de cada duelo (pelo placar da variante)
    ended = None
    lead_mid = 0

    def score():
        t = len(down["A"]) - len(down["B"])
        f = sum(front.values())
        if P["score"] == "torres":
            return t * 1000 + f
        return f

    for phase, did, winner, raw in duels:
        if winner:
            amt = raw * P["scale"][did]
            if did in LANES:
                won = push_lane(front, down, did, winner, amt, P)
            elif P[did] == "todas":
                won = any([push_lane(front, down, l, winner, amt / 3, P) for l in LANES])
            else:
                won = push_lane(front, down, pick_lane(front, winner, P[did], None), winner, amt, P)
        else:
            won = False
        sc = score()
        history.append(1 if sc > 0 else -1 if sc < 0 else 0)
        if phase == "mid":
            lead_mid = history[-1]
        if won:
            ended = (winner, phase)
            break
    if ended:
        w, reason, phase = ended[0], "anciao", ended[1]
    else:
        phase = "late"
        t = len(down["A"]) - len(down["B"])
        f = sum(front.values())
        if P["score"] == "torres" and t:
            w, reason = ("A" if t > 0 else "B"), "torres"
        elif abs(f) > 1e-9:
            w, reason = ("A" if f > 0 else "B"), "avanco"
        else:
            w, reason = ("A" if pw["A"] >= pw["B"] else "B"), "poder"
    lanes_won = sum(1 for l in LANES if front[l] * SGN[w] > 0)
    return {"w": w, "reason": reason, "phase": phase, "history": history, "lanes_won": lanes_won,
            "towers": len(down["A"]) + len(down["B"]), "lead_mid": lead_mid}


def run(name, data, P):
    c = Counter()
    n = len(data)
    towers = 0
    for real, duels, pw, tac in data:
        r = lanes_match(duels, pw, P)
        sign = 1 if r["w"] == "A" else -1
        c["igual"] += r["w"] == real.winner
        c["anciao"] += r["reason"] == "anciao"
        c["cedo"] += r["phase"] != "late"
        c["atras"] += -sign in r["history"]
        c["lanes1"] += r["lanes_won"] <= 1
        c["lanes3"] += r["lanes_won"] == 3
        c["por_" + r["reason"]] += 1
        if r["phase"] == "late" and r["lead_mid"]:
            c["mid_n"] += 1
            c["vira"] += r["lead_mid"] != sign
        towers += r["towers"]
    p = lambda k, d=n: 100 * c[k] / max(1, d)
    print(f"{name:34s} igual {p('igual'):4.0f}% | Ancião {p('anciao'):4.0f}% (antes do late {p('cedo'):4.0f}%) | "
          f"por torres {p('por_torres'):3.0f}% | atrás {p('atras'):3.0f}% | late vira {p('vira', c['mid_n']):3.0f}% | "
          f"vence com ≤1 trilha {p('lanes1'):3.0f}% / com 3 {p('lanes3'):3.0f}% | torres/partida {towers / n:.1f}")


def tactics_table(data, P):
    for label, fn in (("hoje", lambda real, d, pw: real.winner), ("3 trilhas", lambda real, d, pw: lanes_match(d, pw, P)["w"])):
        t = defaultdict(lambda: [0, 0])
        for real, duels, pw, tac in data:
            if tac["A"] == tac["B"]:
                continue
            w = fn(real, duels, pw)
            for s in "AB":
                t[tac[s]][0] += w == s
                t[tac[s]][1] += 1
        print(f"  táticas ({label}):", {k: f"{100 * v[0] / v[1]:.1f}%" for k, v in sorted(t.items())})


def collect(pairs):
    out = []
    for a, b, seed in pairs:
        real, duels, pw = resolve(a, b, seed)
        out.append((real, duels, pw, {"A": a.tactic, "B": b.tactic}))
    return out


rng = random.Random(86)
N = 3000
teams = sorted(t for t in cat.teams if sum(1 for p in cat.pros.values() if p.team == t) >= 5)
pool = []
for _ in range(60):
    try:
        pool.append(smart_lineup(cat, rng.choice(teams), rng))
    except StopIteration:
        pass
sets = {
    "aleatórios": collect([(random_lineup(cat, rng), random_lineup(cat, rng), rng.randrange(1 << 30)) for _ in range(N)]),
    "parelhos": collect([(*rng.sample(pool, 2), rng.randrange(1 << 30)) for _ in range(N)]),
    "bot n-1 x n": collect([(pve.stage_bot(cat, s - 1), pve.stage_bot(cat, s), rng.randrange(1 << 30))
                            for s in range(2, pve.STAGE_COUNT + 1) for _ in range(150)]),
}

ONE = {k: 1.0 for k in ("safe", "mid", "off", "fight3", "fight5")}


def params(score="torres", fight3="meio", fight5="adiantada", towers=(20, 45, 70), hg=0.6, **scale):
    return {"score": score, "fight3": fight3, "fight5": fight5, "towers": towers, "hg_mult": hg, "scale": {**ONE, **scale}}


VARIANTS = {
    "V1 soma das frentes": params("soma", "todas", "todas"),
    "V2 torres, lutas no meio": params(fight5="meio"),
    "V3 torres, 5v5 na adiantada": params(),
    "V3b + 3v3 na adiantada": params(fight3="adiantada"),
    "V3c 5v5 defende a ameaçada": params(fight5="defesa"),
    "V4 V3 com trilhas x1,2": params(safe=1.2, mid=1.2, off=1.2),
    "V4b V3 com 5v5 x1,25": params(fight5_=None) if False else params(fight5="adiantada", **{"fight5": 1.25}) if False else None,
}
VARIANTS.pop("V4b V3 com 5v5 x1,25")
big = params()
big["scale"]["fight5"] = 1.3
VARIANTS["V4b V3 com 5v5 x1,3"] = big

for sname, data in sets.items():
    n = len(data)
    base_throne = sum(r.reason == "throne" for r, *_ in data) / n
    base_early = sum(r.ended_phase != "late" for r, *_ in data) / n
    print(f"\n===== {sname} (n={n}) | hoje: trono {100 * base_throne:.0f}%, antes do late {100 * base_early:.0f}%")
    for name, P in VARIANTS.items():
        run(name, data, P)

print("\n===== equilíbrio das táticas (aleatórios)")
tactics_table(sets["aleatórios"], VARIANTS["V3 torres, 5v5 na adiantada"])
print("===== equilíbrio das táticas (parelhos)")
tactics_table(sets["parelhos"], VARIANTS["V3 torres, 5v5 na adiantada"])
