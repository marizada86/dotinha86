"""Partida por lutas em três trilhas, até um trono cair (DESIGN-DOTA86-027, SPEC-DOTA86-022).

Motor novo, ao lado do de duelos (match.py). play_match só o usa com rules.MATCH_ENGINE = "fights"; hoje está
desligado. Reaproveita do motor atual o poder por fase, o farm, as lojas e o formato de MatchResult.

- Early: rota contra rota. Mid e late: lutas sorteadas, de 1x1 a 5x5, em uma trilha.
- Combate novo (catalog.combat_v2): early mais longo e um super-late, quase só 5x5 e com volta mais demorada.
- Luta abate a abate. Quem tem mais gente viva depois dela empurra; o time inimigo inteiro morto acelera o push.
- Cada lado tem T1, T2 e T3 por trilha e um trono, com vida que não se recupera. Vence quem derruba o trono.
- Combate novo: uma barraca por trilha entre a T3 e o trono. Derrubada, a trilha manda super creeps (as três: mega),
  que batem no trono do late em diante e pagam menos ouro e XP a quem os enfrenta (SPEC-DOTA86-075-E).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field, replace

from . import rules as R
from . import winchance as W
from .catalog import Catalog
from .itemfx import FightFx
from .match_economy import Economy, level_mult
from .match import PHASE_LABEL, SIDES, MatchResult, _shop, _SideState, fmt_gold
from .model import Lineup
from .power import slot_power

OTHER = {"A": "B", "B": "A"}
LANE_LABEL = {"top": "rota de cima", "mid": "meio", "bot": "rota de baixo"}   # do ponto de vista de A
THRONE = "throne"
BARRACKS = "barracks"
ANCIENT = "ancient"
MAX_FIGHTS = 1000      # trava: com as regras atuais uma partida não chega nem perto


def _r1(x: float) -> float:
    return round(float(x), 1)


@dataclass
class FightResult(MatchResult):
    """MatchResult da partida por lutas. `duels` fica vazio; os confrontos estão em `fights`.
    `bar` é a vantagem em dano de estruturas (−100..100) e vale ±100 quando o trono cai."""
    minutes: float = 0.0
    fights: list = field(default_factory=list)
    heroes: dict = field(default_factory=dict)
    stats: dict = field(default_factory=dict)
    win: dict = field(default_factory=dict)      # chance estimada de A: "start" e "shops" (cada confronto leva a sua)
    buys: list | None = None                     # combate novo: cada compra, na hora (no lugar das lojas fixas)
    expired: list | None = None                  # combate novo: consumíveis que acabaram aos 12 min

    def replay(self) -> dict:
        """Replay versão 2: só dados do que aconteceu; o front não recalcula nada."""
        return {"version": 2, "winner": self.winner, "reason": self.reason, "ended_phase": self.ended_phase,
                "minutes": round(self.minutes, 2), "bar": _r1(self.bar),
                "structures": {"towers": list(R.FIGHT_TOWER_HP), "throne": R.FIGHT_THRONE_HP,
                               **({} if self.buys is None else {BARRACKS: R.FIGHT_BARRACKS_HP,
                                                                ANCIENT: list(R.FIGHT_ANCIENT_HP)})},
                "lanes": list(R.FIGHT_LANES), "heroes": self.heroes, "events": self.fights, "shops": self.shops,
                "stats": self.stats, "win": self.win,
                **({} if self.buys is None else {"buys": self.buys, "expired": self.expired})}


class _Game:
    def __init__(self, catalog: Catalog, a: Lineup, b: Lineup, seed: int | None, trace: bool):
        self.cat = catalog
        self.seed = seed
        self.rng = random.Random(0 if seed is None else seed)      # sem seed, a partida continua reproduzível
        self.tracing = trace
        self.state = {"A": _SideState(a, catalog), "B": _SideState(b, catalog)}
        self.dead_until = {s: {p: 0.0 for p in R.POSITIONS} for s in SIDES}   # minuto em que cada herói volta
        self.towers = {s: {lane: list(R.FIGHT_TOWER_HP) for lane in R.FIGHT_LANES} for s in SIDES}
        self.throne = {s: float(R.FIGHT_THRONE_HP) for s in SIDES}
        self.racks = ({s: dict.fromkeys(R.FIGHT_LANES, float(R.FIGHT_BARRACKS_HP)) for s in SIDES}
                      if catalog.combat_v2 else None)
        self.ancient = ({s: [float(x) for x in R.FIGHT_ANCIENT_HP] for s in SIDES} if catalog.combat_v2 else None)
        self.t = 0.0
        self.winner: str | None = None
        self.pw_total = {"A": 0.0, "B": 0.0}
        self.events: list[str] = []
        self.fights: list[dict] = []
        self.shops_done: list = []
        self.shop_log: list = []
        self.bar_after_phase: dict = {}
        self.tr: list = []
        # chance estimada de vitória (winchance.py): só o que já aconteceu; as lojas usam o último confronto jogado
        self.kill_total = {s: 0 for s in SIDES}
        self.win_power = {s: 0.0 for s in SIDES}
        self.win_last = (W.FULL_HP, {s: [] for s in SIDES}, dict(self.kill_total), dict(self.win_power))
        self.win_shops: dict = {}
        self._power: dict = {}                                     # só muda quando há loja
        self._leveled: dict = {}                                   # poder já multiplicado pelo nível (muda com a loja ou o nível)
        self.stats = {s: {p: {"kills": 0, "deaths": 0, "assists": 0, "hero_damage": 0.0, "tower_damage": 0.0}
                          for p in R.POSITIONS} for s in SIDES}
        self.eco = Economy(self) if catalog.combat_v2 else None    # SPEC-DOTA86-075-C
        self.fight_phase = "early"
        self.bounties: list = []
        self.shots: list = []                                      # tiros das torres do ancient no confronto atual
        self.counters: list = []                                   # vantagens entre heróis ativas no confronto atual
        self.fx: FightFx | None = None                             # itens na luta atual (lotes G e H)

    # --- apoio ------------------------------------------------------------
    def emit(self, kind, phase, summary, detail):
        if self.tracing:
            self.tr.append({"seq": len(self.tr) + 1, "type": kind, "phase": phase, "summary": summary,
                            "detail": detail})

    def hero(self, side, pos) -> str:
        return self.cat.heroes[self.state[side].lineup.slot(pos).hero_id].name

    def power(self, side, pos, phase, explain=False):
        phase = R.power_phase(phase)
        key = (side, pos, phase)
        if explain or key not in self._power:
            st = self.state[side]
            slot = st.lineup.slot(pos)
            sp = slot_power(self.cat, st.lineup, slot, phase, st.active(slot, phase), explain)
            if explain:
                return self.leveled(side, pos, sp)
            self._power[key] = sp
        if self.eco is None:
            return self._power[key]
        lkey = (key, self.eco.level(side, pos))
        hit = self._leveled.get(lkey)
        if hit is None or hit[0] is not self._power[key]:
            hit = self._leveled[lkey] = (self._power[key], self.leveled(side, pos, self._power[key]))
        return hit[1]

    def leveled(self, side, pos, sp):
        """No combate novo o nível do herói na partida entra no poder."""
        if self.eco is None:
            return sp
        level = self.eco.level(side, pos)
        mult = level_mult(level)
        factors = sp.factors and {**sp.factors, "match_level": level, "match_level_mult": mult, "pw": sp.pw * mult}
        return replace(sp, pw=sp.pw * mult, factors=factors)

    def super_creeps(self, side, farm_index) -> bool:
        """`side` enfrenta super creeps na trilha deste farmador? Sim, se já perdeu a barraca dela."""
        return self.racks is not None and self.racks[side][R.FARM_LANES[side][farm_index]] <= 0

    def super_lanes(self, side) -> list[str]:
        """Trilhas em que `side` manda super creeps: as de barraca inimiga caída. As três = mega creeps."""
        if self.racks is None:
            return []
        return [lane for lane in R.FIGHT_LANES if self.racks[OTHER[side]][lane] <= 0]

    def shop(self):
        """Combate novo: compra na hora, sem loja fixa."""
        first = len(self.eco.buys)
        changed = self.eco.shop()
        for side, pos in changed:                          # só muda o poder de quem comprou, vendeu ou consumiu
            for phase in R.PHASES:
                self._power.pop((side, pos, phase), None)
        bought = self.eco.buys[first:]
        if not bought:
            return
        for row in bought:
            sold = f", vende {', '.join(row['sold'])} (+{fmt_gold(row['value'])})" if row.get("sold") else ""
            self.events.append(f"[COMPRA min {self.t:.0f}] {row['side']} pos{row['pos']} "
                               f"{self.hero(row['side'], row['pos'])}: {row['item']} ({fmt_gold(row['cost'])}){sold}")
        if self.tracing:
            n = {s: sum(r["side"] == s for r in bought) for s in SIDES}
            self.emit("compra", self.fight_phase, f"Compras: A {n['A']}, B {n['B']}", {"purchases": bought})

    def alive(self, side) -> list[int]:
        return [p for p in R.POSITIONS if self.dead_until[side][p] <= self.t]

    def hp_left(self, side) -> float:
        racks = sum(self.racks[side].values()) if self.racks else 0.0
        anc = sum(self.ancient[side]) if self.ancient else 0.0
        return sum(sum(x) for x in self.towers[side].values()) + racks + anc + self.throne[side]

    def bar(self) -> float:
        """Vantagem de A em dano de estruturas; ±100 com o trono derrubado."""
        if self.winner:
            return R.PUSH_LIMIT if self.winner == "A" else -R.PUSH_LIMIT
        racks = R.FIGHT_BARRACKS_HP if self.racks else 0.0
        anc = sum(R.FIGHT_ANCIENT_HP) if self.ancient else 0.0
        total = len(R.FIGHT_LANES) * (sum(R.FIGHT_TOWER_HP) + racks) + anc + R.FIGHT_THRONE_HP
        return (self.hp_left("A") - self.hp_left("B")) / total * R.PUSH_LIMIT

    def snapshot(self) -> dict:
        return {s: {**{lane: [_r1(x) for x in self.towers[s][lane]] for lane in R.FIGHT_LANES},
                    **({BARRACKS: {lane: _r1(x) for lane, x in self.racks[s].items()}} if self.racks else {}),
                    **({ANCIENT: [_r1(x) for x in self.ancient[s]]} if self.ancient else {}),
                    THRONE: _r1(self.throne[s])} for s in SIDES}

    # --- ouro e lojas -----------------------------------------------------
    def run_shop(self, after):
        for name, shop_after, tier in R.SHOPS:
            if shop_after != after:
                continue
            first = len(self.shop_log)
            for side in SIDES:
                self.events.extend(_shop(self.cat, side, self.state[side], name, tier, self.shop_log))
            self.shops_done.append(name)
            phase = W.SHOP_PHASE[name]
            hp, dead, kills, power = self.win_last
            self.win_shops[name] = W.estimate(phase, W.features(
                hp, kills, dead, W.spent(self.shop_log, W.SHOPS_DONE[phase]), power))
            self._power.clear()
            if self.tracing:
                rows = self.shop_log[first:]
                n = {sd: sum(len(r["bought"]) for r in rows if r["side"] == sd) for sd in SIDES}
                self.emit("loja", after, f"Loja {name}: A comprou {n['A']}, B comprou {n['B']}",
                          {"shop": name, "tier": tier, "purchases": rows})

    def close_phase(self, phase):
        """Fim do early e do mid: farm da fase e a loja seguinte."""
        bar = self.bar()
        self.bar_after_phase[phase] = bar
        self.emit("fase", phase, f"Fim do {PHASE_LABEL[phase].lower()}: barra {bar:+.1f}", {"bar": bar})
        if self.eco is not None:
            return                                            # o ouro corre com o relógio e a compra é na hora
        if phase in R.FARM_PHASES:
            behind = "B" if bar > 0 else ("A" if bar < 0 else None)
            farm = {}
            for side in SIDES:
                st = self.state[side]
                gmult = R.TACTICS[st.lineup.tactic]["gold_mult"][phase]
                comeback = R.COMEBACK_GOLD_MULT if side == behind else 1.0
                farm[side] = {"tactic_mult": gmult, "comeback_mult": comeback, "positions": {}}
                for slot in st.lineup.slots:
                    hero = self.cat.heroes[slot.hero_id]
                    gold = R.POSITION_GOLD[slot.position][phase] * hero.farm * gmult * comeback
                    st.add_gold(slot.position, gold)
                    farm[side]["positions"][slot.position] = {
                        "hero": hero.name, "position_gold": R.POSITION_GOLD[slot.position][phase],
                        "hero_farm": hero.farm, "gold": gold}
            if self.tracing:
                tot = {sd: sum(x["gold"] for x in farm[sd]["positions"].values()) for sd in SIDES}
                self.emit("ouro", phase, f"Farm do {PHASE_LABEL[phase].lower()}: A +{fmt_gold(tot['A'])}, "
                          f"B +{fmt_gold(tot['B'])}" + (f" ({behind} atrás: comeback)" if behind else ""),
                          {"behind": behind, **farm})
        self.run_shop(phase)

    # --- luta e push ------------------------------------------------------
    def high_ground(self, side, lane) -> float:
        """Peso do poder de `side` na luta da trilha: no combate novo, quem defende a barraca de pé (torres da trilha
        caídas) luta no high-ground."""
        if self.racks and self.racks[side][lane] > 0 and all(x <= 0 for x in self.towers[side][lane]):
            return R.BARRACKS_HG_FIGHT
        if self.under_ancient(side, lane) and self.ancient_high(side):
            return R.BARRACKS_HG_FIGHT
        return 1.0

    def counter_rows(self, pos) -> list[dict]:
        """Vantagens ativas na luta (lote F): { side, hero, vs, force } de cada herói com vantagem sobre quem está do outro lado."""
        if not self.cat.counters:
            return []
        out = []
        for side in SIDES:
            for p in pos[side]:
                mine = self.state[side].lineup.slot(p).hero_id
                for q in pos[OTHER[side]]:
                    theirs = self.state[OTHER[side]].lineup.slot(q).hero_id
                    force = self.cat.counters.get((mine, theirs))
                    if force:
                        out.append({"side": side, "pos": p, "vs_pos": q, "force": force})
        return out

    def counter_edge(self, rows) -> dict:
        """Ajuste de poder de cada lado: vantagens próprias menos as do outro, cada soma limitada a ±12% (lote F)."""
        got = {s: min(R.COUNTER_CAP, sum(r["force"] for r in rows if r["side"] == s)) for s in SIDES}
        return {"A": got["A"] - got["B"], "B": got["B"] - got["A"]}

    def high_kind(self, side, lane):
        """Onde `side` tem high-ground nesta trilha: "barracks", "ancient" ou None."""
        if not self.racks:
            return None
        if self.racks[side][lane] > 0 and all(x <= 0 for x in self.towers[side][lane]):
            return "barracks"
        return "ancient" if self.under_ancient(side, lane) else None

    def ancient_high(self, side) -> bool:
        """High-ground do ancient de `side`: ativo enquanto sobrar alguma barraca dele; os mega creeps o tiram."""
        return bool(self.racks) and any(x > 0 for x in self.racks[side].values())

    def under_ancient(self, side, lane) -> bool:
        """Luta na trilha cuja barraca de `side` já caiu, com torre do ancient viva: o ancient dele alcança a luta."""
        return bool(self.ancient) and self.racks[side][lane] <= 0 and any(x > 0 for x in self.ancient[side])

    def tower_shots(self, side, lane, up, pw, phase) -> list:
        """Tiros das torres do ancient de `side`, um por torre viva, em um herói do outro lado cada (E2-b)."""
        if not self.under_ancient(side, lane):
            return []
        foe = OTHER[side]
        chance = R.ANCIENT_SHOT_HIGH if self.ancient_high(side) else R.ANCIENT_SHOT_LOW
        out = []
        for i, hp in enumerate(self.ancient[side]):
            if hp <= 0 or not up[foe]:
                continue
            if self.rng.random() >= chance:
                continue
            victim = self.rng.choices(up[foe], [1 / pw[foe][p] for p in up[foe]])[0]
            up[foe].remove(victim)
            wait = R.FIGHT_RESPAWN_BASE + self.t * R.FIGHT_RESPAWN_PER_MIN
            if phase == R.SUPERLATE:
                wait *= R.FIGHT_V2_SUPER_RESPAWN_MULT
            self.dead_until[foe][victim] = self.t + wait
            self.stats[foe][victim]["deaths"] += 1
            if self.eco is not None:
                self.eco.tower_death(foe, victim)
            out.append({"side": side, "tower": i + 1, "victim": victim})
        return out

    def held_ids(self, side, pos, phase) -> list[str]:
        """Itens ativos do herói na fase (os do inventário na luta); só o combate novo usa."""
        st = self.state[side]
        return [i.item_id for i in st.active(st.lineup.slot(pos), R.power_phase(phase))]

    def respawn_wait(self, phase, side, victim, fx) -> float:
        wait = R.FIGHT_RESPAWN_BASE + self.t * R.FIGHT_RESPAWN_PER_MIN
        if phase == R.SUPERLATE:
            wait *= R.FIGHT_V2_SUPER_RESPAWN_MULT
        if fx is not None:
            wait *= max(0.3, 1 - fx.val(side, victim, "VOLTA"))
        return wait

    def fight(self, lane, pos, phase, no_retreat):
        """Abate a abate: o lado com mais poder vivo tende a matar; quem tem menos poder morre mais; o lado em
        desvantagem numérica pode fugir. Devolve [(lado que matou, posição de quem morreu, quem matou, assistências)].
        Com o combate novo os itens entram aqui (lotes G e H): INI, TRAVA, LETAL, TANQUE, SALVA, FUGA, FURA, IMUNE,
        EXPLODE, ÁREA, REFLETE, CURA, VOLTA e RECARGA."""
        up = {s: list(pos[s]) for s in SIDES}
        pw = {s: {p: max(self.power(s, p, phase).pw, 1e-9) for p in up[s]} for s in SIDES}
        kills = []
        hg = {s: self.high_ground(s, lane) for s in SIDES}
        self.counters = self.counter_rows(pos)
        if self.counters:
            edge = self.counter_edge(self.counters)
            hg = {s: hg[s] * (1 + edge[s]) for s in SIDES}
        fx = None
        if self.cat.item_fx:
            fx = FightFx(self.cat.item_fx, pos, lambda s, p: self.held_ids(s, p, phase), self.rng, phase)
            for s in SIDES:
                if len(pos[s]) >= 3:                                     # Aghanim: poder em luta 3x3 ou maior
                    for p in pos[s]:
                        pw[s][p] *= 1 + fx.power3[s][p]
        self.fx = fx
        ini = {s: 0.0 for s in SIDES}
        if fx is not None:
            for s in SIDES:                                              # a Eul do outro lado cancela a iniciação
                ini[s] = 0.0 if fx.anti[OTHER[s]]["ANTI_INI"] > 0 else fx.team(s, "INI")
        first = True

        def immune(side, p, tag, killer_side) -> bool:
            """O herói `p` ignora este efeito (BKB, Linken, Pipe), uma vez por luta; a FURA do Abyssal atravessa."""
            if fx is None or fx.pierces(killer_side, "IMUNE"):
                return False
            # IMUNE vale contra tudo; IMUNE_SPLASH (aura da Pipe) só contra EXPLODE e ÁREA
            for kind in ("IMUNE", "IMUNE_SPLASH") if tag in ("EXPLODE", "AREA") else ("IMUNE",):
                if fx.avail(side, p, kind) and self.rng.random() < fx.val(side, p, kind):
                    fx.use(side, p, kind)
                    fx.note("IMUNE", side, p)
                    return True
            return False

        def take(killer, victim, taker, helpers):
            loser = OTHER[killer]
            up[loser].remove(victim)
            self.dead_until[loser][victim] = self.t + self.respawn_wait(phase, loser, victim, fx)
            kills.append((killer, victim, taker, helpers))
            self.count_kill(killer, victim, taker, helpers, pw[killer])
            if self.eco is not None:
                self.bounties.append(self.eco.kill(killer, victim, taker, helpers, lane))
            elif phase in R.FARM_PHASES:
                bonus = R.TACTICS[self.state[killer].lineup.tactic]["mid_gold_bonus"] if lane == "mid" else 0.0
                self.state[killer].add_gold(taker, R.FIGHT_KILL_GOLD * (1 + bonus))

        def weakest(foe, killer, tag):
            """O alvo mais frágil que não ficou imune."""
            for t in sorted(up[foe], key=lambda q: pw[foe][q]):
                if not immune(foe, t, tag, killer):
                    return t
            return None

        if fx is not None:                                               # EXPLODE: logo no começo da luta
            for s in SIDES:
                for p in list(pos[s]):
                    v = fx.val(s, p, "EXPLODE")
                    foe = OTHER[s]
                    if v > 0 and up[s] and up[foe] and p in up[s] and fx.avail(s, p, "EXPLODE") and self.rng.random() < v:
                        target = weakest(foe, s, "EXPLODE")
                        fx.use(s, p, "EXPLODE")
                        if target is not None:
                            fx.note("EXPLODE", s, p, target)
                            take(s, target, p, [])
        while up["A"] and up["B"]:
            if self.ancient:
                for side in SIDES:
                    self.shots += self.tower_shots(side, lane, up, pw, phase)
                if not (up["A"] and up["B"]):
                    break
            a = sum(pw["A"][p] for p in up["A"]) * hg["A"] * (1 + ini["A"] if first else 1)
            b = sum(pw["B"][p] for p in up["B"]) * hg["B"] * (1 + ini["B"] if first else 1)
            a, b = a ** R.FIGHT_POWER_K, b ** R.FIGHT_POWER_K
            first = False
            killer = "A" if self.rng.random() < a / (a + b) else "B"
            loser = OTHER[killer]
            if fx is None:
                victim = self.rng.choices(up[loser], [1 / pw[loser][p] for p in up[loser]])[0]
            else:
                victim = None
                trava = min(0.6, fx.team(killer, "TRAVA"))              # TRAVA: escolhe o alvo mais forte
                if trava > 0 and self.rng.random() < trava:
                    order = sorted(up[loser], key=lambda q: -pw[loser][q])
                    share = fx.trava_letal[killer] / max(fx.team(killer, "TRAVA"), 1e-9)       # Halberd: mira o mais LETAL
                    if share > 0 and self.rng.random() < share:
                        order = sorted(up[loser], key=lambda q: (-fx.val(loser, q, "LETAL"), -pw[loser][q]))
                    for t in order:
                        if not immune(loser, t, "TRAVA", killer):
                            victim = t
                            fx.note("TRAVA", killer, up[killer][0], t)
                            break
                if victim is None:
                    pierce = fx.pierces(killer, "TANQUE")
                    weights = [1 / pw[loser][p] / (1 + 2 * (0.0 if pierce else max(-0.4, fx.val(loser, p, "TANQUE"))))
                               for p in up[loser]]
                    victim = self.rng.choices(up[loser], weights)[0]
                saved = None                                             # FUGA, SALVA e CURA: sai vivo, o abate não acontece
                for tag in ("FUGA", "SALVA"):
                    v = fx.val(loser, victim, tag)
                    if v > 0 and not fx.pierces(killer, tag) and fx.avail(loser, victim, tag) and self.rng.random() < v:
                        fx.use(loser, victim, tag)
                        fx.note(tag, loser, victim)
                        saved = tag
                        break
                if saved is None and not fx.pierces(killer, "CURA"):
                    for ally in up[loser]:
                        v = fx.val(loser, ally, "CURA")
                        if ally != victim and v > 0 and fx.avail(loser, ally, "CURA") and self.rng.random() < v:
                            fx.use(loser, ally, "CURA")
                            fx.note("CURA", loser, ally, victim)
                            saved = "CURA"
                            break
                if saved:
                    continue
            # quem mata é sorteado com peso pelo poder (PLAN-030 E1): o carry forte mata mais e leva o ouro
            letal = {p: 1 + max(0.0, fx.val(killer, p, "LETAL")) for p in up[killer]} if fx is not None else {}
            taker = self.rng.choices(up[killer], [pw[killer][p] * letal.get(p, 1.0) for p in up[killer]])[0]
            helpers = [p for p in up[killer] if p != taker]
            take(killer, victim, taker, helpers)
            if fx is not None:
                v = fx.val(loser, victim, "REFLETE")                    # REFLETE: quem mata pode morrer junto
                if v > 0 and fx.avail(loser, victim, "REFLETE") and self.rng.random() < v:
                    fx.use(loser, victim, "REFLETE")
                    fx.note("REFLETE", loser, victim, taker)
                    take(loser, taker, victim, [])
                for p in list(up[killer]):                              # ÁREA: leva mais um inimigo
                    v = fx.val(killer, p, "AREA")
                    if v > 0 and up[loser] and fx.avail(killer, p, "AREA") and self.rng.random() < v:
                        fx.use(killer, p, "AREA")
                        target = weakest(loser, killer, "AREA")
                        if target is not None:
                            fx.note("AREA", killer, p, target)
                            take(killer, target, p, [])
            retreat = R.FIGHT_RETREAT * (max(0.0, 1 - fx.team(killer, "TRAVA")) if fx is not None else 1.0)
            if not no_retreat and up[loser] and len(up[loser]) < len(up[killer]) and self.rng.random() < retreat:
                break
        self.chip_damage(up, pw)
        return kills

    # --- estatísticas (só apresentação; não sorteiam nada) -----------------
    def hero_hp(self) -> float:
        return R.FIGHT_HERO_HP + R.FIGHT_HERO_HP_PER_MIN * self.t

    def deal(self, side, positions, amount, weight):
        """Divide `amount` de dano em heróis entre `positions`, pelo peso de cada um."""
        total = sum(weight[p] for p in positions)
        for p in positions:
            self.stats[side][p]["hero_damage"] += amount * weight[p] / total

    def count_kill(self, side, victim, taker, helpers, weight):
        self.stats[side][taker]["kills"] += 1
        self.stats[OTHER[side]][victim]["deaths"] += 1
        for p in helpers:
            self.stats[side][p]["assists"] += 1
        hp = self.hero_hp()
        share = R.FIGHT_KILLER_SHARE if helpers else 1.0
        self.deal(side, [taker], hp * share, weight)
        if helpers:
            self.deal(side, helpers, hp * (1 - share), weight)

    def chip_damage(self, up, pw):
        """Quem sobrou de cada lado também feriu quem sobrou do outro."""
        for side in SIDES:
            if up[side] and up[OTHER[side]]:
                self.deal(side, up[side], self.hero_hp() * R.FIGHT_CHIP_DAMAGE * len(up[OTHER[side]]), pw[side])

    def open_lane(self, side) -> str:
        """Trilha em que o inimigo de `side` tem menos vida de torre (e barraca). No combate novo, com alguma barraca já
        caída e outra de pé, o ataque grande vai sempre a uma trilha que ainda tem a sua (E2-a, M2)."""
        foe = OTHER[side]
        racks = self.racks[foe] if self.racks else {}
        lanes = list(R.FIGHT_LANES)
        standing = [lane for lane in lanes if racks.get(lane, 0.0) > 0]
        if racks and 0 < len(standing) < len(lanes):
            lanes = standing
        return min(lanes,
                   key=lambda lane: (sum(self.towers[foe][lane]) + racks.get(lane, 0.0), self.rng.random()))

    def push(self, side, lane, amount, spill, limit):
        """Dano nas estruturas inimigas da trilha. `limit`: até onde a fase deixa chegar (1 = só a T1; 3 = torres;
        4 = trono). Sem `spill`, o excesso para na primeira estrutura que cair. Devolve (dano, caídas).
        No combate novo a barraca vem depois da T3 (mesmo limite das torres) e o trono exige a da trilha no chão."""
        foe, fell, dealt = OTHER[side], [], 0.0
        towers = self.towers[foe][lane]
        for i in range(min(limit, len(towers))):
            if amount <= 0:
                return dealt, fell
            if towers[i] <= 0:
                continue
            hit = min(towers[i], amount)
            towers[i] -= hit
            amount -= hit
            dealt += hit
            if towers[i] <= 1e-9:
                towers[i] = 0.0
                fell.append(f"T{i + 1}")
                if not spill:
                    return dealt, fell
        cleared = all(x <= 0 for x in towers)
        if self.racks and limit >= len(towers) and amount > 0 and cleared and self.racks[foe][lane] > 0:
            mult = 1.0 if spill else R.BARRACKS_HG_DAMAGE   # `spill` = ace: ninguém vivo na defesa, dano cheio
            hit = min(self.racks[foe][lane], amount * mult)
            self.racks[foe][lane] -= hit
            amount -= hit / mult
            dealt += hit
            if self.racks[foe][lane] <= 1e-9:
                self.racks[foe][lane] = 0.0
                fell.append(BARRACKS)
                if not spill:
                    return dealt, fell
        if self.racks:
            cleared = cleared and self.racks[foe][lane] <= 0
        if limit > len(towers) and amount > 0 and cleared:
            if self.ancient:
                amount *= self.ancient_mult(side)          # M1: cada barraca caída abre um terço do ancient
            dealt += self.hit_ancient(side, amount, fell, spill)
        return dealt, fell

    def ancient_mult(self, side) -> float:
        """E2-a, M1: n/3 do dano chega ao ancient, n = barracas inimigas caídas."""
        down = sum(x <= 0 for x in self.racks[OTHER[side]].values())
        return down / len(R.FIGHT_LANES)

    def hit_ancient(self, side, amount, fell, spill=False) -> float:
        """Torres do ancient em ordem e, com as duas caídas, o trono. Sem estrutura nova, vai direto ao trono."""
        foe, dealt = OTHER[side], 0.0
        for i, hp in enumerate(self.ancient[foe] if self.ancient else ()):
            if amount <= 1e-9:
                return dealt
            if hp <= 0:
                continue
            mult = R.ANCIENT_HG_TOWER_MULT if self.ancient_high(foe) else 1.0   # high-ground: metade do dano
            hit = min(hp, amount * mult)
            self.ancient[foe][i] -= hit
            amount -= hit / mult
            dealt += hit
            if self.ancient[foe][i] <= 1e-9:
                self.ancient[foe][i] = 0.0
                fell.append(f"A{i + 1}")
                if not spill:
                    return dealt                            # uma torre por golpe, como as torres da trilha
        if amount > 1e-9:
            dealt += self.hit_throne(side, amount, fell)
        return dealt

    def hit_throne(self, side, amount, fell) -> float:
        foe = OTHER[side]
        hit = min(self.throne[foe], amount)
        self.throne[foe] -= hit
        if self.throne[foe] <= 1e-9:
            self.throne[foe] = 0.0
            self.winner = side
            fell.append(THRONE)
        return hit

    def creep_waves(self, alive, phase):
        """Super e mega creeps batendo no trono, do late em diante. Devolve (ondas, estruturas caídas)."""
        if R.power_phase(phase) != "late":
            return [], []
        waves = []
        for side in SIDES:
            lanes = self.super_lanes(side)
            mega = len(lanes) == len(R.FIGHT_LANES)
            if not lanes or (not mega and alive[side] < alive[OTHER[side]]):
                continue
            damage = R.MEGA_WAVE_DAMAGE if mega else R.SUPER_WAVE_DAMAGE * len(lanes)
            if phase == R.SUPERLATE:
                damage *= R.SUPERLATE_WAVE_MULT
            waves.append((side, damage, mega, lanes[0]))
        if len(waves) > 1:                                   # quem tem mais gente viva bate primeiro
            waves.sort(key=lambda w: (-alive[w[0]], self.rng.random()))
        out, fell = [], []
        for side, damage, mega, lane in waves:
            if self.winner:
                break
            down = []
            dealt = self.hit_ancient(side, damage, down)
            out.append({"side": side, "damage": round(dealt, 2), "mega": mega})
            fell += [{"side": OTHER[side], "lane": None if x != BARRACKS else lane, "structure": x} for x in down]
        return out, fell

    def resolve(self, lane, a_pos, b_pos, phase, no_retreat=False):
        if len(self.fights) >= MAX_FIGHTS:
            raise RuntimeError("partida sem fim: revisar as constantes FIGHT_* em rules.py")
        pos = {"A": list(a_pos), "B": list(b_pos)}
        pw = {s: sum(self.power(s, p, phase).pw for p in pos[s]) for s in SIDES}
        for s in SIDES:
            self.pw_total[s] += pw[s]
        factors = ({s: [self.power(s, p, phase, True).factors for p in pos[s]] for s in SIDES}
                   if self.tracing else None)
        self.fight_phase, self.bounties, self.shots, self.counters = phase, [], [], []
        levels = self.eco and {s: [self.eco.level(s, p) for p in R.POSITIONS] for s in SIDES}
        kills = self.fight(lane, pos, phase, no_retreat)
        if self.eco is not None:
            self.eco.fought(pos, phase)
        if phase == "early":                                 # na rota só conta quem estava nela
            alive = {s: sum(self.dead_until[s][p] <= self.t for p in pos[s]) for s in SIDES}
        else:                                                # depois, o time inteiro
            alive = {s: len(self.alive(s)) for s in SIDES}

        push, fell = None, []
        tropa_side = None                                    # TROPA: empurra a estrutura mesmo sem vantagem de vivos
        if self.fx is not None and alive["A"] == alive["B"] and phase != "early":
            troops = {s: self.fx.team(s, "TROPA") for s in SIDES}
            if max(troops.values()) > 0 and troops["A"] != troops["B"]:
                tropa_side = max(troops, key=troops.get)
        if alive["A"] != alive["B"] or tropa_side:
            side = tropa_side or ("A" if alive["A"] > alive["B"] else "B")
            adv = abs(alive["A"] - alive["B"])
            ace = adv > 0 and phase != "early" and min(alive.values()) == 0
            tactic = R.TACTICS[self.state[side].lineup.tactic]
            stat = sum(self.power(side, p, phase).push for p in pos[side]) / len(pos[side])
            amount = adv * (1 + stat / 10 * R.PUSH_STAT_SCALE) * tactic["push_mult"][R.power_phase(phase)]
            if lane == "mid":
                amount *= tactic["mid_lane_weight"]
            if ace:
                amount *= R.FIGHT_ACE_MULT
            amount *= 1 + max(0.0, self.t - R.FIGHT_ESCALATE_AT) / R.FIGHT_ESCALATE_SPAN
            if len(self.super_lanes(side)) == len(R.FIGHT_LANES):
                amount *= R.MEGA_PUSH_MULT
            if self.fx is not None:                          # CERCO (a Crimson do outro lado corta) e TROPA
                siege = self.fx.team(side, "CERCO") - self.fx.anti[OTHER[side]]["ANTI_CERCO"]
                amount *= 1 + max(-0.5, min(0.6, siege))
                amount += R.TROPA_PUSH * self.fx.team(side, "TROPA")
            target = self.open_lane(side) if phase != "early" and (ace or adv >= 3) else lane
            limit = {"early": 1, "mid": 4 if ace else 3, "late": 4}[R.power_phase(phase)]
            dealt, down = self.push(side, target, amount, ace, limit)
            share = {p: max(self.power(side, p, phase).push, 0.0) for p in pos[side]}
            if not sum(share.values()):
                share = {p: 1.0 for p in pos[side]}
            for p, v in share.items():
                self.stats[side][p]["tower_damage"] += dealt * v / sum(share.values())
            push = {"side": side, "lane": target, "damage": _r1(dealt), "ace": ace}
            fell = [{"side": OTHER[side], "lane": None if s.startswith("A") else target, "structure": s} for s in down]
            if self.eco is not None:
                self.eco.towers(side, [int(s[1]) - 1 for s in down if s[0] == "T"], pos[side])
                for s in down:                               # barraca e torre do ancient pagam igual (D7)
                    if s == BARRACKS or s[0] == "A":
                        self.eco.barracks(side, pos[side])
            elif tactic["tower_gold"] and phase in R.FARM_PHASES:
                for _ in (s for s in down if s != THRONE):
                    for p in R.POSITIONS:
                        self.state[side].add_gold(p, tactic["tower_gold"])
        split = None
        if self.fx is not None and self.racks and phase != "early" and not self.winner:
            for side in SIDES:                               # SPLIT: quem está fora da luta empurra outra trilha
                outside = [p for p in self.alive(side) if p not in pos[side]]
                chance = min(0.6, sum(self.cat.item_fx.get(i, {}).get("SPLIT", 0.0)
                                      for p in outside for i in self.held_ids(side, p, phase)))
                others = [x for x in R.FIGHT_LANES if x != lane]
                if chance > 0 and self.rng.random() < chance:
                    target = self.rng.choice(others)
                    dealt, down = self.push(side, target, R.SPLIT_PUSH, False, 3)
                    if dealt > 0:
                        split = {"side": side, "lane": target, "damage": _r1(dealt)}
                        fell += [{"side": OTHER[side], "lane": None if s.startswith("A") else target, "structure": s}
                                 for s in down]
                        if self.eco is not None:
                            self.eco.towers(side, [int(s[1]) - 1 for s in down if s[0] == "T"], outside)
                            for s in down:
                                if s == BARRACKS or s[0] == "A":
                                    self.eco.barracks(side, outside)
                    break
        waves = []
        if self.racks and not self.winner:
            waves, wave_fell = self.creep_waves(alive, phase)
            fell += wave_fell
        self.record(lane, pos, phase, pw, kills, alive, push, fell, factors, levels, waves, split)
        if self.eco is not None and not self.winner:
            self.shop()

    def spent_so_far(self, phase) -> dict:
        """Ouro gasto em itens por lado até aqui, para a estimativa de vitória."""
        if self.eco is None:
            return W.spent(self.shop_log, W.SHOPS_DONE[phase])
        return {s: sum(self.eco.spent[s].values()) for s in SIDES}

    def record(self, lane, pos, phase, pw, kills, alive, push, fell, factors, levels, waves=(), split=None):
        bar = self.bar()
        heroes = {s: " + ".join(self.hero(s, p) for p in pos[s]) for s in SIDES}
        count = {s: sum(k == s for k, *_ in kills) for s in SIDES}
        if push is None:
            who = "ninguém avança"
        elif push["damage"] > 0:
            who = f"{push['side']} empurra {push['damage']:.1f} ({LANE_LABEL[push['lane']]})"
        else:
            who = f"{push['side']} empurra, sem estrutura ao alcance"
        line = (f"[{PHASE_LABEL[phase]}] min {self.t:.0f}, {LANE_LABEL[lane]}: A ({heroes['A']}) {pw['A']:.1f} × "
                f"{pw['B']:.1f} B ({heroes['B']}) | abates A {count['A']} × {count['B']} B"
                f" | vivos {alive['A']} × {alive['B']} → {who} | barra {bar:+.1f}")
        towers = [f for f in fell if f["structure"] != THRONE]
        if towers:
            names = ", ".join("barraca" if f["structure"] == BARRACKS
                              else f"torre {f['structure'][1]} do ancient" if f["structure"][0] == "A"
                              else f["structure"] for f in towers)
            where = next((f" ({LANE_LABEL[f['lane']]})" for f in towers if f["lane"]), "")
            line += f" | {towers[0]['side']} perde {names}{where}"
        for f in towers:
            if f["structure"] == BARRACKS:
                winner = OTHER[f["side"]]
                mega = len(self.super_lanes(winner)) == len(R.FIGHT_LANES)
                line += f" | {winner} com {'mega creeps' if mega else 'super creeps ' + LANE_LABEL[f['lane']]}"
        for w in waves:
            line += f" | onda {'mega' if w['mega'] else 'super'} de {w['side']} tira {w['damage']:.1f} do ancient"
        if self.winner:
            line += f" | TRONO DERRUBADO por {self.winner}"
        for sh in self.shots:
            line += f" | torre {sh['tower']} do ancient de {sh['side']} abate {self.hero(OTHER[sh['side']], sh['victim'])}"
        high = [{"side": s, "at": kind, "on": kind == "barracks" or self.ancient_high(s)}
                for s in SIDES if (kind := self.high_kind(s, lane))]
        self.events.append(line)
        entry = {"seq": len(self.fights) + 1, "t": round(self.t, 2), "phase": phase, "lane": lane,
                 "a": pos["A"], "b": pos["B"], "pw_a": _r1(pw["A"]), "pw_b": _r1(pw["B"]),
                 "kills": [{"side": k, "victim": v, "killer": by, "assists": h,
                            **(self.bounties[i] if self.eco is not None else {})}
                           for i, (k, v, by, h) in enumerate(kills)],
                 "alive": dict(alive),
                 "dead": {s: [p for p in R.POSITIONS if self.dead_until[s][p] > self.t] for s in SIDES},
                 "push": push, "fell": fell, "hp": self.snapshot(), "bar": _r1(bar),
                 **({} if levels is None else {"levels": levels}),
                 **({"waves": list(waves)} if waves else {}),
                 **({"shots": list(self.shots)} if self.shots else {}),
                 **({"counters": list(self.counters)} if self.counters else {}),
                 **({"fx": list(self.fx.events)} if self.fx is not None and self.fx.events else {}),
                 **({"split": split} if split else {}),
                 **({} if self.eco is None else {"farm": self.eco.farm_view()}),
                 **({"high": high} if high else {})}
        for s in SIDES:
            self.kill_total[s] += count[s]
            self.win_power[s] += entry["pw_a" if s == "A" else "pw_b"]
        entry["win"] = W.estimate(phase, W.features(
            entry["hp"], self.kill_total, entry["dead"], self.spent_so_far(phase), self.win_power))
        self.win_last = (entry["hp"], entry["dead"], dict(self.kill_total), dict(self.win_power))
        self.fights.append(entry)
        if self.tracing:
            self.emit("luta", phase, f"{LANE_LABEL[lane]} {len(pos['A'])}x{len(pos['B'])}: abates {count['A']} × "
                      f"{count['B']} → {who}", {**entry, "heroes": factors})
            if self.winner:
                self.emit("trono", phase, f"Trono derrubado por {self.winner}", {"winner": self.winner, "bar": bar})

    # --- partida ----------------------------------------------------------
    def phase_at(self, t) -> str:
        """Fase do relógio depois do early."""
        if t < R.FIGHT_MID_END:
            return "mid"
        return R.SUPERLATE if self.cat.combat_v2 and t >= R.FIGHT_V2_LATE_END else "late"

    def play(self) -> FightResult:
        v2 = self.cat.combat_v2
        early_end = R.FIGHT_V2_EARLY_END if v2 else R.FIGHT_EARLY_END
        if v2:
            self.shop()
        else:
            self.run_shop(None)
        for _ in range(R.FIGHT_V2_EARLY_ROUNDS if v2 else R.FIGHT_EARLY_ROUNDS):
            if v2:
                self.eco.advance(self.t)
                self.shop()
            for lane, pos in R.FIGHT_LANES.items():
                self.resolve(lane, pos["A"], pos["B"], "early")
            self.t += R.FIGHT_STEP["early"]
        self.close_phase("early")
        self.t = max(self.t, early_end)

        lanes, current = list(R.FIGHT_LANES), "mid"
        while not self.winner:
            phase = self.phase_at(self.t)
            while current != phase:                           # fecha as fases que o relógio deixou para trás
                self.close_phase(current)
                current = R.MATCH_PHASES[R.MATCH_PHASES.index(current) + 1]
            if self.eco is not None:
                self.eco.advance(self.t)
                self.fight_phase = phase
                self.shop()
            up = {s: self.alive(s) for s in SIDES}
            if up["A"] and up["B"]:                           # um time todo morto: só o relógio anda
                forced = self.t >= R.FIGHT_FORCE_AT
                if forced:
                    size = len(R.POSITIONS)
                else:
                    sizes, weights = zip(*(R.FIGHT_V2_SUPER_SIZES if phase == R.SUPERLATE else R.FIGHT_SIZES[phase]))
                    size = self.rng.choices(sizes, weights)[0]
                a = self.rng.sample(up["A"], min(size, len(up["A"])))
                b = self.rng.sample(up["B"], min(size, len(up["B"])))
                self.resolve(self.rng.choice(lanes), sorted(a), sorted(b), phase, forced)
            if not self.winner:
                self.t += R.FIGHT_V2_SUPER_STEP if phase == R.SUPERLATE else R.FIGHT_STEP[phase]
        return self.result()

    def result(self) -> FightResult:
        phase = self.fights[-1]["phase"]
        bar = self.bar()
        self.bar_after_phase[phase] = bar
        self.emit("resultado", phase, f"{self.winner} venceu (throne) no {PHASE_LABEL[phase].lower()}",
                  {"winner": self.winner, "reason": THRONE, "ended_phase": phase, "bar": bar,
                   "pw_total": dict(self.pw_total)})
        bought = {s: {p: {k: sorted(v) for k, v in o.items()} for p, o in self.state[s].owned.items()}
                  for s in SIDES}
        heroes = {s: [{"pos": slot.position, "id": slot.hero_id, "hero": self.cat.heroes[slot.hero_id].name,
                       "rarity": slot.hero_rarity,          # só para a tela (PLAN-DOTA86-074 A7): não entra em conta nenhuma
                       "items": {self.cat.items[i.item_id].name: i.rarity for i in (*slot.starting, *slot.mid_items, *slot.items)}}
                      for slot in self.state[s].lineup.slots] for s in SIDES}
        stats = {s: [{"pos": p, "kills": x["kills"], "deaths": x["deaths"], "assists": x["assists"],
                      "hero_damage": round(x["hero_damage"]), "tower_damage": _r1(x["tower_damage"]),
                      "gold": round(self.state[s].earned[p]),
                      **({} if self.eco is None else self.eco.totals(s, p))}
                     for p, x in self.stats[s].items()] for s in SIDES}
        return FightResult(self.winner, THRONE, phase, bar, self.pw_total, [], self.events, bought,
                           {s: dict(self.state[s].earned) for s in SIDES}, self.bar_after_phase, self.shops_done,
                           self.seed, self.shop_log, self.tr,
                           minutes=self.t, fights=self.fights, heroes=heroes, stats=stats,
                           win={"start": W.estimate(*W.replay_features({"events": [], "shops": []})["start"]),
                                "shops": self.win_shops},
                           buys=None if self.eco is None else self.eco.buys,
                           expired=None if self.eco is None else self.eco.expired)


def play_fight_match(catalog: Catalog, a: Lineup, b: Lineup, seed: int | None = None,
                     trace: bool = False) -> FightResult:
    """Resolve a partida por lutas. Mesma assinatura de match.play_match; não altera os decks."""
    catalog.validate_lineup(a)
    catalog.validate_lineup(b)
    return _Game(catalog, a, b, seed, trace).play()
