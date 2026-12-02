"""Protótipo (DRAFT) da partida por lutas, até um trono cair. Não é o motor do jogo e não está balanceado.

Reaproveita do motor atual: poder por fase (power.slot_power), farm e lojas (match._SideState / _shop).
Uso: python -B .atena/vault/drafts/research/trilhas/lutas.py [--partida SEED]
"""
from __future__ import annotations

import random
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[5] / "engine"))
from dota86 import load_catalog, rules as R  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86.match import _SideState, _shop  # noqa: E402
from dota86.power import slot_power  # noqa: E402

# --- constantes do protótipo (chutes iniciais, de propósito sem calibração) ---------------------------------
LANES = ("topo", "meio", "base")                      # do ponto de vista de A
LANE_POS = {"A": {"base": (1, 5), "meio": (2,), "topo": (3, 4)},
            "B": {"base": (3, 4), "meio": (2,), "topo": (1, 5)}}
HP = (4.0, 5.0, 6.0, 8.0)                             # T1, T2, T3, trono (pontos de push)
SIZES = {"mid": ((1, 25), (2, 30), (3, 30), (4, 10), (5, 5)),
         "late": ((1, 5), (2, 10), (3, 15), (4, 30), (5, 40))}
EARLY_END, MID_END = 10.0, 25.0                       # minutos do relógio da partida
EARLY_ROUNDS = 3
STEP = {"early": 3.0, "mid": 1.7, "late": 2.2}        # minutos entre confrontos
POWER_K = 4.0                                         # quanto a diferença de poder pesa em cada abate
RETREAT = 0.35                                        # chance de o lado em desvantagem fugir após um abate
ACE_MULT = 2.0                                        # time inteiro morto: push mais rápido
ESCALATE_AT = 45.0                                    # depois disso o push cresce
FORCE_AT = 70.0                                       # depois disso só 5x5 sem fuga (garante o fim)
KILL_GOLD = 200.0
OTHER = {"A": "B", "B": "A"}


def respawn(t):
    return 0.4 + t * 0.045                            # minutos


class Game:
    def __init__(self, cat, a, b, seed):
        self.cat, self.rng = cat, random.Random(seed)
        self.state = {"A": _SideState(a), "B": _SideState(b)}
        self.dead = {s: {p: 0.0 for p in R.POSITIONS} for s in "AB"}      # minuto em que volta
        self.hp = {s: {l: list(HP[:3]) for l in LANES} for s in "AB"}     # torres de cada lado
        self.throne = {"A": HP[3], "B": HP[3]}
        self.t, self.events, self.winner = 0.0, [], None

    def phase(self):
        return "early" if self.t < EARLY_END else "mid" if self.t < MID_END else "late"

    def alive(self, side):
        return [p for p in R.POSITIONS if self.dead[side][p] <= self.t]

    def power(self, side, pos, phase):
        st = self.state[side]
        slot = st.lineup.slot(pos)
        return slot_power(self.cat, st.lineup, slot, phase, st.active(slot, phase))

    def fight(self, a_pos, b_pos, phase, no_retreat=False):
        """Abate a abate: quem tem mais poder vivo tende a matar; o lado em desvantagem pode fugir."""
        up = {"A": list(a_pos), "B": list(b_pos)}
        pw = {s: {p: self.power(s, p, phase).pw for p in up[s]} for s in "AB"}
        kills = []
        while up["A"] and up["B"]:
            a = sum(pw["A"][p] for p in up["A"]) ** POWER_K
            b = sum(pw["B"][p] for p in up["B"]) ** POWER_K
            k = "A" if self.rng.random() < a / (a + b) else "B"
            v = OTHER[k]
            victim = self.rng.choices(up[v], [1 / pw[v][p] for p in up[v]])[0]
            up[v].remove(victim)
            self.dead[v][victim] = self.t + respawn(self.t)
            self.state[k].add_gold(self.rng.choice(up[k]), KILL_GOLD)
            kills.append((k, victim))
            if not no_retreat and up[v] and len(up[v]) < len(up[k]) and self.rng.random() < RETREAT:
                break
        return kills

    def push(self, side, lane, amount, spill, limit):
        """Dano nas torres inimigas da trilha. `limit` = até onde a fase deixa chegar (1 = só T1; 4 = trono)."""
        foe, fell = OTHER[side], []
        towers = self.hp[foe][lane]
        for i in range(min(limit, 3)):
            if amount <= 0:
                return fell
            if towers[i] <= 0:
                continue
            hit = min(towers[i], amount)
            towers[i] -= hit
            amount -= hit
            if towers[i] <= 0:
                fell.append(f"T{i + 1}")
                if not spill:
                    return fell
        if limit >= 4 and amount > 0 and all(x <= 0 for x in towers):
            self.throne[foe] -= amount
            if self.throne[foe] <= 0:
                self.winner = side
                fell.append("TRONO")
        return fell

    def open_lane(self, side):
        foe = OTHER[side]
        return min(LANES, key=lambda l: (sum(self.hp[foe][l]), self.rng.random()))

    def resolve(self, lane, a_pos, b_pos, phase, no_retreat=False):
        kills = self.fight(a_pos, b_pos, phase, no_retreat)
        na, nb = len(self.alive("A")), len(self.alive("B"))
        if phase == "early":                          # na rota só conta quem estava nela
            na = sum(self.dead["A"][p] <= self.t for p in a_pos)
            nb = sum(self.dead["B"][p] <= self.t for p in b_pos)
        ev = {"t": self.t, "phase": phase, "lane": lane, "size": (len(a_pos), len(b_pos)), "kills": len(kills),
              "alive": (na, nb), "side": None, "pushed": lane, "fell": [], "ace": False}
        if na != nb:
            side = "A" if na > nb else "B"
            adv = abs(na - nb)
            ace = phase != "early" and min(na, nb) == 0
            participants = a_pos if side == "A" else b_pos
            push_stat = sum(self.power(side, p, phase).push for p in participants) / len(participants)
            tactic = R.TACTICS[self.state[side].lineup.tactic]["push_mult"][phase]
            amount = adv * (1 + push_stat / 10 * R.PUSH_STAT_SCALE) * tactic * (ACE_MULT if ace else 1.0)
            amount *= 1 + max(0.0, self.t - ESCALATE_AT) / 10
            target = self.open_lane(side) if phase != "early" and (ace or adv >= 3) else lane
            limit = {"early": 1, "mid": 4 if ace else 3, "late": 4}[phase]
            ev.update(side=side, pushed=target, ace=ace, fell=self.push(side, target, amount, ace, limit))
        self.events.append(ev)

    def farm(self, phase):
        for s in "AB":
            st = self.state[s]
            mult = R.TACTICS[st.lineup.tactic]["gold_mult"][phase]
            for slot in st.lineup.slots:
                hero = self.cat.heroes[slot.hero_id]
                st.add_gold(slot.position, R.POSITION_GOLD[slot.position][phase] * hero.farm * mult)

    def shop(self, name, tier):
        for s in "AB":
            _shop(self.cat, s, self.state[s], name, tier)

    def play(self):
        self.shop("inicial", "initial")
        for _ in range(EARLY_ROUNDS):                 # early: rota contra rota
            for lane in LANES:
                self.resolve(lane, LANE_POS["A"][lane], LANE_POS["B"][lane], "early")
            self.t += STEP["early"]
        self.farm("early")
        self.shop("fim do early", "initial")
        self.t, shopped = EARLY_END, False
        while not self.winner:
            phase = self.phase()
            if phase == "late" and not shopped:
                self.farm("mid")
                self.shop("late", "complete")
                shopped = True
            forced = self.t >= FORCE_AT
            up = {s: self.alive(s) for s in "AB"}
            if up["A"] and up["B"]:
                if forced:
                    size = 5
                else:
                    sizes, weights = zip(*SIZES[phase])
                    size = self.rng.choices(sizes, weights)[0]
                a = self.rng.sample(up["A"], min(size, len(up["A"])))
                b = self.rng.sample(up["B"], min(size, len(up["B"])))
                self.resolve(self.rng.choice(LANES), a, b, phase, forced)
            self.t += STEP[phase]
        return self


def describe(g):
    print(f"{'min':>4} {'fase':5} {'trilha':6} {'luta':5} {'abates':>6} {'vivos A×B':>9}  push")
    for e in g.events:
        fell = (" caiu " + "+".join(e["fell"])) if e["fell"] else ""
        push = f"{e['side']} na {e['pushed']}{' (time inteiro morto)' if e['ace'] else ''}{fell}" if e["side"] else "-"
        print(f"{e['t']:4.0f} {e['phase']:5} {e['lane']:6} {e['size'][0]}x{e['size'][1]:<3} {e['kills']:>6} "
              f"{e['alive'][0]:>5}×{e['alive'][1]:<3}  {push}")
    print(f"vence {g.winner} aos {g.t:.0f} min")


def main():
    cat = load_catalog()
    rng = random.Random(86)
    teams = sorted(t for t in cat.teams if sum(1 for p in cat.pros.values() if p.team == t) >= 5)
    pool = []
    for _ in range(80):
        try:
            pool.append(smart_lineup(cat, rng.choice(teams), rng))
        except StopIteration:
            pass
    if "--partida" in sys.argv:
        r = random.Random(int(sys.argv[sys.argv.index("--partida") + 1]))
        describe(Game(cat, *r.sample(pool, 2), r.randrange(1 << 30)).play())
        return
    n, ended, minutes, fights, stronger, forced = 2000, Counter(), [], [], 0, 0
    start = time.perf_counter()
    for _ in range(n):
        a, b = rng.sample(pool, 2)
        g = Game(cat, a, b, rng.randrange(1 << 30)).play()
        ended[g.phase()] += 1
        minutes.append(g.t)
        fights.append(len(g.events))
        forced += g.t > FORCE_AT
        power = {s: sum(slot_power(cat, lu, sl, ph).pw for sl in lu.slots for ph in R.PHASES)
                 for s, lu in (("A", a), ("B", b))}
        stronger += g.winner == max(power, key=power.get)
    ms = (time.perf_counter() - start) * 1000 / n
    q = lambda v, p: sorted(v)[int(p * (len(v) - 1))]
    print(f"{n} partidas; todas com trono derrubado; {ms:.1f} ms por partida")
    print("fase em que o trono caiu:", {k: f"{100 * v / n:.0f}%" for k, v in ended.items()})
    print(f"duração (min): 10% {q(minutes, .1):.0f} | mediana {q(minutes, .5):.0f} | 90% {q(minutes, .9):.0f} | máx {max(minutes):.0f}")
    print(f"confrontos por partida: 10% {q(fights, .1)} | mediana {q(fights, .5)} | 90% {q(fights, .9)} | máx {max(fights)}")
    print(f"deck mais forte vence {100 * stronger / n:.0f}% | passaram de {FORCE_AT:.0f} min: {100 * forced / n:.1f}%")


if __name__ == "__main__":
    main()
