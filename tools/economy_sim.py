"""Simulador de economia (SPEC-DOTA86-003 M0.5): jogadores ao longo de dias.

Cada jogador persegue um deck-alvo fixo (time com critério, cada carta no seu requisito de
raridade). Por dia: joga partidas (matchmaking por poder → 50% de vitória), ganha Pontos e
Fragmentos, abre baús, funde, repara (queima primeiro, Fragmentos depois) e desmonta sobras.

    python -B tools/economy_sim.py                     # imprime
    python -B tools/economy_sim.py --rev 1             # grava .atena/evidence/ECON-r1.{md,json}
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402

RAR = R.RARITIES
USE_P = {"item_initial": 0.75, "item_complete": 0.34}   # chance de o item ser comprado numa partida (F1)
THRONE_SHARE_OF_WINS = 0.30
FODDER_KEEP = 6                                         # itens guardados para queimar
SINGLES_WHEN_UNMET = 25                                 # política: compra avulsa quando faltam poucas


class Copy:
    __slots__ = ("r", "dur")

    def __init__(self, r: int, dur: int | None):
        self.r = r          # índice em RARITIES
        self.dur = dur      # durabilidade (None para pro/herói/time)


def card_pool(cat):
    return {
        "item_complete": sorted(i for i, it in cat.items.items() if it.tier == "complete"),
        "item_initial": sorted(i for i, it in cat.items.items() if it.tier == "initial"),
        "hero": sorted(cat.heroes),
        "pro": sorted(cat.pros),
        "team": sorted(cat.teams),
    }


def required(cat, kind, cid) -> int:
    if kind.startswith("item"):
        return RAR.index(cat.items[cid].required_rarity)
    if kind == "hero":
        return RAR.index(cat.heroes[cid].required_rarity)
    if kind == "pro":
        return RAR.index(cat.pros[cid].required_rarity)
    return RAR.index(cat.teams[cid].required_rarity)


def target_entries(cat, rng):
    """Lista de (chave, requisito) do deck-alvo, com multiplicidade."""
    lu = smart_lineup(cat, rng.choice(sorted(cat.teams)), rng)
    ent = [(("team", lu.team_id), required(cat, "team", lu.team_id))]
    for s in lu.slots:
        ent.append((("pro", s.pro_id), required(cat, "pro", s.pro_id)))
        ent.append((("hero", s.hero_id), required(cat, "hero", s.hero_id)))
        for inst in s.items:
            ent.append((("item_complete", inst.item_id), required(cat, "item_complete", inst.item_id)))
        for inst in s.starting:
            ent.append((("item_initial", inst.item_id), required(cat, "item_initial", inst.item_id)))
    return ent


def new_copy(kind, r):
    return Copy(r, R.RARITY_DURABILITY[RAR[r]] if kind.startswith("item") else None)


def assign(entries, coll):
    """Associa a cada entrada a melhor cópia livre. Retorna (lista de (entrada, cópia|None), satisfeitas)."""
    used = set()
    out = []
    ok = 0
    # entradas mais exigentes primeiro
    for (key, req) in sorted(entries, key=lambda e: -e[1]):
        best = None
        for c in coll.get(key, []):
            if id(c) in used:
                continue
            usable = c.dur is None or c.dur > 0
            score = (c.r >= req, usable, c.r, c.dur or 0)
            if best is None or score > best[0]:
                best = (score, c)
        if best:
            used.add(id(best[1]))
            out.append(((key, req), best[1]))
            ok += best[1].r >= req
        else:
            out.append(((key, req), None))
    return out, ok, used


def simulate_player(cat, rng, subscriber: bool, matches_per_day: int, days: int):
    pool = card_pool(cat)
    entries = target_entries(cat, rng)
    keys_needed = defaultdict(list)
    for key, req in entries:
        keys_needed[key].append(req)
    coll = defaultdict(list)
    st = {"points": 0.0, "frags": 0.0, "broken": 0, "chests": 0, "fusions": 0,
          "repair_burn": 0, "repair_frag": 0, "dismantled": 0, "points_spent": 0.0, "singles": 0}
    snapshots = {}
    done_day = None

    def open_chest():
        types = list(E.CARD_TYPE_WEIGHTS)
        for _ in range(E.CHEST_CARDS):
            kind = rng.choices(types, [E.CARD_TYPE_WEIGHTS[t] for t in types])[0]
            cid = rng.choice(pool[kind])
            r = RAR.index(rng.choices(list(E.RARITY_ODDS), list(E.RARITY_ODDS.values()))[0])
            coll[(kind, cid)].append(new_copy(kind, r))
        st["chests"] += 1

    def fuse():
        changed = True
        while changed:
            changed = False
            for key, reqs in keys_needed.items():
                _, _, used = assign([(key, q) for q in reqs], {key: coll.get(key, [])})
                satisfied = [c for c in coll.get(key, []) if id(c) in used and c.r >= min(reqs)]
                unmet = len(reqs) - sum(1 for q in sorted(reqs, reverse=True)
                                        if any(c.r >= q for c in coll.get(key, [])))
                need_r = max(reqs)
                spare = [c for c in coll.get(key, []) if c.r < need_r and c not in satisfied]
                if not spare and unmet <= 0:
                    continue
                for r in range(need_r):
                    same = [c for c in spare if c.r == r]
                    if len(same) >= E.FUSION_COPIES:
                        cost = E.FUSION_COST[RAR[r + 1]]
                        if st["frags"] < cost:
                            break
                        for c in same[:E.FUSION_COPIES]:
                            coll[key].remove(c)
                        coll[key].append(new_copy(key[0], r + 1))
                        st["frags"] -= cost
                        st["fusions"] += 1
                        changed = True
                        break

    def repair(assigned):
        fodder = [c for key, cs in coll.items() if key[0].startswith("item") for c in cs
                  if c.dur and id(c) not in assigned[2]]
        fodder.sort(key=lambda c: -c.dur)
        for (key, req), c in assigned[0]:
            if c is None or c.dur is None or c.dur > 0:
                continue
            cap = R.RARITY_DURABILITY[RAR[c.r]]
            if fodder:
                f = fodder.pop(0)
                for k, cs in coll.items():
                    if f in cs:
                        cs.remove(f)
                        break
                c.dur = min(cap, c.dur + f.dur)
                st["repair_burn"] += 1
            else:
                cost = (cap - c.dur) * E.REPAIR_FRAGMENTS_PER_POINT
                if st["frags"] >= cost:
                    st["frags"] -= cost
                    c.dur = cap
                    st["repair_frag"] += 1

    def dismantle(assigned):
        used = assigned[2]
        fodder_kept = 0
        for key in list(coll):
            reqs = keys_needed.get(key)
            keep = []
            for c in sorted(coll[key], key=lambda c: -(c.dur or 0)):
                if id(c) in used:
                    keep.append(c)
                    continue
                if reqs and c.r < max(reqs):
                    keep.append(c)              # material de fusão
                    continue
                if key[0].startswith("item") and c.dur and fodder_kept < FODDER_KEEP:
                    keep.append(c)              # reserva para queima
                    fodder_kept += 1
                    continue
                st["frags"] += E.DISMANTLE[RAR[c.r]]
                st["dismantled"] += 1
            coll[key] = keep

    for _ in range(E.STARTER_CHESTS):
        open_chest()
    daily = E.DAILY_CHESTS["subscriber" if subscriber else "free"]
    free_daily = E.DAILY_FREE_CHESTS["subscriber" if subscriber else "free"]
    for day in range(1, days + 1):
        assigned = assign(entries, coll)
        for m in range(matches_per_day):
            win = rng.random() < 0.5
            mult = 1.0 if m < E.DAILY_FULL_REWARD_MATCHES else E.AFTER_CAP_MULT
            st["points"] += (E.POINTS_WIN if win else E.POINTS_LOSS) * mult
            if win:
                st["frags"] += E.FRAGMENTS_WIN + (E.FRAGMENTS_THRONE_BONUS if rng.random() < THRONE_SHARE_OF_WINS else 0)
            for (key, _), c in assigned[0]:
                if c is not None and c.dur and rng.random() < USE_P[key[0]]:
                    c.dur -= R.DURABILITY_PER_MATCH
                    if c.dur <= 0:
                        c.dur = 0
                        st["broken"] += 1
        for _ in range(free_daily):
            open_chest()
        # carta avulsa primeiro quando faltam poucas cartas; baús enquanto falta muita coisa
        assigned_now = assign(entries, coll)
        unmet = [(key, req) for (key, req), c in assigned_now[0] if c is None or c.r < req]
        singles = 0
        if len(unmet) <= SINGLES_WHEN_UNMET:
            for key, req in sorted(unmet, key=lambda e: -e[1]):
                if singles >= E.DAILY_SINGLE_CARDS or st["points"] < E.SINGLE_CARD_PRICE:
                    break
                st["points"] -= E.SINGLE_CARD_PRICE
                st["points_spent"] += E.SINGLE_CARD_PRICE
                coll[key].append(new_copy(key[0], 0))
                st["singles"] += 1
                singles += 1
        opened = 0
        while opened < daily and st["points"] >= E.CHEST_PRICE:
            st["points"] -= E.CHEST_PRICE
            st["points_spent"] += E.CHEST_PRICE
            open_chest()
            opened += 1
        fuse()
        assigned = assign(entries, coll)
        repair(assigned)
        dismantle(assigned)
        _, ok, _ = assign(entries, coll)
        if done_day is None and ok == len(entries):
            done_day = day
        if day in (30, 60, 90):
            snapshots[day] = {"points": round(st["points"]), "frags": round(st["frags"]),
                              "progress": round(ok / len(entries), 3)}
    return done_day, snapshots, st, len(entries)


def run(players: int, days: int, seed: int) -> dict:
    cat = load_catalog()
    profiles = {
        "gratuito ativo (10 partidas/dia)": (False, 10),
        "assinante ativo (10 partidas/dia)": (True, 10),
        "gratuito casual (5 partidas/dia)": (False, 5),
    }
    out = {}
    for name, (sub, mpd) in profiles.items():
        rng = random.Random(seed)       # mesma seed → mesmos decks-alvo entre perfis
        res = [simulate_player(cat, rng, sub, mpd, days) for _ in range(players)]
        done = [r[0] for r in res]
        finished = sorted(d for d in done if d is not None)
        snap = {d: {k: round(statistics.mean(r[1][d][k] for r in res), 3) for k in ("points", "frags", "progress")}
                for d in (30, 60, 90)}
        out[name] = {
            "median_days": statistics.median(done) if len(finished) == players else None,
            "completed_share": round(len(finished) / players, 3),
            "p25_p75": [finished[len(finished) // 4], finished[3 * len(finished) // 4]] if finished else None,
            "snapshots": snap,
            "per_player_avg": {k: round(statistics.mean(r[2][k] for r in res), 1)
                               for k in ("chests", "singles", "fusions", "repair_burn", "repair_frag",
                                         "dismantled", "broken")},
            "deck_entries": res[0][3],
        }
    free = out["gratuito ativo (10 partidas/dia)"]
    sub = out["assinante ativo (10 partidas/dia)"]
    e2 = free["median_days"]
    e3 = None if (free["median_days"] is None or sub["median_days"] is None) else \
        round(1 - sub["median_days"] / free["median_days"], 3)
    pts = [free["snapshots"][d]["points"] for d in (30, 60, 90)]
    criteria = {
        "E2": {"metric": "mediana de dias até o 1º deck a 100% (gratuito ativo)", "value": e2, "target": "30–60",
               "pass": e2 is not None and 30 <= e2 <= 60},
        "E3": {"metric": "assinante mais rápido que gratuito (fração)", "value": e3, "target": "<= 0.20",
               "pass": e3 is not None and e3 <= 0.20},
        "E4": {"metric": "Pontos parados (gratuito ativo) nos dias 30/60/90", "value": pts,
               "target": "estável", "pass": pts[2] <= max(pts[1] * 1.10, pts[1] + 50)},
    }
    return {"date": date.today().isoformat(), "players": players, "days": days, "seed": seed,
            "economy": {k: getattr(E, k) for k in dir(E) if k.isupper()},
            "criteria": criteria, "profiles": out}


def to_md(rep, rev):
    L = [f"# Economia — simulação r{rev}", "",
         f"Data: {rep['date']} · jogadores por perfil: {rep['players']} · dias: {rep['days']} · seed: {rep['seed']}",
         "Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).", "",
         "| Critério | Métrica | Valor | Alvo | Resultado |", "|---|---|---|---|---|"]
    for k, c in rep["criteria"].items():
        L.append(f"| {k} | {c['metric']} | {c['value']} | {c['target']} | {'PASS' if c['pass'] else 'FALHA'} |")
    L += ["", "| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |",
          "|---|---|---|---|---|---|---|"]
    for name, p in rep["profiles"].items():
        s = p["snapshots"]
        L.append(f"| {name} | {p['median_days']} | {p['completed_share']:.0%} | {p['p25_p75']} | "
                 f"{s[30]['progress']:.0%} / {s[60]['progress']:.0%} / {s[90]['progress']:.0%} | "
                 f"{s[90]['points']} | {s[90]['frags']} |")
    L += ["", "Médias por jogador no período:", ""]
    for name, p in rep["profiles"].items():
        L.append(f"- {name}: {p['per_player_avg']}")
    return "\n".join(L) + "\n"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--players", type=int, default=100)
    ap.add_argument("--days", type=int, default=180)
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--rev", type=int, default=0)
    args = ap.parse_args()
    rep = run(args.players, args.days, args.seed)
    for k, c in rep["criteria"].items():
        print(f"{k} {'PASS ' if c['pass'] else 'FALHA'} {c['metric']}: {c['value']} (alvo {c['target']})")
    for name, p in rep["profiles"].items():
        print(name, "| mediana", p["median_days"], "| completaram", p["completed_share"], "|", p["snapshots"],
              "|", p["per_player_avg"])
    if args.rev:
        ev = ROOT / ".atena" / "evidence"
        (ev / f"ECON-r{args.rev}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
        (ev / f"ECON-r{args.rev}.md").write_text(to_md(rep, args.rev), encoding="utf-8")
        print("evidência gravada em", ev)


if __name__ == "__main__":
    main()
