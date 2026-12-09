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
from .builds import price, slot_problems
from .shops import buy_queue

PHASE_LABEL = {"early": "EARLY", "mid": "MID", "late": "LATE", R.SUPERLATE: "SUPER-LATE"}
SIDES = ("A", "B")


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
    bought: dict = field(default_factory=dict)            # lado → posição → fila de compra → índices
    gold_earned: dict = field(default_factory=dict)       # lado → posição → ouro total (inclui o inicial)
    bar_after_phase: dict = field(default_factory=dict)   # fase → barra ao fim dela
    shops_done: list = field(default_factory=list)        # nomes das lojas realizadas
    seed: int | None = None                               # None = sem variação (determinístico)
    shops: list = field(default_factory=list)             # compras estruturadas (replay), na ordem das lojas
    trace: list = field(default_factory=list)             # eventos estruturados (só com trace=True; PLAN-DOTA86-011)

    @property
    def log(self) -> list[str]:
        return list(self.events)

    @property
    def throne_before_late(self) -> bool:
        return self.reason == "throne" and R.power_phase(self.ended_phase) != "late"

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
    def __init__(self, lineup: Lineup, catalog: Catalog | None = None):
        self.lineup = lineup
        self.catalog = catalog
        self._active: dict = {}               # memória de `active` (a linha de montagem não muda durante a partida)
        pos = [s.position for s in lineup.slots]
        self.gold = {p: float(R.STARTING_GOLD) for p in pos}
        self.earned = {p: float(R.STARTING_GOLD) for p in pos}
        self.owned = {p: {queue: set() for queue in R.BUILD_LISTS} for p in pos}
        self.next_idx = {p: dict.fromkeys(R.BUILD_LISTS, 0) for p in pos}
        self.held = {p: [] for p in pos}      # inventário em ids, para a evolução cobrar a diferença
        # combate novo: comprados que saíram do inventário (vendidos ou consumidos); a durabilidade ainda os gasta
        self.gone = {p: {queue: set() for queue in R.BUILD_LISTS} for p in pos}

    def add_gold(self, pos: int, amount: float) -> None:
        self.gold[pos] += amount
        self.earned[pos] += amount

    def active(self, slot, phase):
        pos = slot.position
        o = {queue: self.owned[pos][queue] - self.gone[pos][queue] for queue in R.BUILD_LISTS}
        # o inventário só muda quando o herói compra, vende ou consome; a luta o pede dezenas de vezes por partida
        key = (pos, phase, frozenset(o["starting"]), frozenset(o["items"]), frozenset(o["mid_items"]))
        hit = self._active.get(key)
        if hit is None:
            hit = self._active[key] = inventory(slot, phase, o["starting"], o["items"], o["mid_items"], self.catalog)
        return list(hit)


def _side_power(catalog, st: _SideState, positions, phase, explain: bool = False):
    sps = []
    for p in positions:
        slot = st.lineup.slot(p)
        sps.append(slot_power(catalog, st.lineup, slot, phase, st.active(slot, phase), explain))
    pw = sum(s.pw for s in sps)
    avg_push = sum(s.push for s in sps) / len(sps)
    return pw, avg_push, [s.hero for s in sps], sps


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
    lines = []
    for slot in st.lineup.slots:
        pos = slot.position
        hero = catalog.heroes[slot.hero_id].name
        start = st.gold[pos]
        bought, skipped = [], []
        next_item = None
        queues = (R.SHOP_QUEUES_V2 if catalog.combat_v2 else R.SHOP_QUEUES)[shop_name]
        has_items = any(getattr(slot, lst) for lst in queues)
        ignored = slot_problems(catalog, slot) if catalog.combat_v2 else {}
        for lst in queues:
            queue = getattr(slot, lst)
            st.gold[pos], index, taken, broken = buy_queue(catalog, queue, st.next_idx[pos][lst], st.gold[pos],
                                                           ignored.get(lst, ()), st.held[pos])
            st.next_idx[pos][lst] = index
            st.owned[pos][lst].update(taken)
            bought.extend(catalog.items[queue[i].item_id].name for i in taken)
            skipped.extend(catalog.items[queue[i].item_id].name for i in broken)
            if next_item is None and index < len(queue):
                next_item = catalog.items[queue[index].item_id]
                if catalog.combat_v2:
                    break                     # guarda o ouro: a lista seguinte espera esta (SPEC-075-A R5)
        what = "compra " + ", ".join(bought) if bought else "não compra"
        if skipped:
            what += " | pula (quebrado): " + ", ".join(skipped)
        if next_item is not None:
            due = price(catalog, next_item.id, st.held[pos])[0]
            tail = (f"próximo: {next_item.name} ({fmt_gold(due)}), "
                    f"faltam {fmt_gold(max(0.0, due - st.gold[pos]))}")
        elif has_items:
            tail = "lista completa"
        else:
            tail = "lista vazia"
        lines.append(f"[LOJA {shop_name}] {side} pos{pos} {hero}: {fmt_gold(start)} de ouro → {what}"
                     f" | sobra {fmt_gold(st.gold[pos])} | {tail}")
        if out is not None:
            out.append({"shop": shop_name, "tier": tier, "side": side, "pos": pos, "hero": hero,
                        "gold": round(start), "bought": bought, "skipped": skipped,
                        "left": round(st.gold[pos]), "next": next_item.name if next_item else None})
    return lines


def play_match(catalog: Catalog, a: Lineup, b: Lineup, seed: int | None = None, trace: bool = False) -> MatchResult:
    """Resolve a partida. Não altera durabilidade: use durability.consume_after_match com result.bought.

    Com `seed`, cada duelo aplica a variação de ±DUEL_VARIANCE a cada lado (reproduzível pela seed).
    Sem seed, o resultado é totalmente determinístico (previsões e testes).
    Com `trace`, grava `result.trace`: eventos estruturados com a conta completa (console do playtester,
    PLAN-DOTA86-011 §4). O trace só observa: não muda nenhum número da partida (critério T1).
    """
    if R.MATCH_ENGINE == "fights":      # partida por lutas (SPEC-DOTA86-022), desligada por padrão
        from .fights import play_fight_match      # import tardio: fights.py importa deste módulo
        return play_fight_match(catalog, a, b, seed=seed, trace=trace)
    rng = random.Random(seed) if seed is not None else None
    catalog.validate_lineup(a)
    catalog.validate_lineup(b)
    state = {"A": _SideState(a, catalog), "B": _SideState(b, catalog)}
    bar = 0.0
    pw_total = {"A": 0.0, "B": 0.0}
    duels: list[Duel] = []
    events: list[str] = []
    bar_after_phase = {}
    shops_done = []
    shop_log: list = []
    shops_after = {after: (name, tier) for name, after, tier in R.SHOPS}
    tr: list = []

    def emit(kind, phase, summary, detail):
        if trace:
            tr.append({"seq": len(tr) + 1, "type": kind, "phase": phase, "summary": summary, "detail": detail})

    def run_shop(after):
        if after not in shops_after:
            return
        name, tier = shops_after[after]
        first = len(shop_log)
        for side in SIDES:
            events.extend(_shop(catalog, side, state[side], name, tier, shop_log))
        shops_done.append(name)
        if trace:
            rows = shop_log[first:]
            n = {sd: sum(len(r["bought"]) for r in rows if r["side"] == sd) for sd in SIDES}
            emit("loja", after, f"Loja {name}: A comprou {n['A']}, B comprou {n['B']}",
                 {"shop": name, "tier": tier, "purchases": rows})

    def result(winner, reason, phase):
        bought = {s: {p: {k: sorted(v) for k, v in o.items()} for p, o in state[s].owned.items()} for s in SIDES}
        emit("resultado", phase, f"{winner} venceu ({reason}) no {PHASE_LABEL[phase].lower()}",
             {"winner": winner, "reason": reason, "ended_phase": phase, "bar": bar, "pw_total": dict(pw_total)})
        return MatchResult(winner, reason, phase, bar, pw_total, duels, events, bought,
                           {s: dict(state[s].earned) for s in SIDES}, bar_after_phase, shops_done, seed, shop_log, tr)

    run_shop(None)
    for phase in R.PHASES:
        farm_phase = phase in R.FARM_PHASES
        for duel_id, label, pos_a, pos_b, weight in R.DUELS[phase]:
            pa, push_a, ha, sps_a = _side_power(catalog, state["A"], pos_a, phase, trace)
            pb, push_b, hb, sps_b = _side_power(catalog, state["B"], pos_b, phase, trace)
            roll = ""
            bar_before, pa_raw, pb_raw, ra, rb = bar, pa, pb, 1.0, 1.0
            margin = w = amount = w_push = 0.0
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
            if trace:
                def side(sps, push, raw, r, total):
                    return {"heroes": [sp.factors for sp in sps], "pw_before_roll": raw, "roll": r, "pw": total,
                            "avg_push": push}
                emit("duelo", phase, f"{label}: A {pa:.1f} × {pb:.1f} B → "
                     + (f"{winner} empurra {abs(delta):.1f}" if winner else "empate"),
                     {"duel": duel_id, "label": label, "weight": weight, "pos_a": list(pos_a), "pos_b": list(pos_b),
                      "A": side(sps_a, push_a, pa_raw, ra, pa), "B": side(sps_b, push_b, pb_raw, rb, pb),
                      "winner": winner, "margin": margin, "lane_weight": w, "winner_push": w_push,
                      "push_before_high_ground": amount, "push": delta,
                      "high_ground": bool(winner) and abs(abs(delta) - amount) > 1e-9,
                      "gold": gold, "gold_to": list(pos_a if winner == "A" else pos_b) if gold else [],
                      "bar_before": bar_before, "bar_after": bar})
            if abs(bar) >= R.PUSH_LIMIT:
                w = "A" if bar > 0 else "B"
                duels[-1].line += f" | TRONO DERRUBADO por {w}"
                events[-1] = duels[-1].line
                bar_after_phase[phase] = bar
                emit("trono", phase, f"Trono derrubado por {w}", {"winner": w, "bar": bar, "duel": duel_id})
                return result(w, "throne", phase)
        bar_after_phase[phase] = bar
        emit("fase", phase, f"Fim do {PHASE_LABEL[phase].lower()}: barra {bar:+.1f}", {"bar": bar})

        if farm_phase:
            behind = "B" if bar > 0 else ("A" if bar < 0 else None)
            farm = {}
            for side in SIDES:
                st = state[side]
                gmult = R.TACTICS[st.lineup.tactic]["gold_mult"][phase]
                comeback = R.COMEBACK_GOLD_MULT if side == behind else 1.0
                farm[side] = {"tactic_mult": gmult, "comeback_mult": comeback, "positions": {}}
                for slot in st.lineup.slots:
                    hero = catalog.heroes[slot.hero_id]
                    g = R.POSITION_GOLD[slot.position][phase] * hero.farm * gmult * comeback
                    st.add_gold(slot.position, g)
                    farm[side]["positions"][slot.position] = {
                        "hero": hero.name, "position_gold": R.POSITION_GOLD[slot.position][phase],
                        "hero_farm": hero.farm, "gold": g}
            if trace:
                tot = {sd: sum(x["gold"] for x in farm[sd]["positions"].values()) for sd in SIDES}
                emit("ouro", phase, f"Farm do {PHASE_LABEL[phase].lower()}: A +{fmt_gold(tot['A'])}, "
                     f"B +{fmt_gold(tot['B'])}" + (f" ({behind} atrás: comeback)" if behind else ""),
                     {"behind": behind, **farm})
        run_shop(phase)

    if bar > 0:
        return result("A", "bar", "late")
    if bar < 0:
        return result("B", "bar", "late")
    if abs(pw_total["A"] - pw_total["B"]) > 1e-9:
        return result("A" if pw_total["A"] > pw_total["B"] else "B", "pw", "late")
    return result("A", "tie_default", "late")
