"""Partida por lutas até um trono cair (SPEC-DOTA86-022, critérios F1 a F6). Só funcionamento, sem equilíbrio."""
import copy
import json
import random
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match, pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.achievements import is_comeback  # noqa: E402
from dota86.builders import random_lineup  # noqa: E402
from dota86.durability import consume_after_match  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402

CAT = load_catalog()
STRUCTURES = ("T1", "T2", "T3", "throne")


def pairs(n=120):
    rng = random.Random(8622)
    for i in range(n):
        a = random_lineup(CAT, rng)
        b = pve.stage_bot(CAT, 1 + i % pve.STAGE_COUNT) if i % 3 == 0 else random_lineup(CAT, rng)
        yield i, a, b


def matches(n=120, **kw):
    for i, a, b in pairs(n):
        yield play_fight_match(CAT, a, b, seed=500 + i, **kw)


class ComebackAndManualTests(unittest.TestCase):
    def test_comeback_reads_structure_advantage(self):
        """Virada no late (SPEC-DOTA86-030): a barra das lutas é a vantagem em dano de estruturas."""
        found = 0
        for r in matches(400):
            if is_comeback(r.bar_after_phase, r.winner, r.winner):
                sign = 1 if r.winner == "A" else -1
                self.assertLess(r.bar_after_phase["early"] * sign, 0)
                found += 1
        self.assertGreater(found, 0)                # a conquista continua possível

    def test_manual_says_which_engine_is_on(self):
        from dota86 import manual
        self.assertEqual(manual.numbers()["fights_on"], 1)
        with mock.patch.object(R, "MATCH_ENGINE", "duels"):
            self.assertEqual(manual.numbers()["fights_on"], 0)


def fresh_hp():
    return {s: {**{lane: list(R.FIGHT_TOWER_HP) for lane in R.FIGHT_LANES}, "throne": R.FIGHT_THRONE_HP}
            for s in "AB"}


class StatsTest(unittest.TestCase):
    def test_stats_match_the_kills(self):
        """PLAN-DOTA86-030: todo abate tem assassino e vítima, e os totais batem com eles."""
        for res in matches(40):
            rp = res.replay()
            kills = {(s, p): 0 for s in "AB" for p in R.POSITIONS}
            deaths, assists = dict(kills), dict(kills)
            for f in rp["events"]:
                for k in f["kills"]:
                    side, foe = k["side"], "B" if k["side"] == "A" else "A"
                    team = f["a"] if side == "A" else f["b"]
                    self.assertIn(k["killer"], team)
                    self.assertNotIn(k["killer"], k["assists"])
                    self.assertTrue(set(k["assists"]) <= set(team))
                    kills[side, k["killer"]] += 1
                    deaths[foe, k["victim"]] += 1
                    for p in k["assists"]:
                        assists[side, p] += 1
            for s in "AB":
                for row in rp["stats"][s]:
                    key = s, row["pos"]
                    self.assertEqual((row["kills"], row["deaths"], row["assists"]),
                                     (kills[key], deaths[key], assists[key]))
                    self.assertGreaterEqual(row["hero_damage"], 0)
                    self.assertGreaterEqual(row["gold"], R.STARTING_GOLD)
            dealt = sum(f["push"]["damage"] for f in rp["events"] if f["push"])
            self.assertAlmostEqual(sum(r["tower_damage"] for s in "AB" for r in rp["stats"][s]), dealt, delta=3.0)

    def test_damage_does_not_change_the_result(self):
        _, a, b = next(pairs(1))
        base = play_fight_match(CAT, a, b, seed=3).replay()
        with mock.patch.object(R, "FIGHT_HERO_HP", 9.0), mock.patch.object(R, "FIGHT_CHIP_DAMAGE", 0.0):
            other = play_fight_match(CAT, a, b, seed=3).replay()
        self.assertEqual(base["events"], other["events"])


class SwitchTest(unittest.TestCase):
    def test_fights_is_the_default(self):
        self.assertEqual(R.MATCH_ENGINE, "fights")
        _, a, b = next(pairs(1))
        self.assertEqual(play_match(CAT, a, b, seed=1).replay()["version"], 2)

    @mock.patch.object(R, "MATCH_ENGINE", "duels")
    def test_duels_still_work(self):
        _, a, b = next(pairs(1))
        res = play_match(CAT, a, b, seed=1)
        self.assertEqual(res.replay()["version"], 1)
        self.assertTrue(res.duels)

    def test_switch_routes_play_match(self):
        _, a, b = next(pairs(1))
        with mock.patch.object(R, "MATCH_ENGINE", "fights"):
            res = play_match(CAT, a, b, seed=7)
        self.assertEqual(res.replay(), play_fight_match(CAT, a, b, seed=7).replay())
        self.assertEqual(res.replay()["version"], 2)


class FightMatchTest(unittest.TestCase):
    def assert_throne(self, res):
        loser = "B" if res.winner == "A" else "A"
        last = res.fights[-1]
        self.assertEqual(res.reason, "throne")
        self.assertEqual(last["hp"][loser]["throne"], 0)
        self.assertGreater(last["hp"][res.winner]["throne"], 0)
        self.assertEqual(res.bar, R.PUSH_LIMIT if res.winner == "A" else -R.PUSH_LIMIT)
        self.assertEqual(res.bar_after_phase[res.ended_phase], res.bar)
        self.assertEqual(last["phase"], res.ended_phase)
        self.assertEqual(sum("TRONO DERRUBADO" in x for x in res.log), 1)

    def test_f2_every_match_ends_by_throne(self):
        for res in matches():
            self.assert_throne(res)

    def test_f2_extreme_settings_still_end(self):
        with mock.patch.object(R, "FIGHT_RETREAT", 1.0):        # sempre fugir
            for res in matches(30):
                self.assert_throne(res)
        _, a, _ = next(pairs(1))
        for seed in range(30):                                   # poderes iguais: o mesmo deck dos dois lados
            self.assert_throne(play_fight_match(CAT, a, copy.deepcopy(a), seed=seed))

    def test_f3_deterministic_and_lineups_untouched(self):
        for i, a, b in pairs(30):
            before = (copy.deepcopy(a), copy.deepcopy(b))
            for seed in (None, 900 + i):
                one = play_fight_match(CAT, a, b, seed=seed)
                two = play_fight_match(CAT, a, b, seed=seed)
                self.assertEqual((one.replay(), one.log, one.bought, one.gold_earned),
                                 (two.replay(), two.log, two.bought, two.gold_earned))
            self.assertEqual((a, b), before)

    def test_f4_structures(self):
        for res in matches():
            hp = fresh_hp()
            for ev in res.fights:
                for side in "AB":
                    for lane in R.FIGHT_LANES:
                        for old, new in zip(hp[side][lane], ev["hp"][side][lane]):
                            self.assertLessEqual(new, old + 1e-9)             # nunca recupera
                    self.assertLessEqual(ev["hp"][side]["throne"], hp[side]["throne"] + 1e-9)
                    if ev["hp"][side]["throne"] < R.FIGHT_THRONE_HP:          # trono: três torres da trilha no chão
                        self.assertTrue(any(not any(ev["hp"][side][lane]) for lane in R.FIGHT_LANES))
                        if ev["phase"] == "mid" and ev["hp"][side]["throne"] < hp[side]["throne"]:
                            self.assertTrue(ev["push"]["ace"])
                    if ev["phase"] == "early":
                        for lane in R.FIGHT_LANES:
                            self.assertEqual(ev["hp"][side][lane][1:], list(R.FIGHT_TOWER_HP[1:]))
                for f in ev["fell"]:
                    self.assertIn(f["structure"], STRUCTURES)
                hp = ev["hp"]

    def test_f5_alive_and_push(self):
        for res in matches():
            until = {s: {p: 0.0 for p in R.POSITIONS} for s in "AB"}
            for ev in res.fights:
                down = {s: {p for p in R.POSITIONS if until[s][p] > ev["t"] + 0.01} for s in "AB"}
                for side, key in (("A", "a"), ("B", "b")):
                    self.assertTrue(ev[key])
                    self.assertFalse(down[side] & set(ev[key]), "morto não luta")
                for k in ev["kills"]:
                    loser = "B" if k["side"] == "A" else "A"
                    self.assertIn(k["victim"], ev["a" if loser == "A" else "b"])
                    self.assertNotIn(k["victim"], down[loser])
                    down[loser].add(k["victim"])
                    until[loser][k["victim"]] = (ev["t"] + R.FIGHT_RESPAWN_BASE
                                                 + ev["t"] * R.FIGHT_RESPAWN_PER_MIN)
                for side, key in (("A", "a"), ("B", "b")):
                    self.assertEqual(set(ev["dead"][side]), down[side])
                    pool = ev[key] if ev["phase"] == "early" else R.POSITIONS
                    self.assertEqual(ev["alive"][side], len([p for p in pool if p not in down[side]]))
                a, b = ev["alive"]["A"], ev["alive"]["B"]
                if a == b:
                    self.assertIsNone(ev["push"])
                    self.assertEqual(ev["fell"], [])
                else:
                    self.assertEqual(ev["push"]["side"], "A" if a > b else "B")
                    self.assertGreaterEqual(ev["push"]["damage"], 0)

    def test_f6_bought_feeds_durability(self):
        for i, a, b in pairs(20):
            res = play_fight_match(CAT, a, b, seed=i)
            for side, lineup in (("A", a), ("B", b)):
                worn = copy.deepcopy(lineup)
                consume_after_match(worn, res.bought[side])
                spent = sum(x.durability - y.durability for s, w in zip(lineup.slots, worn.slots)
                            for lst in ("starting", "items")
                            for x, y in zip(getattr(s, lst), getattr(w, lst)))
                bought = sum(len(v) for by_list in res.bought[side].values() for v in by_list.values())
                self.assertEqual(spent, bought * R.DURABILITY_PER_MATCH)

    def test_replay_log_and_trace(self):
        for i, a, b in pairs(30):
            plain = play_fight_match(CAT, a, b, seed=i)
            traced = play_fight_match(CAT, a, b, seed=i, trace=True)
            self.assertEqual(plain.trace, [])
            self.assertEqual((plain.replay(), plain.log, plain.bought, plain.gold_earned),
                             (traced.replay(), traced.log, traced.bought, traced.gold_earned))
            json.dumps(plain.replay())
            json.dumps(traced.trace)
            fights = [x for x in plain.log if not x.startswith("[LOJA")]
            self.assertEqual(len(fights), len(plain.fights))
            for line, ev in zip(fights, plain.fights):               # o que a tela de texto atual lê
                self.assertRegex(line, r"^\[(EARLY|MID|LATE)\] ")
                self.assertRegex(line, r"barra [+-]\d+\.\d")
                side = ev["push"]["side"] if ev["push"] else None
                self.assertEqual("→ A empurra" in line, side == "A")
                self.assertEqual("→ B empurra" in line, side == "B")
            self.assertEqual(len([e for e in traced.trace if e["type"] == "luta"]), len(plain.fights))
            self.assertEqual(traced.trace[-1]["type"], "resultado")


if __name__ == "__main__":
    unittest.main()
