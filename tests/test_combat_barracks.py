"""Barracas, super creeps e mega creeps (SPEC-DOTA86-075-E)."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.fights import _Game, play_fight_match  # noqa: E402
from dota86.match_economy import lane_creeps  # noqa: E402
from dota86.replay_view import swap_sides  # noqa: E402
from fight_match import sample  # noqa: E402

ON = load_catalog(combat_v2=True)
OFF = load_catalog(combat_v2=False)
LANES = list(R.FIGHT_LANES)


def game(catalog=ON, seed=1):
    (_, a), (_, b) = sample(catalog, seed)
    return _Game(catalog, a, b, seed, False)


def open_lane(g, side, lane, racks=True):
    """Derruba as torres (e a barraca) de `side` numa trilha."""
    g.towers[side][lane] = [0.0, 0.0, 0.0]
    if racks:
        g.racks[side][lane] = 0.0


class StructureTests(unittest.TestCase):
    def test_barracks_stand_between_t3_and_the_throne(self):
        g = game()
        open_lane(g, "B", "mid", racks=False)
        dealt, fell = g.push("A", "mid", 100, True, 3)                  # no mid sem o time morto: só até a barraca
        self.assertEqual((fell, dealt), (["barracks"], R.FIGHT_BARRACKS_HP))
        self.assertEqual(g.throne["B"], R.FIGHT_THRONE_HP)
        dealt, fell = g.push("A", "mid", 2, False, 4)
        self.assertEqual((fell, g.throne["B"]), ([], R.FIGHT_THRONE_HP - 2))

    def test_throne_needs_the_barracks_of_the_lane(self):
        g = game()
        open_lane(g, "B", "mid", racks=False)
        _, fell = g.push("A", "mid", 100, False, 4)                     # sem sobra: para na barraca
        self.assertEqual((fell, g.throne["B"]), (["barracks"], R.FIGHT_THRONE_HP))
        _, fell = g.push("A", "top", 100, True, 2)
        self.assertNotIn("barracks", fell)
        self.assertEqual(g.racks["B"]["top"], R.FIGHT_BARRACKS_HP)

    def test_switch_off_has_no_barracks(self):
        g = game(OFF)
        self.assertIsNone(g.racks)
        g.towers["B"]["mid"] = [0.0, 0.0, 0.0]
        g.push("A", "mid", 1, False, 4)
        self.assertEqual(g.throne["B"], R.FIGHT_THRONE_HP - 1)
        self.assertNotIn("barracks", g.snapshot()["A"])


class TargetTests(unittest.TestCase):
    def targets(self, chance, down):
        g = game()
        for lane in down:
            open_lane(g, "B", lane)
        with mock.patch.object(R, "NEXT_BARRACKS_CHANCE", chance):
            return {g.open_lane("A") for _ in range(30)}

    def test_big_attack_may_go_after_another_barracks(self):
        self.assertEqual(self.targets(0.0, ["mid"]), {"mid"})
        self.assertNotIn("mid", self.targets(1.0, ["mid"]))
        both = self.targets(R.NEXT_BARRACKS_CHANCE, ["mid"])
        self.assertIn("mid", both)
        self.assertGreater(len(both), 1)

    def test_with_all_barracks_down_nothing_changes(self):
        self.assertTrue(self.targets(1.0, LANES))


class WaveTests(unittest.TestCase):
    def wave(self, lanes, alive=(3, 3), phase="late"):
        g = game()
        for lane in lanes:
            open_lane(g, "B", lane)
        out, _ = g.creep_waves({"A": alive[0], "B": alive[1]}, phase)
        return g, out

    def test_super_creeps_hit_when_the_attacker_has_no_fewer_alive(self):
        _, out = self.wave(["mid"])
        self.assertEqual(out, [{"side": "A", "damage": 0.2, "mega": False}])
        self.assertEqual(self.wave(["mid"], alive=(2, 3))[1], [])
        self.assertEqual(self.wave(["mid", "top"])[1][0]["damage"], 0.4)

    def test_mega_creeps_hit_without_condition_and_super_late_is_stronger(self):
        g, out = self.wave(LANES, alive=(0, 5))
        self.assertEqual(out, [{"side": "A", "damage": 0.8, "mega": True}])
        self.assertAlmostEqual(g.throne["B"], R.FIGHT_THRONE_HP - 0.8)
        self.assertEqual(self.wave(LANES, phase="superlate")[1][0]["damage"], 1.2)

    def test_no_wave_before_late(self):
        for phase in ("early", "mid"):
            self.assertEqual(self.wave(LANES, phase=phase)[1], [])

    def test_wave_can_take_the_throne(self):
        g = game()
        for lane in LANES:
            open_lane(g, "B", lane)
        g.throne["B"] = 0.5
        _, fell = g.creep_waves({"A": 5, "B": 5}, "late")
        self.assertEqual((g.winner, [f["structure"] for f in fell]), ("A", ["throne"]))


class EconomyTests(unittest.TestCase):
    def test_losing_the_barracks_means_weaker_creeps_in_that_lane(self):
        g = game()
        open_lane(g, "A", "bot")                                        # rota segura de A: o 1º farmador
        self.assertEqual([g.super_creeps("A", i) for i in range(3)], [True, False, False])
        self.assertEqual([g.super_creeps("B", i) for i in range(3)], [False, False, False])
        self.assertLess(lane_creeps(30, True)[0], lane_creeps(30)[0])
        self.assertLess(lane_creeps(30, True)[1], lane_creeps(30)[1])

    def test_barracks_gold(self):
        g = game()
        before = dict(g.state["A"].earned)
        g.eco.barracks("A", [1, 2])
        gained = sorted(g.state["A"].earned[p] - before[p] for p in R.POSITIONS)
        self.assertEqual(gained, [225, 225, 225, 225, 325])


class MatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.replays = []
        for seed in range(40):
            (_, a), (_, b) = sample(ON, seed)
            cls.replays.append(json.loads(json.dumps(play_fight_match(ON, a, b, seed=seed).replay())))

    def test_every_match_ends_with_a_throne_down(self):
        for r in self.replays:
            loser = "B" if r["winner"] == "A" else "A"
            self.assertEqual((r["reason"], r["events"][-1]["hp"][loser]["throne"]), ("throne", 0))

    def test_replay_structures_and_waves(self):
        self.assertTrue(any(e.get("waves") for r in self.replays for e in r["events"]))
        for r in self.replays:
            self.assertEqual(r["structures"]["barracks"], R.FIGHT_BARRACKS_HP)
            fallen = set()
            for e in r["events"]:
                for f in e["fell"]:
                    if f["structure"] == "barracks":
                        self.assertEqual(e["hp"][f["side"]]["barracks"][f["lane"]], 0)
                        self.assertEqual(e["hp"][f["side"]][f["lane"]], [0, 0, 0])
                        self.assertNotIn((f["side"], f["lane"]), fallen)
                        fallen.add((f["side"], f["lane"]))
                for w in e.get("waves", ()):
                    foe = "B" if w["side"] == "A" else "A"
                    self.assertIn(e["phase"], ("late", "superlate"))
                    self.assertTrue(any(side == foe for side, _ in fallen))
                for side in "AB":                                       # o trono só perde vida com barraca no chão
                    if e["hp"][side]["throne"] < R.FIGHT_THRONE_HP:
                        self.assertIn(0, e["hp"][side]["barracks"].values())

    def test_swapped_replay_swaps_barracks_and_waves(self):
        r = next(r for r in self.replays if any(e.get("waves") for e in r["events"]))
        other = swap_sides(r)
        for old, new in zip(r["events"], other["events"]):
            self.assertEqual(new["hp"]["A"]["barracks"], old["hp"]["B"]["barracks"])
            self.assertEqual([w["side"] for w in new.get("waves", ())],
                             ["B" if w["side"] == "A" else "A" for w in old.get("waves", ())])


class HighGroundTests(unittest.TestCase):
    def test_barracks_take_less_damage_while_a_defender_is_alive(self):
        g = game()
        open_lane(g, "B", "mid", racks=False)
        dealt, fell = g.push("A", "mid", 2, False, 3)
        self.assertAlmostEqual(dealt, 2 * R.BARRACKS_HG_DAMAGE)
        self.assertEqual(fell, [])

    def test_barracks_take_full_damage_when_every_defender_is_dead(self):
        g = game()
        open_lane(g, "B", "mid", racks=False)
        dealt, _ = g.push("A", "mid", 2, True, 3)
        self.assertEqual(dealt, 2)

    def test_barracks_fall_with_enough_reduced_damage_and_stop_there(self):
        g = game()
        open_lane(g, "B", "mid", racks=False)
        raw = R.FIGHT_BARRACKS_HP / R.BARRACKS_HG_DAMAGE + 1
        dealt, fell = g.push("A", "mid", raw, False, 4)
        self.assertEqual((fell, dealt), (["barracks"], R.FIGHT_BARRACKS_HP))
        self.assertEqual(g.throne["B"], R.FIGHT_THRONE_HP)

    def test_towers_are_not_affected(self):
        g = game()
        dealt, _ = g.push("A", "top", 1, False, 3)
        self.assertEqual(dealt, 1)

    def test_defender_of_a_standing_barracks_fights_with_more_weight(self):
        g = game()
        self.assertEqual(g.high_ground("B", "mid"), 1.0)
        open_lane(g, "B", "mid", racks=False)
        self.assertEqual(g.high_ground("B", "mid"), R.BARRACKS_HG_FIGHT)
        self.assertEqual(g.high_ground("A", "mid"), 1.0)
        self.assertEqual(g.high_ground("B", "top"), 1.0)
        g.racks["B"]["mid"] = 0.0
        self.assertEqual(g.high_ground("B", "mid"), 1.0)

    def test_switch_off_has_no_high_ground(self):
        g = game(OFF)
        g.towers["B"]["mid"] = [0.0, 0.0, 0.0]
        self.assertEqual(g.high_ground("B", "mid"), 1.0)


if __name__ == "__main__":
    unittest.main()
