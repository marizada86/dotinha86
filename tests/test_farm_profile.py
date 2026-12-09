"""Índices de farm por herói (PLAN-077 N1) e ouro em caixa no replay (N3)."""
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


class FarmProfileTests(unittest.TestCase):
    def test_every_hero_has_an_index_in_range_only_with_the_switch_on(self):
        self.assertEqual(set(ON.farm_profile), set(ON.heroes))
        self.assertEqual(OFF.farm_profile, {})
        for lh, xp in ON.farm_profile.values():
            self.assertTrue(0.6 <= lh <= 1.4 and 0.85 <= xp <= 1.15)

    def test_indices_separate_heroes_of_the_same_position(self):
        by_pos = {}
        for hid, (lh, _) in ON.farm_profile.items():
            by_pos.setdefault(ON.heroes[hid].positions[0], []).append(lh)
        for pos, values in by_pos.items():
            self.assertGreater(max(values) - min(values), 0.15, f"posição {pos} sem diferença entre heróis")

    def test_position_weights_cover_the_five_slots(self):
        self.assertEqual(set(R.LH_POS_WEIGHT), set(R.POSITIONS))

    def test_replay_has_cash_and_it_is_swapped(self):
        rp = replay()
        e = rp["events"][-1]
        self.assertEqual({s: len(e["farm"]["cash"][s]) for s in "AB"}, {"A": 5, "B": 5})
        self.assertTrue(all(c >= 0 for s in "AB" for c in e["farm"]["cash"][s]))
        self.assertLessEqual(e["farm"]["cash"]["A"][0], e["farm"]["gold"]["A"][0])
        sw = swap_sides(rp)["events"][-1]["farm"]["cash"]
        self.assertEqual((sw["A"], sw["B"]), (e["farm"]["cash"]["B"], e["farm"]["cash"]["A"]))

    def test_switch_off_replay_has_no_cash(self):
        rp = replay(OFF)
        self.assertTrue(all("farm" not in e for e in rp["events"]))


if __name__ == "__main__":
    unittest.main()
