"""Pacote inicial e baús temáticos (PLAN-DOTA86-012; critérios E7 e conteúdo dos baús)."""
import random
import unittest
from collections import Counter

from dota86 import chests as C
from dota86 import economy as E
from dota86 import pve
from dota86 import rules as R
from dota86.catalog import load_catalog
from dota86.match import play_match

CAT = load_catalog()


def as_collection(cards):
    return [(k, i, r, R.RARITY_DURABILITY[r] if k == "item" else None) for k, i, r in cards]


class StarterChestTests(unittest.TestCase):
    def test_five_chests_of_seven(self):
        boxes = C.starter_chests(CAT, random.Random(1))
        self.assertEqual(len(boxes), E.STARTER_CHESTS)
        for b in boxes:
            self.assertEqual(len(b), E.CHEST_CARDS)

    def test_guarantees_per_chest(self):
        for seed in range(40):
            boxes = C.starter_chests(CAT, random.Random(seed))
            pros = [CAT.pros[i].position for k, i, r in boxes[0][:5]]
            self.assertEqual(sorted(pros), list(R.POSITIONS))
            heroes = [i for k, i, r in boxes[1][:5]]
            self.assertEqual(len(set(heroes)), 5)
            for pos, h in zip(R.POSITIONS, heroes):
                self.assertIn(pos, CAT.heroes[h].positions)
            self.assertTrue(all(k == "item" and CAT.items[i].tier == "initial" for k, i, r in boxes[2][:E.STARTER_INITIAL_ITEMS]))
            g = boxes[3][:E.STARTER_COMPLETE_ITEMS + 1]
            self.assertTrue(all(k == "item" and CAT.items[i].tier == "complete" for k, i, r in g[:-1]))
            self.assertEqual(g[-1][0], "team")
            for b in boxes[:4]:                       # garantias em Comum
                n = {0: 5, 1: 5, 2: E.STARTER_INITIAL_ITEMS, 3: E.STARTER_COMPLETE_ITEMS + 1}[boxes.index(b)]
                self.assertTrue(all(r == "common" for *_, r in b[:n]))

    def test_e7_starter_pack_always_builds_a_valid_deck(self):
        """E7: em 100% das seeds os 5 baús iniciais montam um deck válido."""
        for seed in range(200):
            cards = [c for b in C.starter_chests(CAT, random.Random(seed)) for c in b]
            lu, _ = pve.autofill(CAT, as_collection(cards))
            CAT.validate_lineup(lu)

    def test_starter_deck_beats_first_stage_mostly(self):
        rng, wins = random.Random(7), 0
        for seed in range(40):
            cards = [c for b in C.starter_chests(CAT, random.Random(500 + seed)) for c in b]
            lu = pve.collection_deck(CAT, as_collection(cards))
            wins += play_match(CAT, lu, pve.stage_bot(CAT, 1), seed=rng.randrange(1 << 31)).winner == "A"
        self.assertGreaterEqual(wins, 32)


class ThemedChestTests(unittest.TestCase):
    def test_types_follow_theme(self):
        rng = random.Random(3)
        for _ in range(30):
            self.assertTrue(all(k == "pro" for k, *_ in C.themed_chest(CAT, rng, "pros")))
            self.assertTrue(all(k == "hero" for k, *_ in C.themed_chest(CAT, rng, "heroes")))
            self.assertTrue(all(k == "item" and CAT.items[i].tier == "complete" for k, i, _ in C.themed_chest(CAT, rng, "items")))

    def test_position_chest(self):
        rng = random.Random(4)
        for pos in R.POSITIONS:
            for k, i, _ in C.themed_chest(CAT, rng, "position", pos):
                if k == "pro":
                    self.assertEqual(CAT.pros[i].position, pos)
                else:
                    self.assertEqual(k, "hero")
                    self.assertIn(pos, CAT.heroes[i].positions)

    def test_size_and_normal_odds(self):
        rng = random.Random(5)
        rars = Counter(r for _ in range(2000) for *_, r in C.themed_chest(CAT, rng, "heroes"))
        self.assertEqual(sum(rars.values()), 2000 * E.THEMED_CHEST_CARDS)
        common = rars["common"] / sum(rars.values())
        self.assertAlmostEqual(common, E.RARITY_ODDS["common"], delta=0.02)   # sem garantia de raridade

    def test_invalid(self):
        rng = random.Random(6)
        with self.assertRaises(ValueError):
            C.themed_chest(CAT, rng, "teams")
        with self.assertRaises(ValueError):
            C.themed_chest(CAT, rng, "position")
        with self.assertRaises(ValueError):
            C.themed_chest(CAT, rng, "pros", 2)

    def test_price_in_points_and_dearer_per_card(self):
        self.assertTrue(80 <= E.THEMED_CHEST_PRICE <= 140)
        self.assertGreater(E.THEMED_CHEST_PRICE / E.THEMED_CHEST_CARDS, E.CHEST_PRICE / E.CHEST_CARDS)
        self.assertLess(E.THEMED_CHEST_PRICE / E.THEMED_CHEST_CARDS, E.SINGLE_CARD_PRICE)


if __name__ == "__main__":
    unittest.main()
