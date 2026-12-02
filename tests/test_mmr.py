"""MMR da Ranked (SPEC-DOTA86-019, M5.1)."""
import random
import unittest

from dota86 import economy as E
from dota86 import strength as ST


class MmrUpdateTests(unittest.TestCase):
    def test_even_match_moves_25_each_way(self):
        self.assertEqual(ST.mmr_update(2000, 2000, True), 2025)
        self.assertEqual(ST.mmr_update(2000, 2000, False), 1975)

    def test_stronger_opponent_pays_more(self):
        self.assertEqual(ST.mmr_update(2000, 2500, True), 2038)
        self.assertEqual(ST.mmr_update(2000, 2500, False), 1988)

    def test_step_is_clamped(self):
        self.assertEqual(ST.mmr_update(2000, 9000, True) - 2000, E.MMR_MAX_STEP)
        self.assertEqual(2000 - ST.mmr_update(2000, 9000, False), E.MMR_MIN_STEP)

    def test_calibration_doubles_and_floor_is_zero(self):
        self.assertEqual(ST.mmr_update(2000, 2000, True, calibrating=True), 2050)
        self.assertEqual(ST.mmr_update(2000, 9000, True, calibrating=True), 2080)
        self.assertEqual(ST.mmr_update(5, 5, False), 0)


class DrawOpponentTests(unittest.TestCase):
    def draw(self, candidates, seed=1):
        return ST.draw_opponent(10.0, 2000, candidates, random.Random(seed))

    def test_same_level_needs_strength_and_mmr(self):
        edge = E.MMR_MATCH_RANGE
        self.assertEqual(self.draw([("ok", 18.0, 2000 + edge)]), "ok")
        self.assertIsNone(self.draw([("forte", 18.1, 2000), ("alto", 10.0, 2001 + edge), ("baixo", 10.0, 1999 - edge)]))

    def test_nobody_returns_none(self):
        self.assertIsNone(self.draw([]))

    def test_draws_among_the_closest_mmr(self):
        cands = [(k, 14.0, 2000 + k) for k in range(E.MMR_NEAREST_POOL + 3)]
        seen = {self.draw(cands, seed) for seed in range(300)}
        self.assertEqual(seen, set(range(E.MMR_NEAREST_POOL)))


class BotMatchTests(unittest.TestCase):
    def test_bot_win_is_worth_ten(self):
        self.assertEqual(ST.mmr_vs_bot(2000, True), 2010)
        self.assertEqual(ST.mmr_vs_bot(2000, False), 2000 - E.MMR_BOT_LOSS)
        self.assertEqual(ST.mmr_vs_bot(3, False), 0)


class MedalTests(unittest.TestCase):
    def test_every_boundary(self):
        previous = None
        for floor, name, star in E.MMR_MEDALS:
            self.assertEqual(ST.medal(floor)[0], name)
            if floor:
                self.assertEqual(ST.medal(floor - 1), (previous, E.MMR_STARS))
            if star:
                self.assertEqual([ST.medal(floor + star * k)[1] for k in range(5)], [1, 2, 3, 4, 5])
            previous = name

    def test_start_and_immortal(self):
        self.assertEqual(ST.medal(E.MMR_START), ("Cruzado", 3))
        self.assertEqual(ST.medal(9000), ("Imortal", 0))
