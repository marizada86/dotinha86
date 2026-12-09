"""Vantagens entre heróis (PLAN-075 §5, lote F). Relações provisórias: a lista curada é do dono."""
import dataclasses
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.catalog import CatalogError, _counters  # noqa: E402
from dota86.fights import _Game, play_fight_match  # noqa: E402
from dota86.replay_view import swap_sides  # noqa: E402
from fight_match import sample  # noqa: E402

ON = load_catalog(combat_v2=True)
OFF = load_catalog(combat_v2=False)
SEED = ROOT / "data" / "seed"


class CounterDataTests(unittest.TestCase):
    def test_file_is_valid_and_symmetric(self):
        pairs = json.load(open(SEED / "counters.json", encoding="utf-8"))["pairs"]
        self.assertGreaterEqual(len(pairs), 10)
        self.assertEqual(len(ON.counters), len(pairs))
        for (adv, vs), force in ON.counters.items():
            self.assertIn(force, R.COUNTER_FORCE.values())
            self.assertNotIn((vs, adv), ON.counters)         # a vantagem de um é a desvantagem do outro, sem contradição
        self.assertEqual(OFF.counters, {})

    def test_bad_data_is_refused(self):
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            bad = {"pairs": [{"adv": "anti_mage", "vs": "nobody", "force": "light"}]}
            Path(d, "counters.json").write_text(json.dumps(bad), encoding="utf-8")
            with self.assertRaises(CatalogError):
                _counters(Path(d), ON.heroes)


def first_game(seed=1):
    (_, a), (_, b) = sample(ON, seed)
    return _Game(ON, a, b, seed, False)


class CounterEffectTests(unittest.TestCase):
    def game_with(self, counters):
        g = first_game()
        g.cat = dataclasses.replace(ON, counters=counters)
        return g

    def hero(self, g, side, pos):
        return g.state[side].lineup.slot(pos).hero_id

    def test_edge_is_the_difference_and_capped(self):
        g = self.game_with({})
        a1, b1 = self.hero(g, "A", 1), self.hero(g, "B", 1)
        g.cat = dataclasses.replace(ON, counters={(a1, b1): 0.06})
        rows = g.counter_rows({"A": [1], "B": [1]})
        self.assertEqual([r["side"] for r in rows], ["A"])
        self.assertEqual(g.counter_edge(rows), {"A": 0.06, "B": -0.06})
        many = [{"side": "A", "force": 0.06}] * 5
        self.assertEqual(g.counter_edge(many)["A"], R.COUNTER_CAP)
        both = [{"side": "A", "force": 0.06}, {"side": "B", "force": 0.03}]
        self.assertAlmostEqual(g.counter_edge(both)["A"], 0.03)

    def test_no_relation_means_no_change(self):
        g = self.game_with({})
        self.assertEqual(g.counter_rows({"A": [1, 2], "B": [1, 2]}), [])

    def test_replay_lists_the_active_relations_and_swap_flips_them(self):
        found = None
        for seed in range(60):
            (_, a), (_, b) = sample(ON, seed)
            rp = play_fight_match(ON, a, b, seed).replay()
            found = next((e for e in rp["events"] if e.get("counters")), None)
            if found:
                break
        self.assertIsNotNone(found)
        sw = swap_sides(rp)
        got = next(e for e in sw["events"] if e["seq"] == found["seq"])
        self.assertEqual([c["side"] for c in got["counters"]], ["B" if c["side"] == "A" else "A" for c in found["counters"]])

    def test_last_hit_bonus_only_in_the_lane_early(self):
        g = first_game()
        eco = g.eco
        a1 = self.hero(g, "A", 1)
        foe = R.FIGHT_LANES[R.FARM_LANES["A"][0]]["B"]
        g.cat = dataclasses.replace(ON, counters={(a1, self.hero(g, "B", foe[0])): 0.03})
        eco.cat = g.cat
        first = eco.lane_counter("A", "early", 0, 1)
        self.assertIn(first, (1.0, R.COUNTER_LH_MULT))
        self.assertEqual(eco.lane_counter("A", "mid", 0, 1), 1.0)


if __name__ == "__main__":
    unittest.main()


class CounterExportTests(unittest.TestCase):
    """O catálogo das telas traz as vantagens só com o combate novo (PLAN-075 lote F, telas)."""

    def test_catalog_json_carries_the_pairs_only_with_the_new_combat(self):
        from dota86.export import catalog_json
        self.assertNotIn("counters", catalog_json(OFF))
        data = catalog_json(ON)["counters"]
        self.assertEqual(len(data["pairs"]), len(ON.counters))
        self.assertEqual(data["cap"], R.COUNTER_CAP)
        self.assertEqual(data["force"], R.COUNTER_FORCE)
        self.assertTrue(all(p["force"] in R.COUNTER_FORCE and p["reason"] for p in data["pairs"]))
        self.assertTrue(all(ON.counters[(p["adv"], p["vs"])] == R.COUNTER_FORCE[p["force"]] for p in data["pairs"]))
