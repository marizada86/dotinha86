"""Economia do combate novo (SPEC-DOTA86-075-C, E1 a E10). Confere cada conta; não confere equilíbrio."""
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match, pve  # noqa: E402
from dota86 import match_economy as M  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86 import winchance as W  # noqa: E402
from dota86.builders import fresh, random_lineup, smart_lineup  # noqa: E402
from dota86.fights import _Game  # noqa: E402
from dota86.forecast import expected_gold, forecast_build  # noqa: E402
from dota86.replay_view import swap_sides  # noqa: E402

OFF = load_catalog(combat_v2=False)
ON = load_catalog(combat_v2=True)


def lineup(seed=1, tactic="balanced"):
    lu = random_lineup(ON, random.Random(seed), team_id=None)
    lu.tactic = tactic
    for slot in lu.slots:
        slot.starting, slot.mid_items, slot.items = [], [], []
    return lu


def game(a=None, b=None, seed=1):
    return _Game(ON, a or lineup(1), b or lineup(2), seed, False)


def hero_farm(g, side, pos):
    return ON.heroes[g.state[side].lineup.slot(pos).hero_id].farm


def matches(n=60, trace=False):
    rng = random.Random(7503)
    teams = sorted(ON.bot_teams())
    for i in range(n):
        a = smart_lineup(ON, rng.choice(teams), rng)
        b = pve.stage_bot(ON, 1 + i % pve.STAGE_COUNT) if i % 3 == 0 else smart_lineup(ON, rng.choice(teams), rng)
        yield play_match(ON, a, b, seed=300 + i, trace=trace)


class TableTests(unittest.TestCase):
    def test_creep_values_growth_and_super_creeps(self):
        gold, xp = M.lane_creeps(0)
        self.assertAlmostEqual(gold * 4.1, 157 + 8.7)                # onda normal mais 1/10 de catapulta
        self.assertAlmostEqual(xp, (240 + 8.8) * 2)
        self.assertAlmostEqual((M.lane_creeps(7.5)[0] - gold) * 4.1, 3 * 1.5 + 6)
        super_gold, super_xp = M.lane_creeps(0, True)
        self.assertAlmostEqual(super_gold * 4.1, 91 + 8.7)
        self.assertAlmostEqual(super_xp, (97 + 8.8) * 2)
        self.assertEqual(M.lane_creeps(40, True), M.lane_creeps(0, True))      # super não cresce

    def test_levels_ultimates_and_power(self):
        self.assertEqual([M.level_of(x) for x in (0, 249, 250, 2850, 66600, 10 ** 6)], [1, 1, 2, 6, 30, 30])
        self.assertAlmostEqual(M.level_mult(5), 1.10)
        self.assertAlmostEqual(M.level_mult(6), 1.12 + 0.04)
        self.assertAlmostEqual(M.level_mult(18), 1.36 + 0.12)

    def test_streak_series(self):
        self.assertEqual([M.streak_bonus(n) for n in (0, 2, 3, 4, 5, 10, 15)], [0, 0, 60, 100, 150, 550, 550])


class LaneTests(unittest.TestCase):
    def test_early_one_farmer_per_lane_by_priority(self):
        self.assertEqual(M.lane_groups("early", [1, 2, 3, 4, 5]), [(1, (1, 5)), (2, (2,)), (3, (3, 4))])
        self.assertEqual(M.lane_groups("early", [4, 5]), [(5, (5,)), (None, ()), (4, (4,))])

    def test_after_early_the_three_lowest_free_farm_and_the_rest_share_xp(self):
        self.assertEqual(M.lane_groups("mid", [1, 2, 3, 4, 5]), [(1, (1,)), (2, (2, 5)), (3, (3, 4))])
        self.assertEqual(M.lane_groups("late", [2, 3, 4, 5]), [(2, (2,)), (3, (3,)), (4, (4, 5))])
        self.assertEqual(M.lane_groups("superlate", [3, 5]), [(3, (3,)), (5, (5,)), (None, ())])

    def test_one_minute_of_lane(self):
        g = game()
        g.eco.advance(1.0)
        gold, xp = M.lane_creeps(0)
        for pos, farms, share in ((1, True, 2), (2, True, 1), (3, True, 2), (4, False, 2), (5, False, 2)):
            lh_w, xp_w = g.eco.farm_weight("A", pos)                    # índices do herói (PLAN-077 N1)
            self.assertAlmostEqual(g.eco.lh["A"][pos], 6 * lh_w if farms else 0)
            self.assertAlmostEqual(g.eco.income["A"][pos]["passive"], 90)
            self.assertAlmostEqual(g.eco.income["A"][pos]["creeps"], 6 * lh_w * gold * hero_farm(g, "A", pos) if farms else 0)
            self.assertAlmostEqual(g.eco.xp["A"][pos], 50 + xp / share * xp_w)
        self.assertAlmostEqual(g.eco.reliable["A"][1], 90)             # só o passivo é protegido

    def test_farming_tactic_multiplies_last_hit_gold_until_mid(self):
        plain, farm = game(lineup(1)), game(lineup(1, "farm_late"))
        for g in (plain, farm):
            g.eco.advance(1.0)
        self.assertAlmostEqual(farm.eco.income["A"][2]["creeps"], 1.5 * plain.eco.income["A"][2]["creeps"])
        before = {g: g.eco.income["A"][2]["creeps"] for g in (plain, farm)}
        for g in (plain, farm):
            g.eco.t = 30.0
            g.eco.advance(31.0)
        self.assertAlmostEqual(farm.eco.income["A"][2]["creeps"] - before[farm],
                               plain.eco.income["A"][2]["creeps"] - before[plain])

    def test_no_farm_while_fighting_or_dead(self):
        g = game()
        g.t = 0.0
        g.dead_until["A"][1] = 2.0
        g.eco.fought({"A": [1, 2], "B": [2]}, "early")
        self.assertEqual((g.eco.busy_until["A"][1], g.eco.busy_until["A"][2]), (2.5, 0.5))
        g.eco.advance(3.0)
        self.assertAlmostEqual(g.eco.lh["A"][1], 0.5 * 6 * g.eco.farm_weight("A", 1)[0])              # volta no 2,5
        self.assertAlmostEqual(g.eco.lh["A"][5], 2.5 * 6 * g.eco.farm_weight("A", 5)[0])   # o próximo da rota assume
        self.assertAlmostEqual(g.eco.lh["A"][2], 2.5 * 6 * g.eco.farm_weight("A", 2)[0])
        self.assertAlmostEqual(g.eco.income["A"][1]["passive"], 270)   # o passivo não para
        for size, away in ((3, 0.75), (4, 1.25)):
            g = game()
            g.t = 20.0
            g.eco.fought({"A": list(range(1, size + 1)), "B": [1]}, "mid")
            self.assertEqual(g.eco.busy_until["A"][1], 20.0 + away)


class KillTests(unittest.TestCase):
    def setUp(self):
        self.g = game()
        self.eco = self.g.eco
        self.eco.first_blood = True
        self.eco.xp["B"][1] = 7200.0                                   # nível 10
        self.g.state["B"].held[1] = ["butterfly"]
        self.eco.unreliable["B"][1] = 10000.0 - ON.items["butterfly"].cost

    def test_bounty_assist_xp_and_loss(self):
        self.eco.streak["B"][1] = 5
        got = self.eco.kill("A", 1, 2, [3, 4], "top")
        assist = 15 + (50 + 10000 * 0.037) / 3
        self.assertAlmostEqual(self.eco.income["A"][2]["kills"], 100 + 10 * 10 + 150)
        for p in (2, 3, 4):
            self.assertAlmostEqual(self.eco.income["A"][p]["assists"], assist)
            self.assertAlmostEqual(self.eco.xp["A"][p], (100 + 0.13 * 7200) / 3)
        self.assertAlmostEqual(self.eco.lost["B"][1], 250)
        self.assertEqual((got["streak"], got["first"], got["gold"]), (5, False, round(350 + assist)))
        self.assertEqual((self.eco.streak["B"][1], self.eco.streak["A"][2]), (0, 1))

    def test_death_only_takes_unreliable_gold(self):
        self.eco.unreliable["B"][1], self.eco.reliable["B"][1] = 20.0, 5000.0
        self.eco.kill("A", 1, 2, [], "top")
        self.assertEqual((self.eco.unreliable["B"][1], self.eco.reliable["B"][1]), (0.0, 5000.0))

    def test_first_blood_once(self):
        self.eco.first_blood = False
        self.assertTrue(self.eco.kill("A", 1, 2, [], "top")["first"])
        self.assertFalse(self.eco.kill("A", 2, 2, [], "top")["first"])
        self.assertAlmostEqual(self.eco.income["A"][2]["kills"], (100 + 100 + 100) + (100 + 10))

    def test_tower_gold_for_the_hitter_and_each_ally(self):
        self.eco.towers("A", [0, 2], [1, 2])
        got = sorted(self.eco.income["A"][p]["towers"] for p in R.POSITIONS)
        self.assertEqual(got, [200, 200, 200, 200, 250])              # T1 75+T3 125; quem bate 100+150


class BuyTests(unittest.TestCase):
    def build(self):
        lu = lineup(1)
        slot = lu.slot(1)
        slot.starting = [fresh(ON, "boots_of_speed")]
        slot.mid_items = [fresh(ON, "power_treads"), fresh(ON, "battle_fury")]
        slot.items = [fresh(ON, "butterfly")]
        return lu

    def test_buys_as_soon_as_gold_allows_and_each_list_opens_in_its_phase(self):
        g = game(self.build())
        g.shop()
        mine = lambda: [(x["item"], x["cost"]) for x in g.eco.buys if x["side"] == "A"]
        self.assertEqual(mine(), [("Boots of Speed", 500)])
        g.eco.earn("A", 1, 100000, "kills")
        g.t = 9.0
        g.shop()
        self.assertEqual(len(mine()), 1)                              # a lista mid só abre aos 12
        g.t = 12.0
        g.shop()
        treads = ON.items["power_treads"].cost - 500                  # a evolução cobra a diferença
        self.assertEqual(mine()[1:], [("Power Treads", treads), ("Battle Fury", ON.items["battle_fury"].cost)])
        self.assertEqual(g.eco.buys[1]["replaces"], ["Boots of Speed"])
        g.t = 25.0
        g.shop()
        self.assertEqual(mine()[-1][0], "Butterfly")
        self.assertEqual(g.state["A"].owned[1], {"starting": {0}, "mid_items": {0, 1}, "items": {0}})

    def test_without_gold_the_next_list_waits(self):
        g = game(self.build())
        g.shop()
        g.t = 25.0
        g.eco.earn("A", 1, 50, "kills")
        g.shop()
        self.assertEqual(len([x for x in g.eco.buys if x["side"] == "A"]), 1)

    def test_forecast_follows_the_new_economy(self):
        lu = self.build()
        self.assertAlmostEqual(expected_gold(ON, lu, 1, 0), 600)
        hero = ON.heroes[lu.slot(1).hero_id]
        self.assertGreater(expected_gold(ON, lu, 1, 12), 600 + 90 * 12 + 53 * 35 * hero.farm)
        rows = forecast_build(ON, lu)[1]
        self.assertEqual(rows["starting"][0]["loja"], "inicial")
        self.assertEqual(rows["mid_items"][0]["loja"], "fim do early")


class MatchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = list(matches())

    def test_gold_adds_up_in_the_replay(self):
        for r in self.results:
            replay = r.replay()
            for side in "AB":
                for row in replay["stats"][side]:
                    spent = sum(b["cost"] for b in replay["buys"] if b["side"] == side and b["pos"] == row["pos"])
                    self.assertAlmostEqual(spent, row["spent"], delta=4)
                    self.assertAlmostEqual(R.STARTING_GOLD + sum(row["gold_by"].values()), row["gold"], delta=4)
                    self.assertAlmostEqual(row["gold"] + row["sold"] - row["lost"] - row["spent"], row["left"], delta=4)
                    self.assertGreaterEqual(row["left"], 0)
                    self.assertAlmostEqual(row["gold_by"]["passive"], 90 * r.minutes, delta=2)

    def test_replay_records_buys_levels_and_matches_the_win_chance(self):
        for r in self.results[:20]:
            replay = json.loads(json.dumps(r.replay()))
            self.assertEqual((replay["version"], replay["shops"]), (2, []))
            afters = [b["after"] for b in replay["buys"]]
            self.assertEqual(afters, sorted(afters))
            before = {s: [1] * 5 for s in "AB"}
            for ev in replay["events"]:
                for s in "AB":
                    self.assertTrue(all(new >= old for new, old in zip(ev["levels"][s], before[s])))
                before = ev["levels"]
            estimates = W.replay_estimates(replay)
            self.assertEqual(estimates["events"], [ev["win"] for ev in replay["events"]])
            self.assertEqual(swap_sides(swap_sides(replay)), replay)
            self.assertEqual([b["side"] for b in swap_sides(replay)["buys"]],
                             [{"A": "B", "B": "A"}[b["side"]] for b in replay["buys"]])

    def test_every_bought_item_wears_and_nothing_breaks_the_build_rules(self):
        for r in self.results:
            for side in "AB":
                names = [b["item"] for b in r.buys if b["side"] == side]
                total = sum(len(v) for lists in r.bought[side].values() for v in lists.values())
                self.assertEqual(total, len(names))

    def test_same_seed_same_economy_and_trace_changes_nothing(self):
        plain = [r.replay() for r in matches(5)]
        self.assertEqual(plain, [r.replay() for r in matches(5, trace=True)])

    def test_heroes_level_up_and_buy(self):
        for r in self.results:
            self.assertIn(r.winner, ("A", "B"))
            self.assertGreater(max(row["level"] for row in r.stats["A"]), 5)
        self.assertTrue(any(b["after"] > 0 for r in self.results for b in r.buys))

    def test_switch_off_has_no_economy(self):
        rng = random.Random(4)
        r = play_match(OFF, random_lineup(OFF, rng), random_lineup(OFF, rng), seed=1)
        self.assertNotIn("buys", r.replay())
        self.assertNotIn("level", r.replay()["stats"]["A"][0])
        self.assertTrue(r.shops)


if __name__ == "__main__":
    unittest.main()
