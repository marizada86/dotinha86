"""Raridade dos itens (PLAN-DOTA86-024 F1): tabela própria para itens, teto no pacote inicial e garantia sem item.

Os três botões (tabela de itens, teto Rara no pacote inicial, garantia sem item) são o padrão desde a F1b (ECON-r13: I2).
Desligados (`LEGACY`), o sorteio é o de antes, número a número.
"""
import random
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from dota86 import chests  # noqa: E402
from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog  # noqa: E402

I2 = {"common": 0.90, "rare": 0.085, "epic": 0.013, "legendary": 0.002}


def legacy():
    """Desliga os três botões: o comportamento de antes da F1."""
    return (mock.patch.object(E, "ITEM_RARITY_ODDS", None), mock.patch.object(E, "STARTER_ITEM_MAX_RARITY", None),
            mock.patch.object(E, "PITY_NO_ITEM", False))


def old_draw(rng, n=E.CHEST_CARDS):
    """O sorteio de antes da F1, copiado, para provar que o padrão não mudou."""
    types = list(E.CARD_TYPE_WEIGHTS)
    rars = list(E.RARITY_ODDS)
    return [(rng.choices(types, [E.CARD_TYPE_WEIGHTS[t] for t in types])[0],
             rng.choices(rars, [E.RARITY_ODDS[r] for r in rars])[0]) for _ in range(n)]


class DefaultsTests(unittest.TestCase):
    def test_defaults_are_the_econ13_choice(self):
        self.assertEqual(E.ITEM_RARITY_ODDS, I2)
        self.assertEqual(E.STARTER_ITEM_MAX_RARITY, "rare")
        self.assertTrue(E.PITY_NO_ITEM)
        self.assertEqual(E.SINGLE_CARD_PRICE, 30)
        self.assertAlmostEqual(sum(E.ITEM_RARITY_ODDS.values()), 1.0)

    def test_legacy_draw_is_identical_to_the_old_one(self):
        a, b, c = legacy()
        with a, b, c:
            for seed in range(20):
                self.assertEqual(E.draw_chest_slots(random.Random(seed), 50), old_draw(random.Random(seed), 50))
            for seed in range(5):
                x, y = random.Random(seed), random.Random(seed)
                self.assertEqual([E.draw_rarity(x) for _ in range(30)],
                                 [y.choices(list(E.RARITY_ODDS), list(E.RARITY_ODDS.values()))[0] for _ in range(30)])


class ItemTableTests(unittest.TestCase):
    def test_items_use_their_own_table_and_others_keep_theirs(self):
        with mock.patch.object(E, "ITEM_RARITY_ODDS", I2):
            self.assertIs(E.rarity_odds("item_complete"), I2)
            self.assertIs(E.rarity_odds("item"), I2)
            self.assertIs(E.rarity_odds("item_initial"), I2)
            for kind in ("hero", "pro", "team"):
                self.assertIs(E.rarity_odds(kind), E.RARITY_ODDS)
            rng = random.Random(7)
            items = epic_items = others = epic_others = 0
            for t, r in E.draw_chest_slots(rng, 200_000):
                if E.is_item(t):
                    items += 1
                    epic_items += r in ("epic", "legendary")
                else:
                    others += 1
                    epic_others += r in ("epic", "legendary")
            self.assertAlmostEqual(epic_items / items, 0.015, delta=0.003)       # I2: Épica+ de item ~1,5%
            self.assertAlmostEqual(epic_others / others, 0.08, delta=0.006)      # os outros tipos seguem em 8%

    def test_tables_sum_to_one(self):
        self.assertAlmostEqual(sum(I2.values()), 1.0)

    def test_themed_item_chest_uses_the_item_table(self):
        cat = load_catalog()
        with mock.patch.object(E, "ITEM_RARITY_ODDS", I2):
            rng = random.Random(3)
            n = hit = 0
            for _ in range(8000):
                for kind, _cid, rar in chests.themed_chest(cat, rng, "items"):
                    n += 1
                    hit += rar in ("epic", "legendary")
        self.assertAlmostEqual(hit / n, 0.015, delta=0.004)


class StarterCapTests(unittest.TestCase):
    def test_clamp(self):
        with mock.patch.object(E, "STARTER_ITEM_MAX_RARITY", "rare"):
            self.assertEqual(E.clamp_starter_item("item", "legendary"), "rare")
            self.assertEqual(E.clamp_starter_item("item_complete", "epic"), "rare")
            self.assertEqual(E.clamp_starter_item("item", "common"), "common")
            self.assertEqual(E.clamp_starter_item("hero", "legendary"), "legendary")      # só item
        with mock.patch.object(E, "STARTER_ITEM_MAX_RARITY", None):
            self.assertEqual(E.clamp_starter_item("item", "legendary"), "legendary")      # sem teto

    def test_starter_pack_never_has_an_epic_or_better_item(self):
        cat = load_catalog()
        bad = 0
        with mock.patch.object(E, "STARTER_ITEM_MAX_RARITY", "rare"):
            for seed in range(150):
                for box in chests.starter_chests(cat, random.Random(seed)):
                    bad += sum(1 for k, _c, r in box if k == "item" and r in ("epic", "legendary"))
        self.assertEqual(bad, 0)
        # sem o teto, o mesmo gerador acusa o problema (guarda do teste)
        with mock.patch.object(E, "STARTER_ITEM_MAX_RARITY", None), mock.patch.object(E, "ITEM_RARITY_ODDS", None):
            some = sum(1 for seed in range(150) for box in chests.starter_chests(cat, random.Random(seed))
                       for k, _c, r in box if k == "item" and r in ("epic", "legendary"))
        self.assertGreater(some, 0)

    def test_cap_does_not_touch_other_types(self):
        cat = load_catalog()
        with mock.patch.object(E, "STARTER_ITEM_MAX_RARITY", "rare"):
            seen = {r for seed in range(200) for box in chests.starter_chests(cat, random.Random(seed))
                    for k, _c, r in box if k != "item"}
        self.assertTrue({"epic", "legendary"} & seen)


class PityNoItemTests(unittest.TestCase):
    def test_guaranteed_kind_is_never_an_item(self):
        rng = random.Random(1)
        kinds = {E.draw_non_item_kind(rng) for _ in range(500)}
        self.assertTrue(kinds <= {"hero", "pro", "team"})
        self.assertEqual(kinds, {"hero", "pro", "team"})


if __name__ == "__main__":
    unittest.main()
