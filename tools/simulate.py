"""Simulação em lote: mede A1–A8 (SPEC-DOTA86-001) e F1–F6 (SPEC-DOTA86-002).

Uso:
    python -B tools/simulate.py --matches 20000 --seed 86            # só imprime
    python -B tools/simulate.py --matches 20000 --seed 86 --rev 3    # grava .atena/evidence/M0-balance-r3.*
"""
from __future__ import annotations

import argparse
import copy
import json
import random
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import as_common, fresh, random_lineup, smart_lineup  # noqa: E402
from dota86.durability import consume_after_match  # noqa: E402
from dota86.power import item_attr_value  # noqa: E402

F1_TARGET = {1: (3, 5), 2: (3, 4), 3: (2, 3), 4: (2, 2), 5: (1, 2)}


def rate(w, n):
    return round(w / n, 4) if n else None


def reorder(lineup, mode, rng):
    lu = copy.deepcopy(lineup)
    for s in lu.slots:
        if mode == "asc":
            s.items.sort(key=lambda i: i.item_id)
            s.items.sort(key=lambda i: CAT.items[i.item_id].cost)
        elif mode == "desc":
            s.items.sort(key=lambda i: i.item_id)
            s.items.sort(key=lambda i: -CAT.items[i.item_id].cost)
        else:
            rng.shuffle(s.items)
    return lu


CAT = None


def run(matches: int, seed: int) -> dict:
    global CAT
    CAT = cat = load_catalog()
    rng = random.Random(seed)
    teams_sorted = sorted(cat.bot_teams())
    tactics_sorted = sorted(R.TACTICS)
    n_side = max(2000, matches // 4)

    def pm(a, b):
        return play_match(cat, a, b, seed=rng.randrange(1 << 30))

    # --- Partidas aleatórias: A1, A2, A3, A8, F3, F6 ------------------------
    tactic = defaultdict(lambda: [0, 0])
    hero = defaultdict(lambda: [0, 0])
    team = defaultdict(lambda: [0, 0])
    reasons = defaultdict(int)
    ended = defaultdict(int)
    throne_early = 0
    log_ok = 0
    shop_ok = shop_expected = 0
    lead_early = lead_early_won = 0
    for _ in range(matches):
        a, b = random_lineup(cat, rng), random_lineup(cat, rng)
        res = pm(a, b)
        reasons[res.reason] += 1
        ended[res.ended_phase] += 1
        throne_early += res.throne_before_late
        if res.duels and all(d.line in res.log for d in res.duels):
            log_ok += 1
        expected = 1 + sum(1 for _, after, _ in R.SHOPS if after and after in res.bar_after_phase
                           and not (res.reason == "throne" and res.ended_phase == after))
        shop_expected += 10 * expected
        shop_ok += sum(1 for l in res.log if l.startswith("[LOJA"))
        be = res.bar_after_phase.get("early", 0.0)
        if be and not (res.reason == "throne" and res.ended_phase == "early"):
            lead_early += 1
            lead_early_won += res.winner == ("A" if be > 0 else "B")
        sides = {"A": a, "B": b}
        if a.tactic != b.tactic:
            for s, lu in sides.items():
                tactic[lu.tactic][1] += 1
                tactic[lu.tactic][0] += res.winner == s
        if a.team_id != b.team_id:
            for s, lu in sides.items():
                team[lu.team_id][1] += 1
                team[lu.team_id][0] += res.winner == s
        ha = {sl.hero_id for sl in a.slots}
        hb = {sl.hero_id for sl in b.slots}
        for h in ha ^ hb:
            s = "A" if h in ha else "B"
            hero[h][1] += 1
            hero[h][0] += res.winner == s

    # --- A4: carry late × carry early na pos 1, mesmos itens ---------------
    late1 = sorted(h.id for h in cat.heroes.values() if h.profile == "late" and h.positions[0] == 1)
    early1 = sorted(h.id for h in cat.heroes.values() if h.profile == "early" and h.positions[0] == 1)
    reached = late_won = 0
    for _ in range(n_side):
        a, b = random_lineup(cat, rng, tactic="balanced"), random_lineup(cat, rng, tactic="balanced")
        a.slot(1).hero_id = rng.choice([h for h in late1 if h not in {s.hero_id for s in a.slots[1:]}])
        b.slot(1).hero_id = rng.choice([h for h in early1 if h not in {s.hero_id for s in b.slots[1:]}])
        b.slot(1).items = copy.deepcopy(a.slot(1).items)
        res = pm(a, b)
        late = [d for d in res.duels if d.phase == "late"]
        if late:
            reached += 1
            late_won += late[0].winner == "A"

    # --- A5 por ouro ---------------------------------------------------------
    violations = []
    for h in cat.heroes.values():
        if h.attr == "uni":
            continue
        on = [it for it in cat.items.values() if it.category == h.attr]
        best_eff_on = max(item_attr_value(h, it) / it.cost for it in on)
        for x in cat.items.values():
            if x.category in ("universal", h.attr):
                continue
            vx = item_attr_value(h, x)
            similar = [y for y in on if y.cost <= x.cost * 1.15]
            ok = any(item_attr_value(h, y) > vx for y in similar) if similar else vx / x.cost < best_eff_on
            if not ok:
                violations.append(f"{h.id}: {x.id}")

    # --- A6: partidas até o 1º item zerar (só comprados gastam) -------------
    first_zero = []
    for t in teams_sorted:
        lu = smart_lineup(cat, t, rng)
        n = 0
        while all(i.durability > 0 for s in lu.slots for i in s.items + s.starting) and n < 50:
            res = pm(lu, random_lineup(cat, rng))
            consume_after_match(lu, res.bought["A"])
            n += 1
        first_zero.append(n)
        # (iniciais e completos contam: a loja inicial garante gasto em toda partida)

    # --- A7: critério × aleatório -------------------------------------------
    sw = 0
    for _ in range(n_side):
        smart = smart_lineup(cat, rng.choice(teams_sorted), rng)
        rnd = random_lineup(cat, rng)
        if rng.random() < 0.5:
            sw += pm(smart, rnd).winner == "A"
        else:
            sw += pm(rnd, smart).winner == "B"

    # --- I1/I2 e F1: times com critério entre si ---------------------------
    def smart_round_robin(signature: bool):
        sm = defaultdict(lambda: [0, 0])
        items_by_pos = defaultdict(list)
        for _ in range(max(3000, matches // 4)):
            t1, t2 = rng.sample(teams_sorted, 2)
            k1 = None if signature else rng.choice(tactics_sorted)
            k2 = None if signature else rng.choice(tactics_sorted)
            res = pm(smart_lineup(cat, t1, rng, tactic=k1), smart_lineup(cat, t2, rng, tactic=k2))
            for t, s in ((t1, "A"), (t2, "B")):
                sm[t][1] += 1
                sm[t][0] += res.winner == s
            if res.ended_phase == "late":
                for s in ("A", "B"):
                    for pos, b in res.bought[s].items():
                        items_by_pos[pos].append(len(b["items"]))
        return {k: rate(*v) for k, v in sorted(sm.items())}, items_by_pos

    smart_team_rates, items_by_pos = smart_round_robin(signature=False)
    smart_team_sig_rates, _ = smart_round_robin(signature=True)
    f1 = {p: round(sum(v) / len(v), 2) for p, v in sorted(items_by_pos.items())}

    # --- E1: deck todo Comum × decks todos Comuns de outros times (mesma categoria) ---
    # (informativo: deck Comum × deck completo de outro time)
    e1 = e1_full = 0
    for i in range(n_side):
        t1, t2 = rng.sample(teams_sorted, 2)
        common = as_common(smart_lineup(cat, t1, rng, tactic=rng.choice(tactics_sorted)))
        other = smart_lineup(cat, t2, rng, tactic=rng.choice(tactics_sorted))
        for opp, key in ((as_common(other), "same"), (other, "full")):
            won = (pm(common, opp).winner == "A") if i % 2 == 0 else (pm(opp, common).winner == "B")
            if key == "same":
                e1 += won
            else:
                e1_full += won
    e1, e1_full = rate(e1, n_side), rate(e1_full, n_side)

    # --- F2: mesma build em ordens diferentes ------------------------------
    order_w = defaultdict(int)
    for _ in range(n_side):
        t1, t2 = rng.sample(teams_sorted, 2)   # contra outro time com critério: contra aleatório a ordem não pesa
        base = smart_lineup(cat, t1, rng, tactic=rng.choice(tactics_sorted))
        opp = smart_lineup(cat, t2, rng, tactic=rng.choice(tactics_sorted))
        for mode in ("asc", "desc", "shuffle"):
            order_w[mode] += pm(reorder(base, mode, rng), copy.deepcopy(opp)).winner == "A"
    order_rates = {k: rate(v, n_side) for k, v in order_w.items()}
    f2 = round((max(order_rates.values()) - min(order_rates.values())) * 100, 1)

    tactic_rates = {k: rate(*v) for k, v in sorted(tactic.items())}
    hero_rates = {k: rate(*v) for k, v in sorted(hero.items(), key=lambda kv: -kv[1][0] / max(1, kv[1][1]))}
    team_rates = {k: rate(*v) for k, v in sorted(team.items())}
    a3 = rate(throne_early, matches)
    a4 = rate(late_won, reached)
    a7 = rate(sw, n_side)
    f3 = rate(lead_early_won, lead_early)
    worst_hero = max(hero_rates.values())

    criteria = {
        "A1": {"metric": "max win rate por tática", "value": max(tactic_rates.values()), "target": "<= 0.60",
               "pass": max(tactic_rates.values()) <= 0.60},
        "A2": {"metric": "max win rate por herói / time", "value": [worst_hero, max(team_rates.values())],
               "target": "<= 0.60", "pass": worst_hero <= 0.60 and max(team_rates.values()) <= 0.60},
        "A3": {"metric": "trono antes do late", "value": a3, "target": "0.20–0.35", "pass": 0.20 <= a3 <= 0.35},
        "A4": {"metric": "carry late vence a luta late (pos1 late × early)", "value": a4, "target": "> 0.65",
               "pass": a4 is not None and a4 > 0.65, "reached_late": reached},
        "A5": {"metric": "violações item fora do atributo (por ouro)", "value": len(violations), "target": "0",
               "pass": not violations, "violations": violations[:20]},
        "A6": {"metric": "partidas até 1º item (inicial ou completo) zerar (times com critério, cartas comuns)",
               "value": [min(first_zero), max(first_zero)], "target": "3–5",
               "pass": all(3 <= x <= 5 for x in first_zero)},
        "A7": {"metric": "critério × aleatório", "value": a7, "target": ">= 0.75", "pass": a7 >= 0.75},
        "A8": {"metric": "partidas com log completo", "value": rate(log_ok, matches), "target": "1.0",
               "pass": log_ok == matches},
        "F1": {"metric": "itens completos comprados até o late, por posição", "value": f1,
               "target": "1: 3–5 · 2: 3–4 · 3: 2–3 · 4: 2 · 5: 1–2",
               "pass": all(F1_TARGET[p][0] - 0.5 <= v <= F1_TARGET[p][1] + 0.5 for p, v in f1.items())},
        "F2": {"metric": "melhor − pior ordem da mesma build (pontos)", "value": f2, "target": "5–20",
               "pass": 5 <= f2 <= 20, "orders": order_rates},
        "F3": {"metric": "quem lidera a barra no fim do early vence", "value": f3, "target": "0.55–0.70",
               "pass": f3 is not None and 0.55 <= f3 <= 0.70},
        "E1": {"metric": "deck todo Comum × decks todos Comuns de outros times (mesma categoria)", "value": e1,
               "target": "0.40–0.60", "pass": 0.40 <= e1 <= 0.60, "vs_full_decks": e1_full},
        "F6": {"metric": "linhas de loja / esperadas", "value": rate(shop_ok, shop_expected), "target": "1.0",
               "pass": shop_ok == shop_expected},
    }
    info = {
        "I1": {"metric": "times com critério, tática aleatória: max / min",
               "value": [max(smart_team_rates.values()), min(smart_team_rates.values())], "target": "0.40–0.60",
               "pass": max(smart_team_rates.values()) <= 0.60 and min(smart_team_rates.values()) >= 0.40},
        "I2": {"metric": "times com critério, tática assinatura: max / min",
               "value": [max(smart_team_sig_rates.values()), min(smart_team_sig_rates.values())],
               "target": "0.40–0.60",
               "pass": max(smart_team_sig_rates.values()) <= 0.60 and min(smart_team_sig_rates.values()) >= 0.40},
    }
    return {
        "date": date.today().isoformat(),
        "matches": matches,
        "seed": seed,
        "rules": {k: getattr(R, k) for k in ("UNIVERSAL_SUM_WEIGHT", "UNIVERSAL_MAX_WEIGHT", "MARGIN_SCALE",
                                              "PUSH_STAT_SCALE", "POSITION_GOLD", "DUEL_GOLD",
                                              "COMEBACK_GOLD_MULT", "RARITY_DURABILITY")},
        "duel_weights": {ph: [d[4] for d in R.DUELS[ph]] for ph in R.PHASES},
        "criteria": criteria,
        "informative": info,
        "smart_team_win_rates": smart_team_rates,
        "smart_team_signature_win_rates": smart_team_sig_rates,
        "reasons": dict(reasons),
        "ended_phase": dict(ended),
        "tactic_win_rates": tactic_rates,
        "team_win_rates": team_rates,
        "hero_win_rates": hero_rates,
    }


def to_md(rep: dict, rev: int) -> str:
    L = [f"# M0 — Relatório de balanceamento r{rev}", "",
         f"Data: {rep['date']} · partidas: {rep['matches']} · seed: {rep['seed']}",
         "Gerado por `python -B tools/simulate.py`. Times aleatórios, salvo onde indicado.", "",
         "| Critério | Métrica | Valor | Alvo | Resultado |", "|---|---|---|---|---|"]
    for k, c in rep["criteria"].items():
        L.append(f"| {k} | {c['metric']} | {c['value']} | {c['target']} | {'PASS' if c['pass'] else 'FALHA'} |")
    for k, c in rep["informative"].items():
        L.append(f"| {k} | {c['metric']} | {c['value']} | {c['target']} | {'ok' if c['pass'] else 'ATENÇÃO'} |")
    L += ["", "## Ordem de build (F2)", "", "| Ordem | Win rate contra time com critério |", "|---|---|"]
    L += [f"| {k} | {v:.1%} |" for k, v in rep["criteria"]["F2"]["orders"].items()]
    L += ["", "## Times com critério entre si (informativo)", "",
          "| Time | Tática aleatória (I1) | Tática assinatura (I2) |", "|---|---|---|"]
    L += [f"| {k} | {v:.1%} | {rep['smart_team_signature_win_rates'][k]:.1%} |"
          for k, v in rep["smart_team_win_rates"].items()]
    L += ["", "## Táticas", "", "| Tática | Win rate |", "|---|---|"]
    L += [f"| {k} | {v:.1%} |" for k, v in rep["tactic_win_rates"].items()]
    L += ["", "## Times", "", "| Time | Win rate |", "|---|---|"]
    L += [f"| {k} | {v:.1%} |" for k, v in rep["team_win_rates"].items()]
    hr = list(rep["hero_win_rates"].items())
    L += ["", "## Heróis (5 maiores e 5 menores)", "", "| Herói | Win rate |", "|---|---|"]
    L += [f"| {k} | {v:.1%} |" for k, v in hr[:5] + hr[-5:]]
    L += ["", "## Como terminam as partidas", "", f"- Motivo: {rep['reasons']}", f"- Fase final: {rep['ended_phase']}"]
    return "\n".join(L) + "\n"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--matches", type=int, default=20000)
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--rev", type=int, default=0, help="grava .atena/evidence/M0-balance-r<rev>.* (0 = não grava)")
    args = ap.parse_args()
    rep = run(args.matches, args.seed)
    for k, c in rep["criteria"].items():
        print(f"{k} {'PASS ' if c['pass'] else 'FALHA'} {c['metric']}: {c['value']} (alvo {c['target']})")
    for k, c in rep["informative"].items():
        print(f"{k} {'ok   ' if c['pass'] else 'ATENÇÃO'} {c['metric']}: {c['value']} (alvo {c['target']})")
    print("ordens:", rep["criteria"]["F2"]["orders"])
    print("times com critério (I1):", rep["smart_team_win_rates"])
    print("times com critério (I2):", rep["smart_team_signature_win_rates"])
    print("táticas:", rep["tactic_win_rates"])
    print("times:", rep["team_win_rates"])
    hr = list(rep["hero_win_rates"].items())
    print("heróis top:", hr[:5], "\nheróis fundo:", hr[-5:])
    print("motivos:", rep["reasons"], "fases:", rep["ended_phase"])
    if args.rev:
        ev = ROOT / ".atena" / "evidence"
        ev.mkdir(parents=True, exist_ok=True)
        (ev / f"M0-balance-r{args.rev}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
        (ev / f"M0-balance-r{args.rev}.md").write_text(to_md(rep, args.rev), encoding="utf-8")
        print("evidência gravada em", ev)


if __name__ == "__main__":
    main()
