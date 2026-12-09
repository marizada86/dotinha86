"""Replay visto do outro lado. O replay (versão 2) é escrito com A = "você" e B = "o adversário". No duelo entre dois
jogadores, quem foi convidado também precisa se ver como "você": `swap_sides` devolve o mesmo replay com os lados
trocados, sem rodar o motor de novo (o resultado não muda)."""
from __future__ import annotations

FLIP = {"A": "B", "B": "A"}


def _chance(value):
    return None if value is None else round(100.0 - float(value), 1)


def _swap_pair(d: dict) -> dict:
    return {"A": d.get("B"), "B": d.get("A"), **{k: v for k, v in d.items() if k not in ("A", "B")}}


def swap_event(e: dict) -> dict:
    out = dict(e)
    for a, b in (("a", "b"), ("pw_a", "pw_b")):
        if a in e or b in e:
            out[a], out[b] = e.get(b), e.get(a)
    if "kills" in e:
        out["kills"] = [{**k, "side": FLIP[k["side"]]} for k in e["kills"]]
    for key in ("alive", "dead", "hp", "levels"):
        if key in e:
            out[key] = _swap_pair(e[key])
    if e.get("push"):
        out["push"] = {**e["push"], "side": FLIP[e["push"]["side"]]}
    if "fell" in e:
        out["fell"] = [{**f, "side": FLIP[f["side"]]} for f in e["fell"]]
    if "waves" in e:
        out["waves"] = [{**w, "side": FLIP[w["side"]]} for w in e["waves"]]
    if "shots" in e:
        out["shots"] = [{**x, "side": FLIP[x["side"]]} for x in e["shots"]]
    if "counters" in e:
        out["counters"] = [{**x, "side": FLIP[x["side"]]} for x in e["counters"]]
    if "fx" in e:
        out["fx"] = [{**x, "side": FLIP[x["side"]]} for x in e["fx"]]
    if e.get("split"):
        out["split"] = {**e["split"], "side": FLIP[e["split"]["side"]]}
    if "high" in e:
        out["high"] = [{**x, "side": FLIP[x["side"]]} for x in e["high"]]
    if "farm" in e:
        f = e["farm"]
        out["farm"] = {**{k: _swap_pair(f[k]) for k in ("lh", "gold", "xp", "cash") if k in f},
                       "lanes": {lane: _swap_pair(v) for lane, v in f["lanes"].items()}}
    if "bar" in e:
        out["bar"] = -e["bar"] if e["bar"] else e["bar"]
    if "win" in e:
        out["win"] = _chance(e["win"])
    return out


def swap_sides(replay: dict) -> dict:
    """Troca A e B em todo o replay: vencedor, barra (positiva = rumo ao trono de B), heróis, confrontos, lojas,
    estatísticas e a chance estimada de vitória."""
    if not replay:
        return replay
    out = dict(replay)
    if out.get("winner") in FLIP:
        out["winner"] = FLIP[out["winner"]]
    if "bar" in out:
        out["bar"] = -out["bar"] if out["bar"] else out["bar"]
    for key in ("heroes", "stats"):
        if key in out:
            out[key] = _swap_pair(out[key])
    if "events" in out:
        out["events"] = [swap_event(e) for e in out["events"]]
    for key in ("shops", "buys", "expired"):
        if key in out:
            out[key] = [{**s, "side": FLIP[s["side"]]} if s.get("side") in FLIP else s for s in out[key]]
    win = out.get("win")
    if win:
        out["win"] = {**win, **({"start": _chance(win["start"])} if "start" in win else {}),
                      **({"shops": {k: _chance(v) for k, v in win["shops"].items()}} if "shops" in win else {})}
    return out
