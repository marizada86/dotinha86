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
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86.durability import mid_max, roll_max  # noqa: E402

RAR = R.RARITIES
USE_P = {"item_initial": 0.75, "item_complete": 0.34}   # chance de o item ser comprado numa partida (F1)
THRONE_SHARE_OF_WINS = 0.30
FODDER_KEEP = 6                                         # itens guardados para queimar
SINGLES_WHEN_UNMET = 25                                 # política: compra avulsa quando faltam poucas


# Durabilidade máxima por cópia (PLAN-DOTA86-017): "roll" sorteia na faixa da raridade como o jogo; "fixed" usa o
# meio (comportamento até o ECON-r6, para comparação). O sorteio usa um gerador próprio, então a sequência principal
# (baús, vitórias, uso) é a mesma nos dois modos e a diferença medida é só a da durabilidade.
DUR_MODE = "roll"
DUR_RNG = random.Random(0)


class Copy:
    __slots__ = ("r", "dur", "mx", "forged")

    def __init__(self, r: int, dur: int | None, forged: bool = False, mx: int | None = None):
        self.r = r          # índice em RARITIES
        self.dur = dur      # durabilidade (None para pro/herói/time)
        self.mx = mx if mx is not None else dur   # durabilidade máxima da cópia
        self.forged = forged  # cópia da Forja: Comum, não funde nem desmonta, pode ser queimada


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


def new_copy(kind, r, floor: int | None = None):
    """Cópia nova: item com máximo sorteado (baú, avulsa) ou no meio da faixa (DUR_MODE="fixed").
    `floor`: piso da fusão (maior máximo das cópias fundidas)."""
    if not kind.startswith("item"):
        return Copy(r, None)
    rar = RAR[r]
    mx = roll_max(rar, DUR_RNG, floor=floor) if DUR_MODE == "roll" else max(mid_max(rar), floor or 0)
    return Copy(r, mx, mx=mx)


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


def forge_price(cat, key) -> int | None:
    """Preço da Forja (PLAN-DOTA86-005) ou None se a Forja estiver desligada."""
    if not E.FORGE_ENABLED:
        return None
    kind, cid = key
    if kind == "item_initial":
        return E.FORGE_PRICE["initial"]
    return E.FORGE_PRICE[cat.items[cid].required_rarity]


def simulate_player(cat, rng, subscriber: bool, matches_per_day: int, days: int, themed: bool = False):
    """themed=True: compra só baús temáticos (PLAN-DOTA86-012) do tipo com mais faltas no deck-alvo (E6)."""
    pool = card_pool(cat)
    entries = target_entries(cat, rng)
    keys_needed = defaultdict(list)
    for key, req in entries:
        keys_needed[key].append(req)
    coll = defaultdict(list)
    st = {"points": float(E.STARTER_KIT_POINTS), "frags": float(E.STARTER_KIT_FRAGMENTS),   # kit do dia 1 (PLAN-013 D2)
          "broken": 0, "chests": 0, "fusions": 0,
          "repair_burn": 0, "repair_frag": 0, "dismantled": 0, "points_spent": 0.0, "singles": 0,
          "repair_frag_spent": 0, "matches": 0}
    snapshots = {}
    usable = {}
    done_day = None
    discovered = set()
    st["forged"] = 0

    def open_chest():
        types = list(E.CARD_TYPE_WEIGHTS)
        for _ in range(E.CHEST_CARDS):
            kind = rng.choices(types, [E.CARD_TYPE_WEIGHTS[t] for t in types])[0]
            cid = rng.choice(pool[kind])
            r = RAR.index(rng.choices(list(E.RARITY_ODDS), list(E.RARITY_ODDS.values()))[0])
            coll[(kind, cid)].append(new_copy(kind, r))
            discovered.add((kind, cid))
        st["chests"] += 1

    def open_themed():
        # tipo (pro, herói ou item completo) com mais entradas do deck-alvo ainda sem carta da raridade exigida
        unmet = Counter()
        for (key, req), c in assign(entries, coll)[0]:
            if (c is None or c.r < req) and key[0] in ("pro", "hero", "item_complete"):
                unmet[key[0]] += 1
        kind = unmet.most_common(1)[0][0] if unmet else "item_complete"
        for _ in range(E.THEMED_CHEST_CARDS):
            cid = rng.choice(pool[kind])
            r = RAR.index(rng.choices(list(E.RARITY_ODDS), list(E.RARITY_ODDS.values()))[0])
            coll[(kind, cid)].append(new_copy(kind, r))
            discovered.add((kind, cid))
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
                spare = [c for c in coll.get(key, []) if c.r < need_r and c not in satisfied and not c.forged]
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
                        floor = max((c.mx or 0) for c in same[:E.FUSION_COPIES]) if key[0].startswith("item") else None
                        coll[key].append(new_copy(key[0], r + 1, floor=floor))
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
            cap = c.mx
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
                    st["repair_frag_spent"] += cost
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
                if c.forged:
                    keep.append(c)              # cópia da Forja: não desmonta (vira reserva de queima)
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

    def forge_day(wallet):
        """Forja: para cada item do deck-alvo já descoberto, completa as cópias utilizáveis que faltam."""
        forges = 0
        items_needed = [(k, v) for k, v in keys_needed.items() if k[0].startswith("item")]
        for key, reqs in sorted(items_needed, key=lambda kv: forge_price(cat, kv[0]) or 0):
            if key not in discovered:
                continue
            price = forge_price(cat, key)
            if price is None:
                continue
            short = len(reqs) - sum(1 for c in coll.get(key, []) if (c.dur or 0) > 0)
            while short > 0 and st[wallet] >= price and forges < lim["forges"]:
                forges += 1
                st[wallet] -= price
                coll[key].append(Copy(0, mid_max("common"), forged=True))      # Forja: meio da faixa (Q4)
                st["forged"] += 1
                short -= 1

    for _ in range(E.STARTER_CHESTS):
        open_chest()
    lim, rmult = E.limits(subscriber), E.reward_mult(subscriber)      # VIP (PLAN-DOTA86-007)
    daily, free_daily = lim["chests"], lim["free_chests"]
    for day in range(1, days + 1):
        assigned = assign(entries, coll)
        for m in range(matches_per_day):
            win = rng.random() < 0.5
            st["matches"] += 1
            mult = (1.0 if m < lim["full_reward_matches"] else E.AFTER_CAP_MULT) * rmult
            st["points"] += (E.POINTS_WIN if win else E.POINTS_LOSS) * mult
            if win:
                st["frags"] += (E.FRAGMENTS_WIN + (E.FRAGMENTS_THRONE_BONUS if rng.random() < THRONE_SHARE_OF_WINS else 0)) * mult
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
                if singles >= lim["singles"] or st["points"] < E.SINGLE_CARD_PRICE:
                    break
                st["points"] -= E.SINGLE_CARD_PRICE
                st["points_spent"] += E.SINGLE_CARD_PRICE
                coll[key].append(new_copy(key[0], 0))
                discovered.add(key)
                st["singles"] += 1
                singles += 1
        if E.FORGE_CURRENCY == "points":
            forge_day("points")            # Forja em Pontos: disputa com os baús, não com a fusão
        opened = 0
        price = E.THEMED_CHEST_PRICE if themed else E.CHEST_PRICE
        while opened < daily and st["points"] >= price:
            st["points"] -= price
            st["points_spent"] += price
            open_themed() if themed else open_chest()
            opened += 1
        fuse()
        assigned = assign(entries, coll)
        repair(assigned)
        dismantle(assign(entries, coll))     # desmonta as sobras antes de forjar (Fragmentos do dia)
        if E.FORGE_CURRENCY == "fragments":
            forge_day("frags")
        _, ok, _ = assign(entries, coll)
        if done_day is None and ok == len(entries):
            done_day = day
        if day in (3, 7, 14):
            # utilizável = há uma cópia com durabilidade para a entrada (qualquer raridade)
            total = ok_n = undisc = 0
            for key, reqs in keys_needed.items():
                if not key[0].startswith("item"):
                    continue
                have = min(len(reqs), sum(1 for c in coll.get(key, []) if (c.dur or 0) > 0))
                total += len(reqs)
                ok_n += have
                undisc += 0 if key in discovered else len(reqs)
            usable[day] = ok_n / total
            usable[f"undiscovered_{day}"] = undisc / total
            usable[f"frags_{day}"] = st["frags"]
        if day in (30, 60, 90):
            snapshots[day] = {"points": round(st["points"]), "frags": round(st["frags"]),
                              "progress": round(ok / len(entries), 3)}
    return done_day, snapshots, st, len(entries), usable


E5_SEEDS = 3


def e5_usable7(cat, seed: int, players: int, forge: bool) -> float:
    """Itens do deck-alvo utilizáveis no dia 7 (gratuito ativo), com ou sem Forja, com a seed e o sorteio de
    durabilidade do perfil. Simula só 14 dias: como os jogadores dividem o mesmo gerador, o valor não é igual ao da
    rodada de 180 dias (outra amostra, do mesmo tamanho); por isso os dois lados do E5 usam sempre esta função."""
    was = E.FORGE_ENABLED
    E.FORGE_ENABLED = forge
    try:
        rng = random.Random(seed)
        DUR_RNG.seed(seed * 7919 + 17)
        return round(statistics.mean(simulate_player(cat, rng, False, 10, 14)[4][7] for _ in range(players)), 3)
    finally:
        E.FORGE_ENABLED = was


def run(players: int, days: int, seed: int) -> dict:
    cat = load_catalog()
    profiles = {
        "gratuito ativo (10 partidas/dia)": (False, 10),
        "VIP ativo (10 partidas/dia)": (True, 10),
        "gratuito casual (5 partidas/dia)": (False, 5),
    }
    out = {}
    for name, (sub, mpd) in profiles.items():
        rng = random.Random(seed)       # mesma seed → mesmos decks-alvo entre perfis
        DUR_RNG.seed(seed * 7919 + 17)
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
                                         "dismantled", "broken", "forged", "repair_frag_spent", "matches")},
            "deck_entries": res[0][3],
            "usable_items": {d: round(statistics.mean(r[4][d] for r in res), 3) for d in (3, 7, 14)},
            "undiscovered_items": {d: round(statistics.mean(r[4][f"undiscovered_{d}"] for r in res), 3) for d in (3, 7, 14)},
            "frags_early": {d: round(statistics.mean(r[4][f"frags_{d}"] for r in res), 1) for d in (3, 7, 14)},
        }
    free = out["gratuito ativo (10 partidas/dia)"]
    # E5: ganho da Forja no dia 7 (gratuito ativo) contra o mesmo perfil sem Forja, pareado por seed, na MÉDIA de
    # E5_SEEDS seeds (seed, seed+1, …). Decisão do dono em 2026-12-01 (DUR-r3): numa seed só, o ganho oscila ±0,01.
    e5 = []
    for k in range(E5_SEEDS):
        s_ = seed + k
        with_forge = e5_usable7(cat, s_, players, forge=True)
        e5.append([s_, e5_usable7(cat, s_, players, forge=False), with_forge])
    base7 = round(statistics.mean(v[1] for v in e5), 3)
    forge7 = round(statistics.mean(v[2] for v in e5), 3)
    # E6 (PLAN-DOTA86-012): só baús temáticos x só baús comuns, mesma seed e mesma renda
    e6 = {}
    for name, sub_flag in (("gratuito", False), ("VIP", True)):
        rng = random.Random(seed)
        DUR_RNG.seed(seed * 7919 + 17)
        th = [simulate_player(cat, rng, sub_flag, 10, days, themed=True)[0] for _ in range(players)]
        base = out[f"{'VIP' if sub_flag else 'gratuito'} ativo (10 partidas/dia)"]["median_days"]
        med = statistics.median(th) if all(d is not None for d in th) else None
        e6[name] = [base, med, None if (base is None or med is None) else round(1 - med / base, 3)]
    sub = out["VIP ativo (10 partidas/dia)"]
    e2 = free["median_days"]
    e3 = None if (free["median_days"] is None or sub["median_days"] is None) else \
        round(free["median_days"] / sub["median_days"], 3)
    pts = [free["snapshots"][d]["points"] for d in (30, 60, 90)]
    criteria = {
        "E2": {"metric": "mediana de dias até o 1º deck a 100% (gratuito ativo)", "value": e2, "target": "30–60",
               "pass": e2 is not None and 30 <= e2 <= 60},
        "E3": {"metric": "VIP progride X vezes o gratuito (dias do gratuito ÷ dias do VIP; PLAN-DOTA86-007)",
               "value": e3, "target": "1.4–1.6", "pass": e3 is not None and 1.4 <= e3 <= 1.6},
        "E4": {"metric": "Pontos parados (gratuito ativo) nos dias 30/60/90", "value": pts,
               "target": "estável", "pass": pts[2] <= max(pts[1] * 1.10, pts[1] + 50)},
        "E5": {"metric": f"itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho); "
                         f"média de {E5_SEEDS} seeds",
               "value": [base7, forge7, round(forge7 - base7, 3)],
               "per_seed": [[s_, b, f, round(f - b, 3)] for s_, b, f in e5],
               "target": "com Forja >= 0.65 e ganho >= +0.05 (alvo revisto em 2026-11-30; média de 3 seeds desde 2026-12-01)",
               "pass": forge7 >= 0.65 and forge7 - base7 >= 0.05},
        "E6": {"metric": "dias até o 1º deck: só baús comuns → só temáticos (encurtamento), gratuito e VIP",
               "value": e6, "target": "encurtamento <= 20% (PLAN-DOTA86-012)",
               "pass": all(v[2] is not None and v[2] <= 0.20 for v in e6.values())},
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
    L += ["", "Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:", ""]
    for name, p in rep["profiles"].items():
        u = p["usable_items"]
        L.append(f"- {name}: {u[3]:.0%} / {u[7]:.0%} / {u[14]:.0%}")
    f = rep["economy"]
    L += ["", f"Forja: {'ligada, preços ' + str(f['FORGE_PRICE']) + ', até ' + str(f['DAILY_FORGES']) + ' por dia' if f['FORGE_ENABLED'] else 'desligada'}."]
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
    ap.add_argument("--forge-daily", type=int)
    ap.add_argument("--forge-currency", choices=("fragments", "points"))
    ap.add_argument("--no-forge", action="store_true", help="desliga a Forja (comparação)")
    ap.add_argument("--forge", help="preços da Forja: inicial,comum,rara,épica,lendária; '-' = não forjável (ex.: 0,0,0,-,-)")
    ap.add_argument("--themed-price", type=int, help="preço do baú temático em Pontos (E6; PLAN-DOTA86-012)")
    ap.add_argument("--fixed-durability", action="store_true",
                    help="máximo fixo no meio da faixa (como até o ECON-r6), para comparar com o sorteio (PLAN-DOTA86-017)")
    ap.add_argument("--json", help="grava o relatório completo neste arquivo (sem gravar evidência)")
    args = ap.parse_args()
    global DUR_MODE
    if args.fixed_durability:
        DUR_MODE = "fixed"
    if args.no_forge:
        E.FORGE_ENABLED = False
    if args.forge_currency:
        E.FORGE_CURRENCY = args.forge_currency
    if args.forge_daily is not None:
        E.DAILY_FORGES = args.forge_daily
    if args.forge:
        E.FORGE_PRICE = dict(zip(("initial", *RAR), (None if x == "-" else int(x) for x in args.forge.split(","))))
    if args.themed_price:
        E.THEMED_CHEST_PRICE = args.themed_price
    rep = run(args.players, args.days, args.seed)
    rep["durability_mode"] = DUR_MODE
    if args.json:
        Path(args.json).write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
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
