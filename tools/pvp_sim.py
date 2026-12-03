"""M2.0 — medir o matchmaking do PvP antes de implementar (SPEC-DOTA86-008).

População de decks do jogador novo ao deck a 100%:
- "novo": baús iniciais + "Preencher com a coleção";
- "colecao": baús iniciais + 3–80 baús + "Preencher com a coleção";
- "time": deck pronto de um time com progresso p ∈ [0, 1]: cada carta fica ~(1 − p) × 3 degraus abaixo
  do requisito (com ruído) e o pro no nível ~1 + 19p. É a forma de progresso que o economy_sim mede
  (raridade e nível), sem rodar a economia dia a dia; VIP e gratuito só diferem na velocidade.
Tática: metade usa a assinatura do time, metade uma tática aleatória.

Critérios:
- MM1: casando pelos 3 vizinhos mais próximos, a vitória real do desafiante (100 partidas) fica em 35–65%
       em ≥ 90% dos pares; comparado com o casamento por poder efetivo;
- MM2: refazer a partida com a seed e os dois decks dá o mesmo log (100%);
- MM3: vitória esperada × real em pares aleatórios (erro de calibração, 10 faixas): índice ≤ 5 p.p. e
       menor que o do poder efetivo (cada um com a escala logística ajustada numa metade dos pares e
       medida na outra);
- MM4: deck "novo" nunca casa com deck a 100%;
- MM5: economia: por construção (o PvP divide o limite diário de recompensa cheia com o PvE);
- MM6: custo do índice por deck ≤ 1 s.

    python -B tools/pvp_sim.py                 # só imprime
    python -B tools/pvp_sim.py --rev 1         # grava .atena/evidence/PVP-r1.{md,json}
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import random
import statistics
import sys
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86.power import effective_power  # noqa: E402
from dota86.strength import expected_win, strength_index  # noqa: E402
from pve_sim import new_collection  # noqa: E402

MIX = (("novo", 0.15), ("colecao", 0.20), ("time", 0.65))
MATCH_REPEATS = 100          # partidas por par casado (MM1)
PAIR_REPEATS = 20            # partidas por par aleatório (MM3)
NEIGHBOURS = 3
BAND = (0.35, 0.65)
INDEX_BAND = 1.5             # triagem pelo índice (SPEC-DOTA86-008 §3)
MAX_CANDIDATES = 30          # candidatos testados por lista (os mais próximos pelo índice)
MATCHUP_SEEDS = 20           # partidas do teste de confronto (seeds fixas, diferentes das do resultado real)
MATCHUP_SEED_BASE = 5_000_000
LIST_SIZE = 3


# --- população ----------------------------------------------------------------

def degrade(cat, lu, p: float, rng):
    lu = copy.deepcopy(lu)

    def low(req):
        steps = max(0, min(3, round((1 - p) * 3 + rng.gauss(0, 0.5))))
        return R.RARITIES[max(0, R.RARITIES.index(req) - steps)]

    lu.team_rarity = low(cat.teams[lu.team_id].required_rarity)
    for s in lu.slots:
        s.pro_rarity = low(cat.pros[s.pro_id].required_rarity)
        s.hero_rarity = low(cat.heroes[s.hero_id].required_rarity)
        s.pro_level = max(1, min(R.MAX_LEVEL, round(1 + 19 * p + rng.gauss(0, 1.5))))
        for inst in s.items + s.starting:
            inst.rarity = low(cat.items[inst.item_id].required_rarity)
            inst.max_durability = inst.durability = R.RARITY_DURABILITY[inst.rarity]   # meio da faixa (PLAN-017)
    return lu


def make_deck(cat, rng) -> dict:
    kind = rng.choices([k for k, _ in MIX], [w for _, w in MIX])[0]
    tactic = rng.choice(sorted(R.TACTICS))
    if kind == "novo":
        lu, p = pve.collection_deck(cat, [tuple(c) for c in new_collection(cat, rng)], tactic), 0.0
    elif kind == "colecao":
        extra = rng.randint(3, 80)
        lu, p = pve.collection_deck(cat, [tuple(c) for c in new_collection(cat, rng, extra)], tactic), extra / 80
    else:
        p = rng.random()
        team = rng.choice(sorted(cat.bot_teams()))
        lu = degrade(cat, smart_lineup(cat, team, rng, level=1,
                                       tactic=None if rng.random() < 0.5 else tactic), p, rng)
    return {"kind": kind, "p": round(p, 3), "lineup": lu, "full": kind == "time" and p >= 0.95}


# --- modelos de vitória esperada ----------------------------------------------

def pred_index(a, b, scale):
    return expected_win(a["index"], b["index"], scale)


def pred_power(a, b, scale):
    z = max(-60.0, min(60.0, math.log(a["power"] / b["power"]) / scale))
    return 1.0 / (1.0 + math.exp(-z))


def fit_scale(pairs, pred, grid):
    """Escala logística por máxima verossimilhança (busca em grade)."""
    def nll(s):
        tot = 0.0
        for a, b, w, n in pairs:
            q = min(max(pred(a, b, s), 1e-6), 1 - 1e-6)
            tot -= w * math.log(q) + (n - w) * math.log(1 - q)
        return tot
    return min(grid, key=nll)


def calibration_error(pairs, pred, scale, bins=10):
    groups = defaultdict(list)
    for a, b, w, n in pairs:
        q = pred(a, b, scale)
        groups[min(bins - 1, int(q * bins))].append((q, w / n))
    total = sum(len(g) for g in groups.values())
    return sum(len(g) / total * abs(statistics.mean(x for x, _ in g) - statistics.mean(y for _, y in g))
               for g in groups.values())


def play_rate(cat, a, b, n, rng):
    return sum(play_match(cat, a["lineup"], b["lineup"], seed=rng.randrange(1 << 31)).winner == "A"
               for _ in range(n))


def matched_rates(cat, decks, key, rng):
    """Cada deck desafia um dos 3 vizinhos mais próximos pela métrica `key`."""
    out = []
    order = sorted(range(len(decks)), key=lambda i: decks[i][key])
    pos = {i: k for k, i in enumerate(order)}
    for i, d in enumerate(decks):
        k = pos[i]
        near = [order[j] for j in range(max(0, k - NEIGHBOURS), min(len(order), k + NEIGHBOURS + 1)) if j != k]
        near = sorted(near, key=lambda j: abs(decks[j][key] - d[key]))[:NEIGHBOURS]
        opp = decks[rng.choice(near)]
        w = play_rate(cat, d, opp, MATCH_REPEATS, rng)
        out.append((d, opp, w / MATCH_REPEATS))
    return out


VARIANTS = ((20, 0.35, 0.65), (40, 0.35, 0.65), (40, 0.40, 0.60), (80, 0.35, 0.65), (80, 0.40, 0.60))  # (partidas do teste, faixa aceita)


def matchup_wins(cat, a, b, n=max(v[0] for v in VARIANTS)):
    """Teste do confronto (opção A, aprovada em 2026-11-30): seeds fixas, deck A desafia B. Lista de vitórias."""
    return [play_match(cat, a["lineup"], b["lineup"], seed=MATCHUP_SEED_BASE + k).winner == "A" for k in range(n)]


def matched_by_matchup(cat, decks, rng):
    """Triagem pelo índice (±1,5, até 30 mais próximos) → teste do confronto → só os da faixa → sorteia um da
    lista de até 3 → resultado real com 100 partidas de seeds novas. Sem candidato: a lista seria de bots.
    Mede as variantes de VARIANTS com o mesmo teste (as variantes menores usam as primeiras partidas do teste)."""
    out = {v: {"rows": [], "fill": defaultdict(int)} for v in VARIANTS}
    tested, secs = [], []
    for i, d in enumerate(decks):
        band = [j for j, o in enumerate(decks) if j != i and abs(o["index"] - d["index"]) <= INDEX_BAND]
        band = sorted(band, key=lambda j: abs(decks[j]["index"] - d["index"]))[:MAX_CANDIDATES]
        t = time.perf_counter()
        wins = {j: matchup_wins(cat, d, decks[j]) for j in band}
        secs.append(time.perf_counter() - t)
        tested.append(len(band))
        for v in VARIANTS:
            n, lo, hi = v
            ok = [j for j in band if lo <= sum(wins[j][:n]) / n <= hi]
            listed = ok if len(ok) <= LIST_SIZE else rng.sample(ok, LIST_SIZE)
            out[v]["fill"][len(listed)] += 1
            if listed:
                opp = decks[rng.choice(listed)]
                out[v]["rows"].append((d, opp, play_rate(cat, d, opp, MATCH_REPEATS, rng) / MATCH_REPEATS))
    n = len(decks)
    res = {}
    for v, o in out.items():
        f = o["fill"]
        res[v] = {"summary": summarize_matched(o["rows"]) if o["rows"] else None,
                  "lists": {"cheia": round(f[3] / n, 3), "parcial": round((f[1] + f[2]) / n, 3),
                            "bots": round(f[0] / n, 3)}}
    # custo por lista: 80 partidas por candidato; as variantes de 20 e 40 custam 1/4 e 1/2
    cost = {"candidatos testados (média)": round(statistics.mean(tested), 1),
            "segundos por lista com 80 partidas (média / máx)": [round(statistics.mean(secs), 3), round(max(secs), 3)]}
    return res, cost


def vlabel(v):
    return f"{v[0]} partidas, {round(v[1] * 100)}–{round(v[2] * 100)}%"


def summarize_matched(rows):
    rates = [r for _, _, r in rows]
    inside = sum(BAND[0] <= r <= BAND[1] for r in rates) / len(rates)
    novo_full = sum((a["kind"] == "novo" and b["full"]) or (b["kind"] == "novo" and a["full"]) for a, b, _ in rows)
    return {"inside_band": round(inside, 3), "median_abs_from_50": round(statistics.median(abs(r - 0.5) for r in rates), 3),
            "worst": [round(min(rates), 2), round(max(rates), 2)], "novo_vs_full": novo_full}


# --- relatório ----------------------------------------------------------------

def run(n_decks: int, n_pairs: int, seed: int) -> dict:
    cat = load_catalog()
    rng = random.Random(seed)
    t0 = time.perf_counter()
    decks = [make_deck(cat, rng) for _ in range(n_decks)]
    t1 = time.perf_counter()
    for d in decks:
        d["index"] = strength_index(cat, d["lineup"])
        d["power"] = effective_power(cat, d["lineup"])
    t2 = time.perf_counter()
    index_cost = (t2 - t1) / n_decks

    # repetibilidade: o mesmo deck com outro conjunto de seeds
    sample = decks[:100]
    rep = statistics.mean(abs(strength_index(cat, d["lineup"], seed_base=1_234_000) - d["index"]) for d in sample)

    # MM3: pares aleatórios, metade ajusta a escala e metade mede
    pairs = []
    for _ in range(n_pairs):
        a, b = rng.sample(decks, 2)
        pairs.append((a, b, play_rate(cat, a, b, PAIR_REPEATS, rng), PAIR_REPEATS))
    fit, ev = pairs[: n_pairs // 2], pairs[n_pairs // 2:]
    s_index = fit_scale(fit, pred_index, [x / 100 for x in range(2, 600, 2)])
    s_power = fit_scale(fit, pred_power, [x / 10000 for x in range(5, 4000, 5)])
    ece_index = calibration_error(ev, pred_index, s_index)
    ece_power = calibration_error(ev, pred_power, s_power)

    # resíduo por tática (índice): real − esperado, pelo deck A
    by_tactic = defaultdict(list)
    for a, b, w, n in ev:
        by_tactic[a["lineup"].tactic].append(w / n - pred_index(a, b, s_index))
    tactic_bias = {t: round(statistics.mean(v), 3) for t, v in sorted(by_tactic.items())}

    # MM1 e MM4: casamento pelo confronto simulado (opção A); índice e poder só como comparação
    variants, cost = matched_by_matchup(cat, decks, rng)
    m_index = summarize_matched(matched_rates(cat, decks, "index", rng))
    m_power = summarize_matched(matched_rates(cat, decks, "power", rng))
    # base pequena (beta): mesma regra só entre os 150 primeiros decks
    n_small = min(150, n_decks)
    variants_small, cost_small = matched_by_matchup(cat, decks[:n_small], rng)
    best = max(VARIANTS, key=lambda v: (variants[v]["summary"] or {}).get("inside_band", 0))
    m_matchup = variants[best]["summary"]

    # MM2: replay reproduzível
    replay_ok = 0
    for _ in range(200):
        a, b = rng.sample(decks, 2)
        s = rng.randrange(1 << 31)
        r1 = play_match(cat, a["lineup"], b["lineup"], seed=s)
        r2 = play_match(cat, copy.deepcopy(a["lineup"]), copy.deepcopy(b["lineup"]), seed=s)
        replay_ok += r1.log == r2.log and r1.winner == r2.winner
    replay = replay_ok / 200

    by_kind = defaultdict(list)
    for d in decks:
        by_kind[d["kind"]].append(d["index"])
    dist = {k: [round(min(v), 1), round(statistics.median(v), 1), round(max(v), 1), len(v)] for k, v in sorted(by_kind.items())}
    corr = statistics.correlation([d["index"] for d in decks], [d["power"] for d in decks])

    crit = {
        "MM1": {"metric": "pares casados com vitória real do desafiante em 35–65% (confronto simulado; comparação: só índice / poder efetivo)",
                "value": [m_matchup["inside_band"], m_index["inside_band"], m_power["inside_band"]],
                "target": f">= 0.90 (melhor variante: {vlabel(best)})", "pass": m_matchup["inside_band"] >= 0.90},
        "MM2": {"metric": "replays idênticos pela seed", "value": replay, "target": "1.0", "pass": replay == 1.0},
        "MM3": {"metric": "erro de calibração da vitória esperada (índice / poder efetivo)",
                "value": [round(ece_index, 3), round(ece_power, 3)], "target": "índice <= 0.05 e < poder",
                "pass": ece_index <= 0.05 and ece_index < ece_power},
        "MM4": {"metric": "deck novo casado com deck a 100% (confronto simulado)", "value": m_matchup["novo_vs_full"],
                "target": "0", "pass": m_matchup["novo_vs_full"] == 0},
        "MM5": {"metric": "economia (E2–E5)", "value": "por construção", "target": "limite diário compartilhado",
                "pass": True},
        "MM6": {"metric": "segundos por índice", "value": round(index_cost, 3), "target": "<= 1.0",
                "pass": index_cost <= 1.0},
    }
    return {"date": date.today().isoformat(), "seed": seed, "decks": n_decks, "pairs": n_pairs,
            "criteria": crit, "scale": {"index": s_index, "power": s_power},
            "matched": {"matchup": m_matchup, "index": m_index, "power": m_power},
            "variants": {str(n_decks): {vlabel(v): r for v, r in variants.items()},
                         str(n_small): {vlabel(v): r for v, r in variants_small.items()}},
            "matchup_cost": {str(n_decks): cost, str(n_small): cost_small}, "best_variant": vlabel(best), "tactic_bias": tactic_bias,
            "repeatability_abs": round(rep, 2), "index_by_kind": dist, "corr_index_power": round(corr, 3),
            "seconds": {"population": round(t1 - t0, 1), "indexes": round(t2 - t1, 1),
                        "total": round(time.perf_counter() - t0, 1)}}


def to_md(rep, rev):
    L = [f"# PvP — medição do matchmaking r{rev}", "",
         f"Data: {rep['date']} · decks: {rep['decks']} · pares aleatórios: {rep['pairs']} · seed: {rep['seed']}",
         "Gerado por `python -B tools/pvp_sim.py` (SPEC-DOTA86-008, M2.0).", "",
         "| Critério | Métrica | Valor | Alvo | Resultado |", "|---|---|---|---|---|"]
    for k, c in rep["criteria"].items():
        L.append(f"| {k} | {c['metric']} | {c['value']} | {c['target']} | {'PASS' if c['pass'] else 'FALHA'} |")
    mi, mp, mm = rep["matched"]["index"], rep["matched"]["power"], rep["matched"]["matchup"]
    L += ["", "## Casamento", "",
          "| Métrica de casamento | Pares em 35–65% | Mediana de |vitória − 50%| | Pior par (min / max) | Novo × deck a 100% |",
          "|---|---|---|---|---|",
          f"| **Confronto simulado** ({rep['best_variant']}) | {mm['inside_band']:.0%} | {mm['median_abs_from_50']:.0%} | {mm['worst']} | {mm['novo_vs_full']} |",
          f"| Índice de força (3 vizinhos) | {mi['inside_band']:.0%} | {mi['median_abs_from_50']:.0%} | {mi['worst']} | {mi['novo_vs_full']} |",
          f"| Poder efetivo | {mp['inside_band']:.0%} | {mp['median_abs_from_50']:.0%} | {mp['worst']} | {mp['novo_vs_full']} |",
          "", "## Variantes do confronto simulado", "",
          f"Triagem pelo índice ±{INDEX_BAND} (até {MAX_CANDIDATES} mais próximos); teste com seeds fixas; resultado real com {MATCH_REPEATS} partidas de seeds novas.", "",
          "| Base | Variante | Pares em 35–65% | Pior par | Lista cheia | Lista parcial | Só bots |",
          "|---|---|---|---|---|---|---|"] + [
          f"| {base} decks | {lab} | " + (f"{r['summary']['inside_band']:.0%} | {r['summary']['worst']}" if r["summary"] else "— | —")
          + f" | {r['lists']['cheia']:.0%} | {r['lists']['parcial']:.0%} | {r['lists']['bots']:.0%} |"
          for base, vs in rep["variants"].items() for lab, r in vs.items()] + [
          "", "Custo do teste: " + " · ".join(f"{b} decks: {c}" for b, c in rep["matchup_cost"].items()),
          "", "## Índice", "",
          f"- Escala logística ajustada: índice {rep['scale']['index']} · poder (log da razão) {rep['scale']['power']}",
          f"- Repetibilidade (mesmo deck, outras seeds): diferença média de {rep['repeatability_abs']} etapa",
          f"- Correlação índice × poder efetivo: {rep['corr_index_power']}",
          "- Viés por tática do deck A (vitória real − esperada pelo índice): " +
          ", ".join(f"{t} {v:+.1%}" for t, v in rep["tactic_bias"].items()), "",
          "| Tipo de deck | Índice mín | Mediana | Máx | Decks |", "|---|---|---|---|---|"]
    for k, (lo, med, hi, n) in rep["index_by_kind"].items():
        L.append(f"| {k} | {lo} | {med} | {hi} | {n} |")
    s = rep["seconds"]
    L += ["", f"Tempo: população {s['population']} s · índices {s['indexes']} s · total {s['total']} s."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--decks", type=int, default=600)
    ap.add_argument("--pairs", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--rev", type=int)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    rep = run(a.decks, a.pairs, a.seed)
    md = to_md(rep, a.rev or 0)
    print(md)
    if a.rev:
        ev = ROOT / ".atena" / "evidence"
        (ev / f"PVP-r{a.rev}.md").write_text(md, encoding="utf-8")
        (ev / f"PVP-r{a.rev}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
