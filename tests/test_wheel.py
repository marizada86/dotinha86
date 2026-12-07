"""Roleta (SPEC-DOTA86-047, B-001): chances, janela de giros, pool da semana e o que cada giro devolve."""
import random
import unittest
from collections import Counter
from datetime import date, datetime, timedelta

from dota86 import chests as C
from dota86 import economy as E
from dota86 import rules as R
from dota86 import wheel as W
from dota86.catalog import load_catalog

CAT = load_catalog()
MONDAY = date(2026, 12, 7)


class OddsTests(unittest.TestCase):
    def test_table_matches_the_spec_and_adds_up_to_100(self):
        self.assertEqual(sum(W.PRIZES.values()), W.WEIGHT_TOTAL)
        self.assertEqual(W.PRIZES, {"fragments_10": 2500, "fragments_25": 2000, "fragments_50": 1500, "pack_pros": 500,
                                    "pack_heroes": 500, "pack_items": 500, "pack_position": 500, "weekly": 500,
                                    "chest_1": 500, "chest_2": 500, "vip": 500})

    def test_there_is_one_pack_prize_for_each_shop_theme(self):
        self.assertEqual(sorted(W.PACK_PRIZES.values()), sorted(E.THEMED_CHESTS))
        self.assertTrue(set(W.PACK_PRIZES) <= set(W.PRIZES))

    def test_without_vip_its_chance_is_shared_among_other_special_prizes(self):
        table = W.weights(False)
        self.assertNotIn("vip", table)
        self.assertEqual({key: table[key] for key in W.FRAGMENT_PRIZES},
                         {key: W.PRIZES[key] for key in W.FRAGMENT_PRIZES})
        self.assertCountEqual((table[key] for key in (*W.PACK_PRIZES, "weekly", *W.CHEST_PRIZES)), [572] * 3 + [571] * 4)
        self.assertEqual(sum(table.values()), W.WEIGHT_TOTAL)
        self.assertEqual(W.weights(True), W.PRIZES)

    def test_vip_needs_amador_closed_and_90_days_since_the_last_one(self):
        self.assertFalse(W.vip_allowed(False, None, MONDAY))
        self.assertTrue(W.vip_allowed(True, None, MONDAY))
        self.assertFalse(W.vip_allowed(True, MONDAY - timedelta(days=89), MONDAY))
        self.assertTrue(W.vip_allowed(True, MONDAY - timedelta(days=90), MONDAY))


class WindowTests(unittest.TestCase):
    def test_windows_change_at_00_08_and_16(self):
        first = W.window_index(datetime(2026, 12, 7, 0, 0))
        self.assertEqual(W.window_index(datetime(2026, 12, 7, 7, 59)), first)
        self.assertEqual(W.window_index(datetime(2026, 12, 7, 8, 0)), first + 1)
        self.assertEqual(W.window_index(datetime(2026, 12, 7, 16, 0)), first + 2)
        self.assertEqual(W.window_index(datetime(2026, 12, 8, 0, 0)), first + 3)

    def test_five_per_window_keeping_at_most_one_window(self):
        self.assertEqual(W.accrue(0, None, 100), 5)
        self.assertEqual(W.accrue(2, 100, 100), 2)
        self.assertEqual(W.accrue(0, 100, 101), 5)
        self.assertEqual(W.accrue(3, 100, 101), 8)
        self.assertEqual(W.accrue(5, 100, 101), 10)
        self.assertEqual(W.accrue(10, 100, 101), 10)
        self.assertEqual(W.accrue(0, 100, 150), 10)
        self.assertEqual(W.accrue(4, 101, 100), 4)              # relógio para trás não cria giro


class WeeklyPoolTests(unittest.TestCase):
    def test_same_pool_all_week_and_another_the_next(self):
        pool = W.weekly_pool(CAT, MONDAY)
        self.assertEqual(W.weekly_pool(CAT, MONDAY + timedelta(days=6)), pool)
        self.assertNotEqual(W.weekly_pool(CAT, MONDAY + timedelta(days=7)), pool)

    def test_composition_without_repeats(self):
        pool = W.weekly_pool(CAT, MONDAY)
        self.assertEqual(Counter(kind for kind, _ in pool), {"pro": 2, "hero": 2, "team": 1, "item": 1})
        self.assertEqual(len(set(pool)), 6)
        for kind, card_id in pool:
            if kind == "item":
                self.assertEqual(CAT.items[card_id].tier, "complete")

    def test_card_is_rare_or_better_and_item_is_only_rare(self):
        rng = random.Random(86)
        pool = W.weekly_pool(CAT, MONDAY)
        drawn = [W.weekly_card(pool, rng) for _ in range(3000)]
        self.assertNotIn("common", {rarity for _, _, rarity in drawn})
        self.assertEqual({rarity for kind, _, rarity in drawn if kind == "item"}, {"rare"})
        self.assertEqual({rarity for kind, _, rarity in drawn if kind != "item"}, {"rare", "epic", "legendary"})


class SpinTests(unittest.TestCase):
    def spins(self, vip_ok, n=100_000):
        rng = random.Random(86)
        pool = W.weekly_pool(CAT, MONDAY)
        return [W.spin(rng, vip_ok, pool) for _ in range(n)], pool

    def test_every_prize_carries_what_is_needed_to_pay_it(self):
        out, pool = self.spins(True)
        self.assertEqual({o["prize"] for o in out}, set(W.PRIZES))
        for o in out:
            prize = o["prize"]
            if prize in W.FRAGMENT_PRIZES:
                self.assertEqual(o["fragments"], W.FRAGMENT_PRIZES[prize])
            elif prize in W.CHEST_PRIZES:
                self.assertEqual(o["chests"], W.CHEST_PRIZES[prize])
            elif prize in W.PACK_PRIZES:
                self.assertEqual(o["theme"], W.PACK_PRIZES[prize])
                self.assertEqual(o["position"] in R.POSITIONS, o["theme"] == "position")
                self.assertTrue(C.themed_pool(CAT, o["theme"], o["position"]))
            elif prize == "weekly":
                self.assertIn(o["card"][:2], pool)
            else:
                self.assertEqual(o["days"], 30)

    def test_frequencies_follow_the_table(self):
        out, _ = self.spins(True)
        seen = Counter(o["prize"] for o in out)
        for prize in (*W.FRAGMENT_PRIZES, *W.PACK_PRIZES, "weekly"):
            expected = W.PRIZES[prize] / W.WEIGHT_TOTAL
            self.assertAlmostEqual(seen[prize] / len(out), expected, delta=expected * 0.25, msg=prize)

    def test_no_vip_when_not_allowed(self):
        out, _ = self.spins(False)
        self.assertNotIn("vip", {o["prize"] for o in out})


if __name__ == "__main__":
    unittest.main()
