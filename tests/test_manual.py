"""SPEC-DOTA86-014 MAN0 (MN1): os números do Manual vêm do motor e o fixture do front está em dia."""
import json
import unittest
from pathlib import Path

from dota86 import economy as E
from dota86 import manual
from dota86 import rules as R

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "manual_numbers.json"


class ManualNumbersTest(unittest.TestCase):
    def test_fixture_is_current(self):
        self.assertTrue(FIXTURE.exists(), "rode: python -B tools/manual_fixture.py")
        self.assertEqual(json.loads(FIXTURE.read_text(encoding="utf-8")), manual.numbers(),
                         "fixture do Manual velho: rode python -B tools/manual_fixture.py")

    def test_numbers_follow_engine(self):
        n = manual.numbers()
        self.assertEqual(n["chest_price"], E.CHEST_PRICE)
        self.assertEqual(n["rarity_odds.legendary"], E.RARITY_ODDS["legendary"])
        self.assertEqual(n["limits.free.full_reward_matches"], E.DAILY_LIMITS["free"]["full_reward_matches"])
        self.assertEqual(n["syn_signature"], R.SYN_SIGNATURE)
        self.assertEqual(n["tactic.farm_late.mult.late"], R.TACTICS["farm_late"]["mult"]["late"])
        self.assertEqual(n["vip.dota86_vip_12m.price"], E.MARIZETE_PRODUCTS["dota86_vip_12m"]["price"])
        self.assertEqual(n["xp_to_max"], sum(E.XP_PER_LEVEL_STEP * k for k in range(1, R.MAX_LEVEL)))

    def test_only_numbers_and_no_bot_data(self):
        n = manual.numbers()
        self.assertTrue(all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in n.values()))
        self.assertFalse([k for k in n if "bot" in k or "reference" in k])   # calibração fica de fora (plano §5)


if __name__ == "__main__":
    unittest.main()
