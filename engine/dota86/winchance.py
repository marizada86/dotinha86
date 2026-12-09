"""Chance estimada de vitória de uma partida por lutas (PLAN-DOTA86-060 B-017, SPEC-DOTA86-060).

Regressão logística por fase, calibrada com partidas simuladas pelo próprio motor (`tools/win_chance_fit.py`). Usa só
o que já aconteceu até o instante: vida das estruturas, fase, abates, heróis vivos e ouro gasto em itens nas lojas
já feitas. Nada do resultado nem do que vem depois entra na conta. O resultado definitivo só aparece no encerramento
(a batida "end" da janela), nunca por aqui: a estimativa fica sempre entre MIN_PCT e MAX_PCT.

As variáveis são diferenças A − B, e o modelo não tem termo fixo: trocar os lados troca os percentuais, sem favorito.
Os coeficientes ficam em `winchance_data.py`, que a ferramenta de calibração reescreve: `MODEL` para o combate atual e
`MODEL_V2` para o combate novo (chave R.COMBAT_V2).
"""
from __future__ import annotations

import math

from . import rules as R

NAMES = ("towers", "throne", "kills", "alive", "gold", "power")
PHASES = ("early", "mid", "late")     # fases com coeficientes; o super-late usa os de late
MIN_PCT, MAX_PCT = 1.0, 99.0
TOWERS_HP = len(R.FIGHT_LANES) * sum(R.FIGHT_TOWER_HP)
# lojas já feitas quando um confronto de cada fase acontece
SHOPS_DONE = {"early": ("inicial",), "mid": ("inicial", "fim do early"), "late": ("inicial", "fim do early", "late")}
SHOPS_DONE[R.SUPERLATE] = SHOPS_DONE["late"]
SHOP_PHASE = {"inicial": "early", "fim do early": "mid", "late": "late"}   # fase que a estimativa de uma loja usa
SIDES = ("A", "B")


def towers_left(hp: dict, side: str) -> float:
    """Vida que resta das torres de um lado, num instantâneo `hp` do replay (o trono fica à parte)."""
    return sum(sum(hp[side][lane]) for lane in R.FIGHT_LANES)


def spent(rows, shops) -> dict:
    """Ouro gasto em itens por lado nas lojas de `shops`, lido das linhas de loja do replay (ouro − sobra)."""
    out = {s: 0.0 for s in SIDES}
    for r in rows:
        if r["shop"] in shops:
            out[r["side"]] += r["gold"] - r["left"]
    return out


def features(hp: dict, kills: dict, dead: dict, gold: dict, power: dict) -> tuple:
    """Variáveis do ponto de vista de A, nesta ordem: NAMES. Todas perto de -1 a 1; vantagem de A é sempre positiva.
    `power` é a soma, até aqui, da força dos heróis de cada lado nas lutas já jogadas (herói, itens e fase)."""
    return (
        (towers_left(hp, "A") - towers_left(hp, "B")) / TOWERS_HP,
        (hp["A"]["throne"] - hp["B"]["throne"]) / R.FIGHT_THRONE_HP,
        (kills["A"] - kills["B"]) / 10,
        (len(dead["B"]) - len(dead["A"])) / len(R.POSITIONS),
        (gold["A"] - gold["B"]) / 10000,
        math.log(power["A"] / power["B"]) if power["A"] > 0 and power["B"] > 0 else 0.0,
    )


def estimate(phase: str, x) -> float:
    """Chance de A vencer, em % (uma casa), entre MIN_PCT e MAX_PCT."""
    from .winchance_data import MODEL, MODEL_V2

    model = MODEL_V2 if R.COMBAT_V2 else MODEL     # o combate novo (PLAN-075) tem coeficientes próprios
    z = sum(w * v for w, v in zip(model["coef"][R.power_phase(phase)], x))
    pct = 100 / (1 + math.exp(-max(-30.0, min(30.0, z))))
    return round(min(MAX_PCT, max(MIN_PCT, pct)), 1)


FULL_HP = {s: {**{lane: list(R.FIGHT_TOWER_HP) for lane in R.FIGHT_LANES}, "throne": R.FIGHT_THRONE_HP} for s in SIDES}


def replay_features(replay: dict) -> dict:
    """Variáveis de cada instante, recalculadas só com os dados do replay e sem olhar nada à frente: `start`, `shops`
    (por nome da loja) e `events` (um por confronto), cada uma como (fase, variáveis). A mesma conta que o motor faz
    ao jogar, então serve de prova de que o gravado usa só o passado e de entrada da calibração."""
    rows, events, buys = replay["shops"], replay["events"], replay.get("buys")

    def gold(i, phase):
        """Ouro gasto antes do confronto `i`: nas lojas já feitas ou, no combate novo, nas compras até ali."""
        if buys is None:
            return spent(rows, SHOPS_DONE[phase])
        return {s: sum(b["cost"] for b in buys if b["side"] == s and b["after"] <= i) for s in SIDES}
    kills, power = [{s: 0 for s in SIDES}], [{s: 0.0 for s in SIDES}]
    for e in events:
        kills.append({s: kills[-1][s] + sum(k["side"] == s for k in e["kills"]) for s in SIDES})
        power.append({"A": power[-1]["A"] + e["pw_a"], "B": power[-1]["B"] + e["pw_b"]})
    nobody = {s: [] for s in SIDES}
    out = {"start": ("early", features(FULL_HP, kills[0], nobody, {s: 0.0 for s in SIDES}, power[0])),
           "events": [(e["phase"], features(e["hp"], kills[i + 1], e["dead"], gold(i, e["phase"]), power[i + 1]))
                      for i, e in enumerate(events)],
           "shops": {}}
    for name, phase in SHOP_PHASE.items():
        if not any(r["shop"] == name for r in rows):
            continue
        n = sum(R.MATCH_PHASES.index(e["phase"]) < R.MATCH_PHASES.index(phase) for e in events)      # confrontos antes da loja
        hp, dead = (events[n - 1]["hp"], events[n - 1]["dead"]) if n else (FULL_HP, {s: [] for s in SIDES})
        out["shops"][name] = (phase, features(hp, kills[n], dead, spent(rows, SHOPS_DONE[phase]), power[n]))
    return out


def replay_estimates(replay: dict) -> dict:
    """A estimativa (% de A) de cada instante do replay, recalculada: `start`, `shops` e `events`."""
    f = replay_features(replay)
    return {"start": estimate(*f["start"]), "shops": {n: estimate(*v) for n, v in f["shops"].items()},
            "events": [estimate(*v) for v in f["events"]]}
