"""Resolução determinística de partidas: fases, push, ouro e lojas.

Referências: PLAN-DOTA86-001 §5 e PLAN-DOTA86-002 (farm, r3: loja inicial e loja do late).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

from . import rules as R
from .catalog import Catalog
from .model import Lineup
from .power import inventory, slot_power

PHASE_LABEL = {"early": "EARLY", "mid": "MID", "late": "LATE"}
SIDES = ("A", "B")
LISTS = {"initial": "starting", "complete": "items"}   # tipo de item → lista do slot


def fmt_gold(x: float) -> str:
    return f"{int(round(x)):,}".replace(",", ".")


@dataclass
class Duel:
    phase: str
    duel_id: str
    label: str
    heroes_a: list[str]
    heroes_b: list[str]
    pw_a: float
    pw_b: float
    winner: str | None        # "A" | "B" | None (empate)
    push: float               # deslocamento da barra (positivo = para A)
    gold: float               # ouro de bônus do vencedor (total do duelo)
    bar_after: float
    line: str
    pos_a: tuple = ()
    pos_b: tuple = ()


@dataclass
class MatchResult:
    winner: str               # "A" | "B"
    reason: str               # "throne" | "bar" | "pw" | "tie_default"
    ended_phase: str
    bar: float
    pw_total: dict
    duels: list[Duel] = field(default_factory=list)
    events: list[str] = field(default_factory=list)       # lojas e duelos, em ordem
    bought: dict = field(default_factory=dict)            # lado → posição → {"starting": [...], "items": [...]}
    gold_earned: dict = field(default_factory=dict)       # lado → posição → ouro total (inclui o inicial)
    bar_after_phase: dict = field(default_factory=dict)   # fase → barra ao fim dela
    shops_done: list = field(default_factory=list)        # nomes das lojas realizadas
    seed: int | None = None                               # None = sem variação (determinístico)
    shops: list = field(default_factory=list)             # compras estruturadas (replay), na ordem das lojas

    @property
    def log(self) -> list[str]:
        return list(self.events)

    @property
    def throne_before_late(self) -> bool:
        return self.reason == "throne" and self.ended_phase != "late"

    def replay(self) -> dict:
        """Resumo estruturado para a tela de replay (SPEC-DOTA86-009 fase 3). A é você; barra positiva = rumo
        ao trono de B. Só dados do que já aconteceu: o front não recalcula nada."""
        r1 = lambda x: round(float(x), 1)
        phases = []
        for ph in R.PHASES:
            ds = [d for d in self.duels if d.phase == ph]
            if not ds:
                continue
            phases.append({"phase": ph, "bar_end": r1(self.bar_after_phase.get(ph, ds[-1].bar_after)), "duels": [
                {"id": d.duel_id, "label": d.label, "pos_a": list(d.pos_a), "pos_b": list(d.pos_b),
                 "heroes_a": d.heroes_a, "heroes_b": d.heroes_b, "pw_a": r1(d.pw_a), "pw_b": r1(d.pw_b),
                 "winner": d.winner, "push": r1(d.push), "gold": round(d.gold), "bar": r1(d.bar_after)}
                for d in ds]})
        return {"version": 1, "winner": self.winner, "reason": self.reason, "ended_phase": self.ended_phase,
                "bar": r1(self.bar), "limits": {"push": R.PUSH_LIMIT, "high_ground": R.HIGH_GROUND_THRESHOLD},
                "phases": phases, "shops": self.shops}


class _SideState:
    def __init__(self, lineup: Lineup):
        self.lineup = lineup
        pos = [s.position for s in lineup.slots]
        self.gold = {p: float(R.STARTING_GOLD) for p in pos}
        self.earned = {p: float(R.STARTING_GOLD) for p in pos}
        self.owned = {p: {"starting": set(), "items": set()} for p in pos}
        self.next_idx = {p: {"starting": 0, "items": 0} for p in pos}

    def add_gold(self, pos: int, amount: float) -> None:
        self.gold[pos] += amount
        self.earned[pos] += amount

    def active(self, slot, phase):
        o = self.owned[slot.position]
        return inventory(slot, phase, o["starting"], o["items"])


def _side_power(catalog, st: _SideState, positions, phase):
    sps = []
    for p in positions:
        slot = st.lineup.slot(p)
        sps.append(slot_power(catalog, st.lineup, slot, phase, st.active(slot, phase)))
    pw = sum(s.pw for s in sps)
    avg_push = sum(s.push for s in sps) / len(sps)
    return pw, avg_push, [s.hero for s in sps]


def _apply_high_ground(bar: float, delta: float) -> float:
    """O trecho do empurrão que passa do limiar de high ground do defensor rende menos."""
    sign = 1.0 if delta > 0 else -1.0
    pos = bar * sign                       # posição medida no sentido do empurrão
    amount = abs(delta)
    hg = R.HIGH_GROUND_THRESHOLD
    if pos >= hg:
        return sign * amount * R.HIGH_GROUND_PUSH_MULT
    if pos + amount <= hg:
        return delta
    before = hg - pos
    return sign * (before + (amount - before) * R.HIGH_GROUND_PUSH_MULT)


def _shop(catalog, side: str, st: _SideState, shop_name: str, tier: str, out: list | None = None) -> list[str]:
    """Compra em ordem estrita na lista do tipo vendido; guarda o ouro se não der; pula carta quebrada.
    Com `out`, acrescenta também a compra estruturada de cada posição (para o replay)."""
    lst = LISTS[tier]
    lines = []
    for slot in st.lineup.slots:
        pos = slot.position
        queue = getattr(slot, lst)
        hero = catalog.heroes[slot.hero_id].name
        start = st.gold[pos]
        bought, skipped = [], []
        while st.next_idx[pos][lst] < len(queue):
            idx = st.next_idx[pos][lst]
            inst = queue[idx]
            item = catalog.items[inst.item_id]
            if inst.durability <= 0:
                skipped.append(item.name)
                st.next_idx[pos][lst] += 1
                continue
            if st.gold[pos] < item.cost:
                break
            st.gold[pos] -= item.cost
            st.owned[pos][lst].add(idx)
            bought.append(item.name)
            st.next_idx[pos][lst] += 1
        what = "compra " + ", ".join(bought) if bought else "não compra"
        if skipped:
            what += " | pula (quebrado): " + ", ".join(skipped)
        if st.next_idx[pos][lst] < len(queue):
            nxt = catalog.items[queue[st.next_idx[pos][lst]].item_id]
            tail = (f"próximo: {nxt.name} ({fmt_gold(nxt.cost)}), "
                    f"faltam {fmt_gold(max(0.0, nxt.cost - st.gold[pos]))}")
        elif queue:
            tail = "lista completa"
        else:
            tail = "lista vazia"
        lines.append(f"[LOJA {shop_name}] {side} pos{pos} {hero}: {fmt_gold(start)} de ouro → {what}"
                     f" | sobra {fmt_gold(st.gold[pos])} | {tail}")
        if out is not None:
            nxt_name = (catalog.items[queue[st.next_idx[pos][lst]].item_id].name
                        if st.next_idx[pos][lst] < len(queue) else None)
            out.append({"shop": shop_name, "tier": tier, "side": side, "pos": pos, "hero": hero,
                        "gold": round(start), "bought": bought, "skipped": skipped,
                        "left": round(st.gold[pos]), "next": nxt_name})
    return lines


def play_match(catalog: Catalog, a: Lineup, b: Lineup, seed: int | None = None) -> MatchResult:
    """Resolve a partida. Não altera durabilidade: use durability.consume_after_match com result.bought.

    Com `seed`, cada duelo aplica a variação de ±DUEL_VARIANCE a cada lado (reproduzível pela seed).
    Sem seed, o resultado é totalmente determinístico (previsões e testes).
    """
    rng = random.Random(seed) if seed is not None else None
    catalog.validate_lineup(a)
    catalog.validate_lineup(b)
    state = {"A": _SideState(a), "B": _SideState(b)}
    bar = 0.0
    pw_total = {"A": 0.0, "B": 0.0}
    duels: list[Duel] = []
    events: list[str] = []
    bar_after_phase = {}
    shops_done = []
    shop_log: list = []
    shops_after = {after: (name, tier) for name, after, tier in R.SHOPS}

    def run_shop(after):
        if after not in shops_after:
            return
        name, tier = shops_after[after]
        for side in SIDES:
            events.extend(_shop(catalog, side, state[side], name, tier, shop_log))
        shops_done.append(name)

    def result(winner, reason, phase):
        bought = {s: {p: {k: sorted(v) for k, v in o.items()} for p, o in state[s].owned.items()} for s in SIDES}
        return MatchResult(winner, reason, phase, bar, pw_total, duels, events, bought,
                           {s: dict(state[s].earned) for s in SIDES}, bar_after_phase, shops_done, seed, shop_log)

    run_shop(None)
    for phase in R.PHASES:
        farm_phase = phase in R.FARM_PHASES
        for duel_id, label, pos_a, pos_b, weight in R.DUELS[phase]:
            pa, push_a, ha = _side_power(catalog, state["A"], pos_a, phase)
            pb, push_b, hb = _side_power(catalog, state["B"], pos_b, phase)
            roll = ""
            if rng is not None and R.DUEL_VARIANCE:
                ra = 1 + rng.uniform(-R.DUEL_VARIANCE, R.DUEL_VARIANCE)
                rb = 1 + rng.uniform(-R.DUEL_VARIANCE, R.DUEL_VARIANCE)
                pa, pb = pa * ra, pb * rb
                roll = f" [rolagem A ×{ra:.2f}, B ×{rb:.2f}]"
            pw_total["A"] += pa
            pw_total["B"] += pb
            gold = 0.0
            if abs(pa - pb) < 1e-9:
                winner, delta = None, 0.0
            else:
                winner = "A" if pa > pb else "B"
                margin = min(1.0, abs(pa - pb) / (pa + pb) * R.MARGIN_SCALE)
                w_push = push_a if winner == "A" else push_b
                tactic = R.TACTICS[state[winner].lineup.tactic]
                w = weight * (tactic["mid_lane_weight"] if duel_id == "mid" else 1.0)
                amount = w * margin * (1 + w_push / 10 * R.PUSH_STAT_SCALE) * tactic["push_mult"][phase]
                delta = _apply_high_ground(bar, amount if winner == "A" else -amount)
                if farm_phase:
                    winners = pos_a if winner == "A" else pos_b
                    gold = R.DUEL_GOLD[phase] * margin
                    if duel_id == "mid":
                        gold *= 1 + tactic["mid_gold_bonus"]
                    for p in winners:
                        state[winner].add_gold(p, gold / len(winners))
                    if tactic["tower_gold"]:
                        for p in R.POSITIONS:
                            state[winner].add_gold(p, tactic["tower_gold"])
            bar = max(-R.PUSH_LIMIT, min(R.PUSH_LIMIT, bar + delta))
            if winner:
                who = f"{winner} empurra {abs(delta):.1f}"
                if gold:
                    who += f", +{fmt_gold(gold)} de ouro"
            else:
                who = "empate"
            line = (f"[{PHASE_LABEL[phase]}] {label}: A ({' + '.join(ha)}) {pa:.1f} × "
                    f"{pb:.1f} B ({' + '.join(hb)}) → {who} | barra {bar:+.1f}{roll}")
            duels.append(Duel(phase, duel_id, label, ha, hb, pa, pb, winner, delta, gold, bar, line, pos_a, pos_b))
            events.append(line)
            if abs(bar) >= R.PUSH_LIMIT:
                w = "A" if bar > 0 else "B"
                duels[-1].line += f" | TRONO DERRUBADO por {w}"
                events[-1] = duels[-1].line
                bar_after_phase[phase] = bar
                return result(w, "throne", phase)
        bar_after_phase[phase] = bar

        if farm_phase:
            behind = "B" if bar > 0 else ("A" if bar < 0 else None)
            for side in SIDES:
                st = state[side]
                gmult = R.TACTICS[st.lineup.tactic]["gold_mult"][phase]
                comeback = R.COMEBACK_GOLD_MULT if side == behind else 1.0
                for slot in st.lineup.slots:
                    hero = catalog.heroes[slot.hero_id]
                    st.add_gold(slot.position, R.POSITION_GOLD[slot.position][phase] * hero.farm * gmult * comeback)
        run_shop(phase)

    if bar > 0:
        return result("A", "bar", "late")
    if bar < 0:
        return result("B", "bar", "late")
    if abs(pw_total["A"] - pw_total["B"]) > 1e-9:
        return result("A" if pw_total["A"] > pw_total["B"] else "B", "pw", "late")
    return result("A", "tie_default", "late")
