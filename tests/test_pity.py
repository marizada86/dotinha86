"""Sorte acumulada (PLAN-DOTA86-019 B-002, SPEC-DOTA86-016): garantia de Épica+ e de Lendária nos baús."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from dota86 import economy as E  # noqa: E402

P = {"epic": 40, "legendary": 150}
ZERO = {"epic": 0, "legendary": 0}


class PityApplyTests(unittest.TestCase):
    def test_counts_cards_and_resets_on_a_natural_hit(self):
        rs, c, forced = E.pity_apply(["common"] * 7, ZERO, P)
        self.assertEqual((rs, c, forced), (["common"] * 7, {"epic": 7, "legendary": 7}, None))
        rs, c, forced = E.pity_apply(["common", "epic", "common"], {"epic": 10, "legendary": 10}, P)
        self.assertEqual((c, forced), ({"epic": 1, "legendary": 13}, None))          # a Épica zera só o contador dela
        _, c, _ = E.pity_apply(["legendary", "rare"], {"epic": 30, "legendary": 99}, P)
        self.assertEqual(c, {"epic": 1, "legendary": 1})                                # a Lendária zera os dois

    def test_guarantee_goes_to_the_first_card_of_the_next_chest(self):
        rs, c, forced = E.pity_apply(["common"] * 7, {"epic": 40, "legendary": 3}, P)
        self.assertEqual((rs[0], forced), ("epic", "epic"))
        self.assertEqual(rs[1:], ["common"] * 6)                                        # nunca no meio do baú
        self.assertEqual(c, {"epic": 6, "legendary": 10})

    def test_legendary_has_priority_and_also_resets_the_epic_counter(self):
        rs, c, forced = E.pity_apply(["common"] * 5, {"epic": 99, "legendary": 150}, P)
        self.assertEqual((rs[0], forced, c), ("legendary", "legendary", {"epic": 4, "legendary": 4}))

    def test_never_downgrades_and_natural_hit_counts_as_the_guarantee(self):
        rs, _, forced = E.pity_apply(["legendary", "common"], {"epic": 40, "legendary": 0}, P)
        self.assertEqual((rs[0], forced), ("legendary", None))
        rs, c, forced = E.pity_apply(["epic", "common"], {"epic": 40, "legendary": 150}, P)
        self.assertEqual((rs[0], forced), ("legendary", "legendary"))                   # Épica natural < Lendária devida
        rs, c, forced = E.pity_apply(["epic", "common"], {"epic": 40, "legendary": 0}, P)
        self.assertEqual((forced, c["epic"]), (None, 1))

    def test_below_the_limit_nothing_changes(self):
        rs, _, forced = E.pity_apply(["common"] * 7, {"epic": 39, "legendary": 149}, P)
        self.assertEqual((rs, forced), (["common"] * 7, None))

    def test_disabled_is_a_plain_chest(self):
        was = E.PITY_ENABLED
        E.PITY_ENABLED = False
        try:
            rs, _, forced = E.pity_apply(["common"] * 7, {"epic": 500, "legendary": 500}, P)
        finally:
            E.PITY_ENABLED = was
        self.assertEqual((rs, forced), (["common"] * 7, None))

    def test_default_table_is_the_documented_one(self):
        self.assertEqual(E.PITY, {"epic": 40, "legendary": 150})

    def test_cap_and_position_over_many_chests(self):
        """E8a/E8b: com baús de 7 e de 5 cartas, nunca passa de limite + tamanho do baú − 1 cartas sem Épica+ (ou sem
        Lendária), e toda garantia cai na 1ª carta do baú."""
        rng = random.Random(86)
        rars, odds = list(E.RARITY_ODDS), list(E.RARITY_ODDS.values())
        c = dict(ZERO)
        run = {"epic": 0, "legendary": 0}
        worst = {"epic": 0, "legendary": 0}
        forced_seen = 0
        for _ in range(60000):
            n = rng.choice((E.CHEST_CARDS, E.THEMED_CHEST_CARDS))
            natural = rng.choices(rars, odds, k=n)
            rs, c, forced = E.pity_apply(natural, c, P)
            if forced:
                forced_seen += 1
                self.assertEqual(rs[0], forced)
                self.assertEqual(rs[1:], natural[1:])                                    # só a 1ª carta muda
            for r in rs:
                for key, rank in (("epic", 2), ("legendary", 3)):
                    run[key] = 0 if E._RARITY_RANK[r] >= rank else run[key] + 1
                    worst[key] = max(worst[key], run[key])
        self.assertLessEqual(worst["epic"], P["epic"] + E.CHEST_CARDS - 1)
        self.assertLessEqual(worst["legendary"], P["legendary"] + E.CHEST_CARDS - 1)
        self.assertGreater(forced_seen, 0)


if __name__ == "__main__":
    unittest.main()
