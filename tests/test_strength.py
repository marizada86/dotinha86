"""Testes do índice de força do PvP (SPEC-DOTA86-008, M2.0)."""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, pve  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86 import strength as ST  # noqa: E402
from dota86.strength import expected_win, stage_win_rates, strength_index  # noqa: E402

CAT = load_catalog()


class StrengthIndexTests(unittest.TestCase):
    def test_deterministic(self):
        lu = smart_lineup(CAT, sorted(CAT.bot_teams())[0], random.Random(1), level=10)
        self.assertEqual(strength_index(CAT, lu, seeds=4), strength_index(CAT, lu, seeds=4))

    def test_range_and_shape(self):
        lu = smart_lineup(CAT, sorted(CAT.bot_teams())[0], random.Random(2), level=10)
        rates = stage_win_rates(CAT, lu, seeds=4)
        self.assertEqual(len(rates), pve.STAGE_COUNT)
        self.assertTrue(all(0.0 <= r <= 1.0 for r in rates))
        self.assertAlmostEqual(strength_index(CAT, lu, seeds=4), round(sum(rates), 2))

    def test_full_deck_beats_new_player(self):
        full = smart_lineup(CAT, sorted(CAT.bot_teams())[0], random.Random(3), level=20)
        bot1 = pve.stage_bot(CAT, 1)            # deck de jogador novo, etapa 1
        self.assertGreater(strength_index(CAT, full, seeds=4), strength_index(CAT, bot1, seeds=4) + 5)

    def test_expected_win(self):
        self.assertAlmostEqual(expected_win(10, 10), 0.5)
        self.assertGreater(expected_win(12, 10), 0.5)
        self.assertAlmostEqual(expected_win(12, 10) + expected_win(10, 12), 1.0)


class FindOpponentsTests(unittest.TestCase):
    def test_band_and_list_size(self):
        cands = [(i, 10 + i * 0.1) for i in range(-30, 31)]     # índices de 7 a 13
        out = ST.find_opponents(10.0, cands, random.Random(1))
        self.assertEqual(len(out["opponents"]), ST.LIST_SIZE)
        self.assertEqual(out["band"], ST.BAND_START)
        self.assertEqual(out["bots"], 0)
        idx = dict(cands)
        self.assertTrue(all(abs(idx[c] - 10.0) <= 0.3 for c in out["opponents"]))   # entre os 6 mais próximos

    def test_band_widens_then_bots(self):
        out = ST.find_opponents(10.0, [("a", 12.2), ("b", 7.5), ("c", 15.0)], random.Random(1))
        self.assertEqual(out["band"], ST.BAND_MAX)
        self.assertEqual(sorted(out["opponents"]), ["a", "b"])
        self.assertEqual(out["bots"], 1)
        empty = ST.find_opponents(10.0, [], random.Random(1))
        self.assertEqual((empty["opponents"], empty["bots"]), ([], ST.LIST_SIZE))

    def test_new_player_never_meets_full_deck(self):
        full = smart_lineup(CAT, sorted(CAT.bot_teams())[0], random.Random(3), level=20)
        novo = pve.stage_bot(CAT, 1)
        out = ST.find_opponents(strength_index(CAT, novo, seeds=4), [("full", strength_index(CAT, full, seeds=4))],
                                random.Random(1))
        self.assertEqual(out["opponents"], [])


class RatingTests(unittest.TestCase):
    def test_zero_sum_and_upset(self):
        a = ST.rating_update(1000, 10, 10, True)
        b = ST.rating_update(1000, 10, 10, False)
        self.assertAlmostEqual(a - 1000, 1000 - b)
        self.assertGreater(ST.rating_update(1000, 9, 11, True) - 1000, a - 1000)   # zebra vale mais

    def test_rank_names(self):
        self.assertEqual(ST.rank_name(0), "Arauto")
        self.assertEqual(ST.rank_name(ST.RATING_START), "Cruzado")
        self.assertEqual(ST.rank_name(2000), "Imortal")


if __name__ == "__main__":
    unittest.main()
