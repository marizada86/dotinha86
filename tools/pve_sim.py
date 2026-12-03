"""Simulador e calibração do circuito PvE (SPEC-DOTA86-005, M1.3).

Calibração (`--calibrate`): para cada etapa, gera candidatos da BotSpec com seeds diferentes e
escolhe, circuito a circuito, a sequência de bots que deixa a taxa de vitória do deck de referência
mais perto dos alvos (programação dinâmica; até 4 p.p. de desvio é folga), com poder efetivo ≥ 2%
acima da etapa anterior e time diferente da etapa anterior. `--apply` grava data/seed/pve_bots.json.

Critérios (relatório):
- P1: poder efetivo dos bots cresce em toda etapa dentro do circuito (≥ +2%) e a mediana de poder
      cresce de um circuito para o outro;
- P2: jogador novo (baús iniciais, "Preencher com a coleção", tática Equilibrada) fecha o Circuito
      Amador em mediana ≤ 8 partidas e P90 ≤ 12, mesmo sem reparar nada (≈ 3 min de montagem +
      ~1 min por partida < 15 min);
- P3: em toda etapa, o deck de referência do circuito vence a ±10 p.p. do alvo; e o jogador novo
      vence ≤ 35% no fim do Regional (a escada pede progressão);
- P4: recompensas únicas do circuito inteiro (Pontos + baús em Pontos) ≤ 10% dos Pontos de 90 dias.

    python -B tools/pve_sim.py                          # relatório com os bots gravados
    python -B tools/pve_sim.py --calibrate              # só mostra a calibração
    python -B tools/pve_sim.py --calibrate --apply      # grava data/seed/pve_bots.json
    python -B tools/pve_sim.py --search 11-15 --jobs 6  # nível e itens, quando a semente não basta
    python -B tools/pve_sim.py --rev 1                  # grava .atena/evidence/PVE-r1.{md,json}
"""
from __future__ import annotations

import argparse
import copy
import json
import random
import statistics
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import chests, collector, pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86 import durability as D  # noqa: E402
from dota86.durability import consume_after_match  # noqa: E402
from dota86.power import effective_power  # noqa: E402

DECK_MINUTES = 3.0           # montar o deck pela 1ª vez (estimativa; o M1.4 mede de verdade)
MINUTES_PER_MATCH = 1.0      # replay de 20–40 s + leitura do resultado
MAX_MATCHES = 40
CANDIDATES = 80              # candidatos por etapa na calibração
REF_DECKS = 300              # decks de referência por circuito (a variedade de decks pesa mais que repetir)
REF_REPEATS = 1              # partidas por deck de referência
SEED_BASE = 86_000           # seeds dos candidatos da etapa n: SEED_BASE + 100n + k
TOLERANCE = 0.10
REPORT_DECKS = 300           # decks por referência na conferência do relatório (P3)
DAY3_CHESTS = 15             # baús abertos até o fim do 3º dia (1 do circuito + grátis + comprados; pve_wall.py)
CLOSE = 0.04                 # calibração: folga de desvio do alvo


# --- decks de referência ------------------------------------------------------

_DUR_RNG = random.Random(8617)   # sorteio do máximo à parte: não mexe na sequência principal (PLAN-DOTA86-017)


def new_collection(cat, rng, extra_chests: int = 0) -> list[list]:
    """Jogador novo como na API (PLAN-DOTA86-013: pacote inicial aleatório, baú grátis e as dicas do
    colecionador com o kit do dia 1) + baús aleatórios. [tipo, id, raridade, durabilidade, máxima]; o máximo dos
    baús extras é sorteado (PLAN-DOTA86-017)."""
    cards, _ = collector.new_player_day_one(cat, rng)
    extra = [c for _ in range(extra_chests) for c in chests.random_cards(cat, rng, E.CHEST_CARDS)]
    return [list(c) for c in cards] + [[k, i, r, *([D.roll_max(r, _DUR_RNG)] * 2 if k == "item" else [None, None])]
                                         for k, i, r in extra]


def fillable_deck(cat, rng, extra_chests: int = 0):
    """Deck da coleção nova. Coleção que não cobre as 5 posições é sorteada de novo: a medição vale para quem
    consegue montar deck (a fração que não consegue está na evidência PVE-r8)."""
    for _ in range(100):
        try:
            return pve.collection_deck(cat, [tuple(c) for c in new_collection(cat, rng, extra_chests)])
        except ValueError:
            continue
    raise SystemExit("nenhuma coleção nova monta as 5 posições")


def capped(cat, lu, cap: str):
    """Cópia do lineup com cada carta na menor raridade entre `cap` e o requisito dela."""
    lu = copy.deepcopy(lu)
    c = R.RARITIES.index(cap)

    def low(req):
        return R.RARITIES[min(R.RARITIES.index(req), c)]

    lu.team_rarity = low(cat.teams[lu.team_id].required_rarity) if lu.team_id else cap
    for s in lu.slots:
        s.pro_rarity = low(cat.pros[s.pro_id].required_rarity)
        s.hero_rarity = low(cat.heroes[s.hero_id].required_rarity)
        for inst in s.items + s.starting:
            inst.rarity = low(cat.items[inst.item_id].required_rarity)
            inst.max_durability = inst.durability = R.RARITY_DURABILITY[inst.rarity]   # meio da faixa (PLAN-017)
    return lu


def reference(cat, name: str, rng):
    if name == "novo":
        return fillable_deck(cat, rng)
    if name == "dia3":
        return fillable_deck(cat, rng, DAY3_CHESTS)
    team = rng.choice(sorted(cat.bot_teams()))
    if name == "comum_nv1":
        return capped(cat, smart_lineup(cat, team, rng, level=1), "common")
    if name == "raro_nv10":
        return capped(cat, smart_lineup(cat, team, rng, level=10), "rare")
    if name == "cheio_nv20":
        return smart_lineup(cat, team, rng, level=20)
    raise KeyError(name)


REF_LABEL = {"novo": "jogador novo", "dia3": "deck do 3º dia", "comum_nv1": "deck pronto Comum nv1",
             "raro_nv10": "deck pronto até Rara nv10", "cheio_nv20": "deck a 100% nv20"}


def ref_pool(cat, name: str, seed: int, n: int = REF_DECKS) -> list:
    rng = random.Random(seed)
    return [reference(cat, name, rng) for _ in range(n)]


def win_rate(cat, refs, bot, seed: int) -> float:
    rng = random.Random(seed)            # mesmas seeds de partida para todos os candidatos
    wins = n = 0
    for lu in refs:
        for _ in range(REF_REPEATS):
            wins += play_match(cat, lu, bot, seed=rng.randrange(1 << 31)).winner == "A"
            n += 1
    return wins / n


# --- calibração ---------------------------------------------------------------

CANDIDATES_N = CANDIDATES      # `--candidates` troca (R4: etapa difícil de achar com 80)


_WORKER_CAT = None


def _candidate(n: int, refs: list, team, match_seed: int, k: int) -> tuple:
    """Um candidato: (seed, poder, time, vitória). Roda no processo principal ou num trabalhador (`--jobs`)."""
    global _WORKER_CAT
    _WORKER_CAT = _WORKER_CAT or load_catalog()
    s = SEED_BASE + 100 * n + k
    bot = pve.build_bot(_WORKER_CAT, n, s)
    return s, effective_power(_WORKER_CAT, bot), team, win_rate(_WORKER_CAT, refs, bot, match_seed)


def calibrate(cat, seed: int, jobs: int = 1) -> list[dict]:
    """Por circuito: avalia todos os candidatos e escolhe a sequência de bots (programação dinâmica)
    que minimiza o desvio dos alvos, com poder ≥ +2% a cada etapa e time diferente da etapa anterior."""
    rows, pools = [], {}
    median_floor = 0.0                        # P1: a mediana de poder cresce de um circuito para o outro
    workers = ProcessPoolExecutor(jobs) if jobs > 1 else None
    for c in pve.CIRCUITS:
        first = next(n for n in range(1, pve.STAGE_COUNT + 1) if pve.stage_info(n)[0] is c)
        cands = []                                  # por etapa: [(seed, poder, time, vitória)]
        for idx, spec in enumerate(c.stages):
            n = first + idx
            name = pve.stage_reference(n)
            if name not in pools:
                pools[name] = ref_pool(cat, name, seed + (c.id if name == c.reference else 50))
            refs = pools[name]
            one = partial(_candidate, n, refs, spec.team, seed + n)
            row = list(workers.map(one, range(CANDIDATES_N), chunksize=8) if workers
                       else map(one, range(CANDIDATES_N)))
            cands.append(row)
            print(f"etapa {n:2d}: {len(row)} candidatos avaliados", file=sys.stderr)

        def cost(idx, cand):
            gap = abs(cand[3] - c.stages[idx].target)
            return max(0.0, gap - CLOSE) * 100 + gap      # fora da folga pesa muito; dentro, desempata

        middle = len(c.stages) // 2               # com poder crescente no circuito, a etapa do meio é a mediana

        def fits(idx, cd):
            return idx != middle or cd[1] > median_floor

        def solve(strict: bool):
            best = [{j: (cost(0, cd), None) for j, cd in enumerate(cands[0]) if fits(0, cd)}]
            for idx in range(1, len(cands)):
                layer = {}
                for j, cd in enumerate(cands[idx]):
                    if not fits(idx, cd):
                        continue
                    opts = [(tot + cost(idx, cd), i) for i, (tot, _) in best[-1].items()
                            if cd[1] >= cands[idx - 1][i][1] * (1 + pve.STAGE_MIN_STEP)
                            and not (strict and cd[2] and cd[2] == cands[idx - 1][i][2])]
                    if opts:
                        layer[j] = min(opts)
                if not layer:
                    return None
                best.append(layer)
            j = min(best[-1], key=lambda k: best[-1][k][0])
            path = [j]
            for idx in range(len(best) - 1, 0, -1):
                j = best[idx][j][1]
                path.append(j)
            return path[::-1]

        path = solve(True) or solve(False)
        if path is None:
            raise SystemExit(f"{c.name}: nenhuma sequência com poder crescente; ajuste as BotSpecs")
        median_floor = statistics.median(cands[idx][j][1] for idx, j in enumerate(path))
        for idx, j in enumerate(path):
            s, pw, team, wr = cands[idx][j]
            spec = c.stages[idx]
            rows.append({"stage": first + idx, "spec": spec.key(), "seed": s, "power": round(pw, 1),
                         "target": spec.target, "win_rate": round(wr, 3)})
            print(f"etapa {first + idx:2d} {c.name} {idx + 1}/{len(c.stages)}: seed {s} poder {pw:.1f} "
                  f"vitória da referência {wr:.0%} (alvo {spec.target:.0%})", file=sys.stderr)
    if workers:
        workers.shutdown()
    return rows


# --- busca de nível e itens (E5-3: quando a semente não basta) -----------------

SEARCH_LEVELS = (1, 3, 6, 9, 12, 15, 18, 20)
SEARCH_COMPLETE = (0, 1, 2, 3, 4, 5, 6)
SEARCH_INITIAL = (0, 2, 4)
SEARCH_SEEDS = 3


def _variant(seed: int, job: tuple) -> tuple:
    """(etapa, nível, completos, iniciais, k) → (job, poder, vitória). Mesmas seeds e referência da calibração."""
    global _WORKER_CAT
    _WORKER_CAT = _WORKER_CAT or load_catalog()
    cat = _WORKER_CAT
    n, level, complete, initial, k = job
    c, _, spec = pve.stage_info(n)
    name = pve.stage_reference(n)
    key = (name, seed + (c.id if name == c.reference else 50))
    if key not in _POOLS:
        _POOLS[key] = ref_pool(cat, *key)
    bot = pve._team_bot(cat, random.Random(SEED_BASE + 100 * n + k),
                        replace(spec, level=level, complete=complete, initial=initial))
    return job, effective_power(cat, bot), win_rate(cat, _POOLS[key], bot, seed + n)


_POOLS: dict = {}


def search(stages: list[int], seed: int, jobs: int = 1, levels=SEARCH_LEVELS) -> None:
    """Para cada etapa de time, mostra as configurações que chegam mais perto do alvo. Não grava nada: o dono escolhe,
    muda as BotSpecs em engine/dota86/pve.py e roda `--calibrate`. Olhe o poder: ele cresce dentro do circuito (P1)."""
    workers = ProcessPoolExecutor(jobs) if jobs > 1 else None
    for n in stages:
        spec = pve.stage_info(n)[2]
        if spec.style != pve.T:
            print(f"etapa {n}: bot sem time, fora da busca")
            continue
        grid = [(n, l, c, i, k) for l in levels for c in SEARCH_COMPLETE for i in SEARCH_INITIAL for k in range(SEARCH_SEEDS)]
        one = partial(_variant, seed)
        rows = list(workers.map(one, grid, chunksize=8) if workers else map(one, grid))
        near = [r for r in rows if abs(r[2] - spec.target) <= CLOSE]
        print(f"etapa {n} · alvo {spec.target:.0%} · hoje nível {spec.level}, {spec.initial} iniciais, "
              f"{spec.complete} completos · {len(near)} variações a até {CLOSE:.0%}")
        near.sort(key=lambda r: r[1])
        shown = [near[int(q * (len(near) - 1))] for q in (0, 0.25, 0.5, 0.75, 1)] if near else             sorted(rows, key=lambda r: abs(r[2] - spec.target))[:3]
        for job, power, wr in dict.fromkeys(shown):
            print(f"    nível {job[1]:2d} · iniciais {job[3]} · completos {job[2]} · poder {power:7.1f} · vitória {wr:.0%}")
    if workers:
        workers.shutdown()


# --- relatório ----------------------------------------------------------------

def run_new_player(cat, seed: int, last_stage: int, repair: bool, no_wear: tuple) -> dict:
    """Joga em ordem até vencer `last_stage` (ou MAX_MATCHES). Deck fixo.

    repair=False: nunca repara (pior caso). repair=True: depois de cada partida, gasta os Fragmentos
    ganhos (vitórias + 1ª vitória da etapa) reparando o que der, do item mais gasto ao menos.
    no_wear: circuitos que não gastam durabilidade.
    """
    rng = random.Random(seed)
    lu = fillable_deck(cat, rng)
    stage, matches, frags, tries = 1, 0, 0, {}
    while stage <= last_stage and matches < MAX_MATCHES:
        res = play_match(cat, lu, pve.stage_bot(cat, stage), seed=rng.randrange(1 << 31))
        if pve.stage_info(stage)[0].id not in no_wear:
            consume_after_match(lu, res.bought["A"])
        matches += 1
        t = tries.setdefault(stage, [0, 0])
        t[0] += 1
        if res.winner == "A":
            t[1] += 1
            frags += E.FRAGMENTS_WIN + E.PVE_FIRST_CLEAR[pve.stage_info(stage)[0].id][1]
            stage += 1
        if repair:
            worn = sorted((i for s in lu.slots for i in s.items + s.starting), key=lambda i: i.durability)
            for i in worn:
                while i.durability < i.max_durability and frags >= E.REPAIR_FRAGMENTS_PER_POINT:
                    frags -= E.REPAIR_FRAGMENTS_PER_POINT
                    i.durability += 1
    return {"matches": matches, "cleared": stage > last_stage, "tries": tries}


def pct(xs, q):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(q * len(xs)))]


def _tries(runs) -> dict:
    agg = {}
    for r in runs:
        for st, (t, w) in r["tries"].items():
            a = agg.setdefault(st, [0, 0])
            a[0] += t
            a[1] += w
    return {st: {"partidas": t, "vitorias": w, "taxa": round(w / t, 3)} for st, (t, w) in sorted(agg.items())}


def report(cat, a) -> dict:
    ladder = [pve.bot_summary(cat, n) for n in range(1, pve.STAGE_COUNT + 1)]
    steps = [ladder[i]["power"] / ladder[i - 1]["power"] - 1 for i in range(1, len(ladder))
             if ladder[i]["index"] > 1]
    medians = [statistics.median(s["power"] for s in ladder if s["circuit"] == c.id) for c in pve.CIRCUITS]
    p1 = min(steps) >= pve.STAGE_MIN_STEP - 0.001 and all(b > a for a, b in zip(medians, medians[1:]))

    c1_last = len(pve.CIRCUITS[0].stages)
    reg_last = sum(len(c.stages) for c in pve.CIRCUITS[:3])       # fim da Qualificatória Regional (3º degrau)
    paths = {}
    policies = (("regra atual, sem reparo", False, R.PVE_NO_WEAR_CIRCUITS),
                ("D13 puro, sem reparo", False, ()),
                ("D13 puro, reparo com os Fragmentos ganhos", True, ()))
    for label, rep, nw in policies:
        runs = [run_new_player(cat, a.seed * 1000 + i, c1_last, rep, nw) for i in range(a.players)]
        ms = [r["matches"] for r in runs]
        paths[label] = {"mediana": statistics.median(ms), "p90": pct(ms, 0.9),
                        "fecharam": round(sum(r["cleared"] for r in runs) / len(runs), 3), "tries": _tries(runs)}
    worst = paths["regra atual, sem reparo"]
    p2 = worst["mediana"] <= 8 and worst["p90"] <= 12 and worst["fecharam"] >= 0.95

    # taxa de vitória de cada referência em cada etapa (pools independentes dos da calibração)
    names = list(dict.fromkeys(pve.stage_reference(n) for n in range(1, pve.STAGE_COUNT + 1)))
    # amostra de conferência independente da calibração, maior e com seed fixa por referência
    pools = {nm: ref_pool(cat, nm, a.seed + 500 + list(REF_LABEL).index(nm), REPORT_DECKS) for nm in names}
    table = {nm: [round(win_rate(cat, pools[nm], pve.stage_bot(cat, n), a.seed + 900 + n), 3)
                  for n in range(1, pve.STAGE_COUNT + 1)] for nm in names}
    gaps = [abs(table[pve.stage_reference(n)][n - 1] - pve.stage_info(n)[2].target)
            for n in range(1, pve.STAGE_COUNT + 1)]
    p3 = max(gaps) <= TOLERANCE and table["novo"][reg_last - 1] <= 0.35

    one_pts = sum(E.PVE_FIRST_CLEAR[c.id][0] * len(c.stages) for c in pve.CIRCUITS)
    one_frag = sum(E.PVE_FIRST_CLEAR[c.id][1] * len(c.stages) + E.PVE_CIRCUIT_CLEAR[c.id][1] for c in pve.CIRCUITS)
    one_chests = sum(E.PVE_CIRCUIT_CLEAR[c.id][0] for c in pve.CIRCUITS)
    pts_90 = 90 * E.DAILY_FULL_REWARD_MATCHES * (E.POINTS_WIN + E.POINTS_LOSS) / 2   # 50% de vitória
    share = (one_pts + one_chests * E.CHEST_PRICE) / pts_90
    p4 = share <= 0.10

    crit = [
        ("P1", "menor degrau de poder dentro do circuito / medianas por circuito",
         [round(min(steps), 3), [round(m) for m in medians]], f">= {pve.STAGE_MIN_STEP} / crescentes", p1),
        ("P2", "jogador novo sem reparo: partidas p/ fechar o Amador (mediana / P90 / fecharam)",
         [worst["mediana"], worst["p90"], worst["fecharam"]], "<= 8 / <= 12 / >= 95%", p2),
        ("P3", "maior desvio do alvo (referência do circuito) / novo no fim do Regional",
         [round(max(gaps), 3), table["novo"][reg_last - 1]], f"<= {TOLERANCE} / <= 35%", p3),
        ("P4", "recompensas únicas (Pontos + baús em Pontos) / Pontos de 90 dias", round(share, 3), "<= 10%", p4),
    ]
    return {"date": date.today().isoformat(), "rev": a.rev, "players": a.players, "seed": a.seed,
            "criteria": [{"id": c[0], "metric": c[1], "value": c[2], "target": c[3], "pass": c[4]} for c in crit],
            "ladder": ladder, "win_rates": table, "new_player": paths,
            "one_time": {"points": one_pts, "fragments": one_frag, "chests": one_chests}}


def render(o) -> str:
    L = [f"# Circuito PvE — simulação r{o['rev']}" if o["rev"] else "# Circuito PvE — simulação", "",
         f"Data: {o['date']} · jogadores novos: {o['players']} por política · seed: {o['seed']} · "
         f"{REPORT_DECKS} partidas por etapa e referência (calibração: {REF_DECKS * REF_REPEATS})",
         "Gerado por `python -B tools/pve_sim.py`. Bots de `data/seed/pve_bots.json` (calibração).", "",
         "| Critério | Métrica | Valor | Alvo | Resultado |", "|---|---|---|---|---|"]
    for c in o["criteria"]:
        L.append(f"| {c['id']} | {c['metric']} | {c['value']} | {c['target']} | {'PASS' if c['pass'] else 'FAIL'} |")
    L += ["", "## Jogador novo no Circuito Amador", "",
          f"Tempo estimado = {DECK_MINUTES:.0f} min de montagem + {MINUTES_PER_MATCH:.0f} min por partida.", "",
          "| Política | Partidas (mediana) | P90 | Fecharam | Tempo mediano | Tempo P90 |", "|---|---|---|---|---|---|"]
    for label, p in o["new_player"].items():
        L.append(f"| {label} | {p['mediana']} | {p['p90']} | {p['fecharam']:.0%} | "
                 f"{DECK_MINUTES + p['mediana'] * MINUTES_PER_MATCH:.0f} min | "
                 f"{DECK_MINUTES + p['p90'] * MINUTES_PER_MATCH:.0f} min |")
    L += ["", f"Regra atual: circuitos sem desgaste = {list(R.PVE_NO_WEAR_CIRCUITS) or 'nenhum (D13 puro)'}.", "",
          "Vitórias por etapa (regra atual, sem reparo):", "", "| Etapa | Partidas | Vitórias | Taxa |", "|---|---|---|---|"]
    for st, t in o["new_player"]["regra atual, sem reparo"]["tries"].items():
        L.append(f"| {st} | {t['partidas']} | {t['vitorias']} | {t['taxa']:.0%} |")
    wr = o["win_rates"]
    names = list(wr)
    L += ["", "## Escada", "",
          "Taxa de vitória de cada deck de referência contra o bot (sem desgaste). "
          "Em negrito, a referência do circuito, comparada ao alvo.", "",
          "| Etapa | Circuito | Bot | Tática | Raridade máx. | Nível | Ini/Comp | Poder | Alvo | "
          + " | ".join(REF_LABEL[n] for n in names) + " |",
          "|---|---|---|---|---|---|---|---|---|" + "---|" * len(names)]
    for i, s in enumerate(o["ladder"]):
        ref = pve.stage_reference(s["stage"])
        cells = [f"**{wr[n][i]:.0%}**" if n == ref else f"{wr[n][i]:.0%}" for n in names]
        L.append(f"| {s['stage']} | {s['circuit_name']} {s['index']}/{s['of']} | {s['team'] or 'sem time'} | "
                 f"{s['tactic']} | {s['rarity']} | {s['level']} | {s['initial']}/{s['complete']} | {s['power']} | "
                 f"{s['target']:.0%} | " + " | ".join(cells) + " |")
    ot = o["one_time"]
    L += ["", f"Recompensas únicas do circuito inteiro: {ot['points']} Pontos, {ot['fragments']} Fragmentos "
              f"e {ot['chests']} baús."]
    return "\n".join(L) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--players", type=int, default=400)
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--rev", type=int)
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--candidates", type=int, help="candidatos por etapa na calibração (padrão 80)")
    ap.add_argument("--jobs", type=int, default=1, help="processos na calibração (mesmo resultado)")
    ap.add_argument("--search", help="etapas para buscar nível e itens, ex.: 11-15 ou 16,25 (não grava nada)")
    ap.add_argument("--levels", help="níveis da busca, ex.: 1,6,12,20")
    a = ap.parse_args()
    if a.search:
        stages = []
        for part in a.search.split(","):
            lo, _, hi = part.partition("-")
            stages += range(int(lo), int(hi or lo) + 1)
        search(stages, a.seed, a.jobs, tuple(int(x) for x in a.levels.split(",")) if a.levels else SEARCH_LEVELS)
        return 0
    cat = load_catalog()
    if a.candidates:
        global CANDIDATES_N
        CANDIDATES_N = a.candidates
    if a.calibrate:
        rows = calibrate(cat, a.seed, a.jobs)
        doc = {"generated_by": "tools/pve_sim.py --calibrate --apply", "date": date.today().isoformat(),
               "seed": a.seed, "stages": rows}
        text = json.dumps(doc, ensure_ascii=False, indent=1) + "\n"
        if a.apply:
            pve.BOTS_FILE.write_text(text, encoding="utf-8")
            print(f"gravado {pve.BOTS_FILE}", file=sys.stderr)
        else:
            print(text)
        return 0
    o = report(cat, a)
    md = render(o)
    sys.stdout.reconfigure(encoding="utf-8")
    print(md)
    if a.rev:
        ev = ROOT / ".atena" / "evidence"
        (ev / f"PVE-r{a.rev}.md").write_text(md, encoding="utf-8")
        (ev / f"PVE-r{a.rev}.json").write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if all(c["pass"] for c in o["criteria"]) else 1


if __name__ == "__main__":
    sys.exit(main())
