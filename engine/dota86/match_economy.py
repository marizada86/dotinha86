"""Economia do combate novo (PLAN-DOTA86-075 §4 e §4A, SPEC-DOTA86-075-C). Só vale com `catalog.combat_v2`.

Ouro e XP correm com o relógio: passivo para todos, creeps só para quem está livre na trilha. Abates, torres e compras
acontecem nos confrontos. Nada aqui sorteia: as mesmas lutas dão sempre a mesma economia.
"""
from __future__ import annotations

from bisect import bisect_right

from . import rules as R
from .builds import sales_by_target, slot_problems
from .shops import next_purchase

SIDES = ("A", "B")
OTHER = {"A": "B", "B": "A"}
GOLD_SOURCES = ("passive", "creeps", "kills", "assists", "towers", "tactic")


def level_of(xp: float) -> int:
    return bisect_right(R.XP_TABLE, xp + 1e-6)


def level_mult(level: int) -> float:
    """Quanto o nível multiplica o poder (D23): 2% por nível e 4% por grau de ultimate."""
    return 1 + R.LEVEL_POWER * level + R.ULT_POWER * sum(level >= x for x in R.ULT_LEVELS)


def lane_creeps(t: float, super_creeps: bool = False) -> tuple[float, float]:
    """(ouro por last hit, XP por minuto) de uma trilha no minuto `t`. Super e mega creeps não crescem."""
    table = R.SUPER_CREEPS if super_creeps else R.CREEPS
    steps = 0 if super_creeps else int(t // R.CREEP_GROWTH_EVERY)
    gold = xp = count = 0.0
    for kind, n in (("melee", R.WAVE_MELEE), ("ranged", R.WAVE_RANGED), ("siege", 1 / R.SIEGE_EVERY)):
        base_gold, growth, base_xp = table.get(kind, R.CREEPS[kind])
        gold += n * (base_gold + growth * steps)
        xp += n * base_xp
        count += n
    return gold / count, xp * R.WAVES_PER_MIN


def streak_bonus(streak: int) -> float:
    """Bônus de quem derruba um herói com `streak` abates sem morrer."""
    if streak < min(R.STREAK_GOLD):
        return 0.0
    return R.STREAK_GOLD[min(streak, max(R.STREAK_GOLD))]


def lane_groups(phase: str, free) -> list[tuple[int | None, tuple[int, ...]]]:
    """As três trilhas de um time: (quem faz os last hits, quem divide a XP). `free` = posições livres, em ordem."""
    if phase == "early":
        out = []
        for group in R.EARLY_LANE_GROUPS:                    # 1 antes do 5; o 2 sozinho; 3 antes do 4
            here = tuple(p for p in group if p in free)
            out.append((here[0] if here else None, here))
        return out
    free = sorted(free)
    farmers, extra = free[:3], free[3:]
    lanes = [[p] for p in farmers] + [[] for _ in range(3 - len(farmers))]
    for p, lane in zip(extra, (2, 1)):                       # acompanham o 3º e depois o 2º, preservando o carry
        lanes[lane].append(p)
    return [(here[0] if here else None, tuple(here)) for here in lanes]


class Economy:
    """Estado econômico de uma partida. `game` é a partida por lutas (fights._Game)."""

    def __init__(self, game):
        self.game = game
        self.cat = game.cat
        self.t = 0.0
        self.first_blood = False
        self.buys: list[dict] = []
        self._ignored: dict = {}                              # itens fora das regras: a build não muda na partida
        self.skipped: list[dict] = []
        positions = R.POSITIONS
        start = float(R.STARTING_GOLD)
        self.reliable = {s: {p: 0.0 for p in positions} for s in SIDES}
        self.unreliable = {s: {p: start for p in positions} for s in SIDES}
        self.xp = {s: {p: 0.0 for p in positions} for s in SIDES}
        self.lh = {s: {p: 0.0 for p in positions} for s in SIDES}
        self.streak = {s: {p: 0 for p in positions} for s in SIDES}
        self.busy_until = {s: {p: 0.0 for p in positions} for s in SIDES}
        self.income = {s: {p: dict.fromkeys(GOLD_SOURCES, 0.0) for p in positions} for s in SIDES}
        self.lost = {s: {p: 0.0 for p in positions} for s in SIDES}
        self.spent = {s: {p: 0.0 for p in positions} for s in SIDES}
        self.sold = {s: {p: 0.0 for p in positions} for s in SIDES}     # ouro recebido por vendas
        self._sales: dict = {}
        self.expired: list[dict] = []
        self._consumed = False                                           # os consumíveis acabam uma vez só
        self._farm_cache: dict = {}                                      # bônus de FARM por herói; zera a cada compra

    # --- contas -----------------------------------------------------------
    def level(self, side, pos) -> int:
        return level_of(self.xp[side][pos])

    def pocket(self, side, pos) -> float:
        return self.reliable[side][pos] + self.unreliable[side][pos]

    def net_worth(self, side, pos) -> float:
        """Patrimônio: ouro no bolso mais o preço dos itens no inventário."""
        return self.pocket(side, pos) + sum(self.cat.items[i].cost for i in self.game.state[side].held[pos])

    def earn(self, side, pos, amount: float, source: str) -> None:
        (self.reliable if source == "passive" else self.unreliable)[side][pos] += amount
        self.income[side][pos][source] += amount
        self.game.state[side].earned[pos] += amount

    # --- relógio ----------------------------------------------------------
    def clock_phase(self, t: float) -> str:
        return "early" if t < R.FIGHT_V2_EARLY_END else self.game.phase_at(t)

    def advance(self, until: float) -> None:
        """Passivo, creeps e XP do minuto atual até `until`, cortando onde alguém volta a ficar livre ou a regra muda."""
        while self.t < until - 1e-9:
            end = until
            marks = [R.FIGHT_V2_EARLY_END, R.FIGHT_MID_END, R.FIGHT_V2_LATE_END,
                     (int(self.t / R.CREEP_GROWTH_EVERY + 1e-9) + 1) * R.CREEP_GROWTH_EVERY]
            marks += [x for s in SIDES for x in self.busy_until[s].values()]
            for mark in marks:
                if self.t + 1e-9 < mark < end:
                    end = mark
            self._segment(self.t, end)
            self.t = end

    def _segment(self, a: float, b: float) -> None:
        dt = b - a
        phase = self.clock_phase(a)
        bar = self.game.bar()
        behind = "B" if bar > 0 else ("A" if bar < 0 else None)
        for side in SIDES:
            lineup = self.game.state[side].lineup
            tactic = R.TACTICS[lineup.tactic]["gold_mult"].get(R.power_phase(phase), 1.0)
            comeback = R.COMEBACK_GOLD_MULT if side == behind else 1.0
            for p in R.POSITIONS:
                self.earn(side, p, R.PASSIVE_GOLD * dt, "passive")
                self.xp[side][p] += R.PASSIVE_XP * dt
            free = [p for p in R.POSITIONS if self.busy_until[side][p] <= a + 1e-9]
            for index, (farmer, group) in enumerate(lane_groups(phase, free)):
                if farmer is None:
                    continue
                gold, xp = lane_creeps(a, self.game.super_creeps(side, index))
                last_hits = R.LH_PER_MIN[phase] * dt * self.lane_counter(side, phase, index, farmer) * self.farm_weight(side, farmer)[0]
                hero = self.cat.heroes[lineup.slot(farmer).hero_id]
                self.lh[side][farmer] += last_hits
                self.earn(side, farmer, last_hits * gold * hero.farm * tactic * comeback
                          * (1 + self.farm_bonus(side, farmer, phase)), "creeps")
                for p in group:
                    self.xp[side][p] += xp * dt / len(group) * self.farm_weight(side, p)[1]

    # --- lutas, torres ----------------------------------------------------
    def fought(self, positions: dict, phase: str) -> None:
        """Quem lutou fica um tempo fora da trilha; quem morreu soma o tempo até voltar (D15)."""
        if phase == "early":
            away = R.FARM_AWAY["lane"]
        else:
            away = R.FARM_AWAY["teamfight" if max(map(len, positions.values())) >= 4 else "skirmish"]
        for side in SIDES:
            for p in positions[side]:
                back = max(self.game.t, self.game.dead_until[side][p])
                self.busy_until[side][p] = max(self.busy_until[side][p], back + away)

    def kill(self, side, victim, taker, helpers, lane) -> dict:
        """Paga um abate de `side` sobre o herói `victim` do outro lado. Devolve o que aconteceu, para o replay."""
        foe = OTHER[side]
        level, worth, victim_xp = self.level(foe, victim), self.net_worth(foe, victim), self.xp[foe][victim]
        ended = self.streak[foe][victim]
        first, self.first_blood = not self.first_blood, True
        party = [taker, *helpers]
        bounty = R.KILL_GOLD_BASE + R.KILL_GOLD_PER_LEVEL * level + streak_bonus(ended)
        if first:
            bounty += R.FIRST_BLOOD_GOLD
        self.earn(side, taker, bounty, "kills")
        tactic = R.TACTICS[self.game.state[side].lineup.tactic]
        if lane == "mid" and tactic["mid_gold_bonus"]:
            self.earn(side, taker, bounty * tactic["mid_gold_bonus"], "tactic")
        assist = R.ASSIST_GOLD_BASE + (R.ASSIST_GOLD_SHARED + worth * R.ASSIST_NET_WORTH) / len(party)
        xp = (R.KILL_XP_BASE + R.KILL_XP_SHARE * victim_xp) / len(party)
        for p in party:
            self.earn(side, p, assist, "assists")
            self.xp[side][p] += xp
        lost = min(self.unreliable[foe][victim], worth / R.DEATH_NET_WORTH_DIVISOR)
        self.unreliable[foe][victim] -= lost
        self.lost[foe][victim] += lost
        self.streak[foe][victim] = 0
        self.streak[side][taker] += 1
        gold = self.income_of_kill(bounty, assist, tactic, lane)
        return {"gold": round(gold), "assist": round(assist), "xp": round(xp), "lost": round(lost),
                "first": first, "streak": ended if streak_bonus(ended) else 0}

    def tower_death(self, foe, victim) -> None:
        """Herói de `foe` abatido pela torre do ancient: perde ouro e a sequência, e ninguém ganha o abate."""
        worth = self.net_worth(foe, victim)
        lost = min(self.unreliable[foe][victim], worth / R.DEATH_NET_WORTH_DIVISOR)
        self.unreliable[foe][victim] -= lost
        self.lost[foe][victim] += lost
        self.streak[foe][victim] = 0

    @staticmethod
    def income_of_kill(bounty, assist, tactic, lane) -> float:
        """Total de ouro de quem matou, como a tela mostra."""
        return bounty * (1 + (tactic["mid_gold_bonus"] if lane == "mid" else 0.0)) + assist

    def towers(self, side, fell, positions) -> None:
        """Torres derrubadas por `side`: quem tem mais push leva a parte de quem bate; os outros, a de aliado."""
        if not fell:
            return
        hitter = max(positions, key=lambda p: (self.game.power(side, p, self.game.fight_phase).push, -p))
        tactic = R.TACTICS[self.game.state[side].lineup.tactic]
        for index in fell:                                   # 0 a 2: T1 a T3
            own, ally = R.TOWER_GOLD[index]
            for p in R.POSITIONS:
                self.earn(side, p, own if p == hitter else ally, "towers")
                if tactic["tower_gold"]:
                    self.earn(side, p, tactic["tower_gold"], "tactic")

    def barracks(self, side, positions) -> None:
        """Barraca derrubada: todo herói do time ganha; quem tem mais push ganha também o extra do último golpe."""
        hitter = max(positions, key=lambda p: (self.game.power(side, p, self.game.fight_phase).push, -p))
        last_hit, each = R.BARRACKS_GOLD
        for p in R.POSITIONS:
            self.earn(side, p, each + (last_hit if p == hitter else 0), "towers")

    # --- compra -----------------------------------------------------------
    def shop(self) -> set:
        """Cada herói compra, na ordem das listas já abertas, tudo o que o ouro paga agora.

        Devolve os (lado, posição) cujo inventário mudou."""
        game = self.game
        self._farm_cache.clear()
        phase = self.clock_phase(game.t)
        lists = ["starting"]
        if phase != "early":
            lists.append("mid_items")
        if R.power_phase(phase) == "late":
            lists.append("items")
        changed: set = set()
        if phase != "early" and not self._consumed:
            self._consumed = True
            changed |= self._expire()
        for side in SIDES:
            state = game.state[side]
            for slot in state.lineup.slots:
                if self._buy(side, state, slot, lists):
                    changed.add((side, slot.position))
        return changed

    def _leave(self, state, slot, item_id) -> None:
        """Tira o item do inventário; ele continua contando como comprado (durabilidade)."""
        pos = slot.position
        state.held[pos].remove(item_id)
        for queue in R.BUILD_LISTS:
            for i in state.owned[pos][queue] - state.gone[pos][queue]:
                if getattr(slot, queue)[i].item_id == item_id:
                    state.gone[pos][queue].add(i)
                    return

    def _expire(self) -> set:
        changed = set()
        for side in SIDES:
            state = self.game.state[side]
            for slot in state.lineup.slots:
                for item_id in [x for x in state.held[slot.position] if x in R.CONSUMABLES]:
                    self._leave(state, slot, item_id)
                    changed.add((side, slot.position))
                    self.expired.append({"after": len(self.game.fights), "t": round(self.game.t, 2), "side": side,
                                         "pos": slot.position, "item": self.cat.items[item_id].name})
        return changed

    def _buy(self, side, state, slot, lists) -> bool:
        pos = slot.position
        if (side, pos) not in self._ignored:
            self._ignored[side, pos] = slot_problems(self.cat, slot)
            self._sales[side, pos] = sales_by_target(self.cat, slot)
        ignored, sales = self._ignored[side, pos], self._sales[side, pos]
        held, changed = state.held[pos], False
        for lst in lists:
            queue = getattr(slot, lst)
            while state.next_idx[pos][lst] < len(queue):
                index = state.next_idx[pos][lst]
                inst = queue[index]
                if index in ignored.get(lst, ()):
                    state.next_idx[pos][lst] += 1
                    continue
                if inst.durability <= 0:
                    self.skipped.append({"side": side, "pos": pos, "item": self.cat.items[inst.item_id].name})
                    state.next_idx[pos][lst] += 1
                    continue
                cost, consumed, sold, value, fits = next_purchase(self.cat, inst.item_id, held, sales)
                if not fits or self.pocket(side, pos) + value < cost:
                    return changed                            # sem espaço ou sem ouro: guarda, e o resto espera
                for item_id in sold:                          # a venda só acontece junto da compra
                    self._leave(state, slot, item_id)
                self.unreliable[side][pos] += value
                self.sold[side][pos] += value
                for base in consumed:
                    held.remove(base)
                held.append(inst.item_id)
                self._pay(side, pos, cost)
                state.owned[pos][lst].add(index)
                state.next_idx[pos][lst] += 1
                changed = True
                self.buys.append({"after": len(self.game.fights), "t": round(self.game.t, 2), "side": side,
                                  "pos": pos, "item": self.cat.items[inst.item_id].name, "cost": round(cost),
                                  "replaces": [self.cat.items[x].name for x in consumed],
                                  **({"sold": [self.cat.items[x].name for x in sold], "value": value}
                                     if sold else {})})
        return changed

    def _pay(self, side, pos, cost: float) -> None:
        """Gasta primeiro o ouro que a morte leva."""
        part = min(self.unreliable[side][pos], cost)
        self.unreliable[side][pos] -= part
        self.reliable[side][pos] -= cost - part
        self.spent[side][pos] += cost

    # --- resumo -----------------------------------------------------------
    def farm_weight(self, side, pos) -> tuple[float, float]:
        """PLAN-077 N1: (peso de last hits, peso de XP) do herói. 1,0 e 1,0 com a chave desligada."""
        if not self.cat.farm_profile:
            return 1.0, 1.0
        lh, xp = self.cat.farm_profile.get(self.game.state[side].lineup.slot(pos).hero_id, (1.0, 1.0))
        return lh * R.LH_POS_WEIGHT[pos], xp

    def farm_bonus(self, side, farmer, phase) -> float:
        """Lote H, FARM: mais ouro por last hit a quem leva Radiance, Battle Fury, Soul Ring e afins."""
        if not self.cat.item_fx:
            return 0.0
        key = (side, farmer, R.power_phase(phase))
        if key not in self._farm_cache:
            self._farm_cache[key] = sum(self.cat.item_fx.get(i, {}).get("FARM", 0.0)
                                        for i in self.game.held_ids(side, farmer, phase))
        return self._farm_cache[key]

    def lane_counter(self, side, phase, index, farmer) -> float:
        """Lote F: na rota (early), quem tem vantagem sobre um adversário da trilha faz 10% a mais de last hits."""
        if phase != "early" or not self.cat.counters:
            return 1.0
        lane = R.FARM_LANES[side][index]
        mine = self.game.state[side].lineup.slot(farmer).hero_id
        foe = OTHER[side]
        for q in R.FIGHT_LANES[lane][foe]:
            if (mine, self.game.state[foe].lineup.slot(q).hero_id) in self.cat.counters:
                return R.COUNTER_LH_MULT
        return 1.0

    def farm_view(self) -> dict:
        """E3-a: o farm do momento para o replay: last hits, patrimônio e XP de cada herói (inteiros) e, por trilha e
        lado, quem está farmando e como estão os creeps (normal, super ou mega). Só leitura."""
        game = self.game
        phase = self.clock_phase(game.t)
        out = {"lh": {}, "gold": {}, "xp": {}, "cash": {}, "lanes": {lane: {} for lane in R.FIGHT_LANES}}
        for side in SIDES:
            out["lh"][side] = [round(self.lh[side][p]) for p in R.POSITIONS]
            out["gold"][side] = [round(self.net_worth(side, p)) for p in R.POSITIONS]
            out["xp"][side] = [round(self.xp[side][p]) for p in R.POSITIONS]
            out["cash"][side] = [round(self.pocket(side, p)) for p in R.POSITIONS]
            free = [p for p in R.POSITIONS if self.busy_until[side][p] <= game.t + 1e-9 and game.dead_until[side][p] <= game.t + 1e-9]
            mega = game.racks is not None and len(game.super_lanes(OTHER[side])) == len(R.FIGHT_LANES)
            for index, (farmer, _) in enumerate(lane_groups(phase, free)):
                lane = R.FARM_LANES[side][index]
                kind = "mega" if mega else "super" if game.super_creeps(side, index) else "normal"
                out["lanes"][lane][side] = {"farmer": farmer, "creeps": kind}
        return out

    def totals(self, side, pos) -> dict:
        return {"level": self.level(side, pos), "xp": round(self.xp[side][pos]), "lh": round(self.lh[side][pos]),
                "gold_by": {k: round(v) for k, v in self.income[side][pos].items()},
                "lost": round(self.lost[side][pos]), "spent": round(self.spent[side][pos]),
                "sold": round(self.sold[side][pos]),
                "left": round(self.pocket(side, pos))}
