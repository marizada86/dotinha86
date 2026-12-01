"""Testes do índice de força do PvP (SPEC-DOTA86-008, M2.0)."""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, pve  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86.strength import expected_win, stage_win_rates, strength_index  # noqa: E402

CAT = load_catalog()


class StrengthIndexTests(unittest.TestCase):
    def test_deterministic(self):
        lu = smart_lineup(CAT, sorted(CAT.teams)[0], random.Random(1), level=10)
        self.assertEqual(strength_index(CAT, lu, seeds=4), strength_index(CAT, lu, seeds=4))

    def test_range_and_shape(self):
        lu = smart_lineup(CAT, sorted(CAT.teams)[0], random.Random(2), level=10)
        rates = stage_win_rates(CAT, lu, seeds=4)
        self.assertEqual(len(rates), pve.STAGE_COUNT)
        self.assertTrue(all(0.0 <= r <= 1.0 for r in rates))
        self.assertAlmostEqual(strength_index(CAT, lu, seeds=4), round(sum(rates), 2))

    def test_full_deck_beats_new_player(self):
        full = smart_lineup(CAT, sorted(CAT.teams)[0], random.Random(3), level=20)
        bot1 = pve.stage_bot(CAT, 1)            # deck de jogador novo, etapa 1
        self.assertGreater(strength_index(CAT, full, seeds=4), strength_index(CAT, bot1, seeds=4) + 5)

    def test_expected_win(self):
        self.assertAlmostEqual(expected_win(10, 10), 0.5)
        self.assertGreater(expected_win(12, 10), 0.5)
        self.assertAlmostEqual(expected_win(12, 10) + expected_win(10, 12), 1.0)


if __name__ == "__main__":
    unittest.main()
