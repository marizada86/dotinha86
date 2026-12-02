"""Escolhe uma partida real para ilustrar a variante H3 e imprime os quadros do minimapa em JSON."""
import json
import random
from pathlib import Path

src = Path(__file__).with_name("lanes.py").read_text(encoding="utf-8")
g = {}
exec(src[:src.index("for sname, data in sets.items():")], g)
LANES, params, push_lane, pick_lane, pool, resolve = (g[k] for k in ("LANES", "params", "push_lane", "pick_lane", "pool", "resolve"))
P = params("soma", "adiantada", "adiantada")
P["scale"].update(fight3=1.2, fight5=1.6)


def frames(duels):
    front = {l: 0.0 for l in LANES}
    down = {"A": set(), "B": set()}
    out = []
    for phase, did, winner, raw in duels:
        lane, new, won = (did if did in LANES else None), [], False
        if winner:
            if lane is None:
                lane = pick_lane(front, winner, "adiantada", None)
            before = set(down[winner])
            won = push_lane(front, down, lane, winner, raw * P["scale"][did], P)
            new = [[l, i] for l, i in down[winner] - before]
        out.append({"phase": phase, "duel": did, "w": winner, "lane": lane, "front": {l: round(v) for l, v in front.items()},
                    "towers": [[s, l, i] for s in down for l, i in sorted(down[s])], "new": new, "end": bool(won)})
        if won:
            break
    return out


rng = random.Random(7)
for _ in range(4000):
    a, b = rng.sample(pool, 2)
    seed = rng.randrange(1 << 30)
    real, duels, pw = resolve(a, b, seed)
    fr = frames(duels)
    last = fr[-1]
    mids = [sum(f["front"].values()) for f in fr if f["phase"] == "mid"]
    if (len(fr) == 8 and last["end"] and last["w"] == "A" and mids[-1] < -15 and len(last["towers"]) >= 4
            and len({t[0] for t in last["towers"]}) == 2):
        print(json.dumps(fr, separators=(",", ":")))
        break
