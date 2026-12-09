"""Farm na tela: bloco `farm` por confronto (PLAN-075 adendo E3, lote E3-a)."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402
from dota86.replay_view import swap_sides  # noqa: E402
from fight_match import sample  # noqa: E402

ON = load_catalog(combat_v2=True)
OFF = load_catalog(combat_v2=False)


def replay(catalog=ON, seed=3):
    (_, a), (_, b) = sample(catalog, seed)
    return play_fight_match(catalog, a, b, seed).replay()


class FarmViewTests(unittest.TestCase):
    def test_every_fight_has_the_farm_block(self):
        rp = replay()
        for e in rp["events"]:
            f = e["farm"]
            self.assertEqual({k: len(f[k]["A"]) for k in ("lh", "gold", "xp")}, {"lh": 5, "gold": 5, "xp": 5})
            self.assertEqual(set(f["lanes"]), set(R.FIGHT_LANES))
            for lane in f["lanes"].values():
                for side in ("A", "B"):
                    self.assertIn(lane[side]["creeps"], ("normal", "super", "mega"))

    def test_last_hits_never_go_down_and_match_the_final_table(self):
        rp = replay()
        for side in ("A", "B"):
            for i in range(5):
                series = [e["farm"]["lh"][side][i] for e in rp["events"]]
                self.assertEqual(series, sorted(series))
                self.assertLessEqual(series[-1], rp["stats"][side][i]["lh"])
                self.assertGreaterEqual(series[-1], rp["stats"][side][i]["lh"] - 40)
        self.assertGreater(rp["events"][-1]["farm"]["lh"]["A"][0], 0)

    def test_creeps_are_super_where_the_barracks_fell_and_mega_with_all_three(self):
        rp = replay()
        kinds = {c for e in rp["events"] for lane in e["farm"]["lanes"].values() for s in lane.values() for c in [s["creeps"]]}
        self.assertIn("super", kinds)
        self.assertIn("mega", kinds)
        for e in rp["events"]:
            down = {s: sum(v <= 0 for v in e["hp"][s]["barracks"].values()) for s in ("A", "B")}
            for lane in e["farm"]["lanes"].values():
                for side in ("A", "B"):
                    if lane[side]["creeps"] == "mega":
                        self.assertEqual(down[side], 3)
                    if down[side] == 0:
                        self.assertEqual(lane[side]["creeps"], "normal")

    def test_swap_sides_flips_the_farm(self):
        rp = replay()
        sw = swap_sides(rp)
        for e, x in zip(rp["events"], sw["events"]):
            self.assertEqual(e["farm"]["lh"]["A"], x["farm"]["lh"]["B"])
            for lane in e["farm"]["lanes"]:
                self.assertEqual(e["farm"]["lanes"][lane]["A"], x["farm"]["lanes"][lane]["B"])
        self.assertEqual(swap_sides(sw), rp)

    def test_switch_off_has_no_farm_and_the_replay_stays_small(self):
        self.assertTrue(all("farm" not in e for e in replay(OFF)["events"]))
        self.assertLess(len(json.dumps(replay())), 600_000)


if __name__ == "__main__":
    unittest.main()
