"""Pacote inicial aleatório (PLAN-DOTA86-013, E7′) e baús temáticos (PLAN-DOTA86-012)."""
import random
import unittest
from unittest import mock
from collections import Counter

from dota86 import chests as C
from dota86 import collector
from dota86 import economy as E
from dota86 import pve
from dota86 import rules as R
from dota86.catalog import load_catalog
from dota86.match import play_match

CAT = load_catalog()


def as_collection(cards):
    return [(k, i, r, R.RARITY_DURABILITY[r] if k == "item" else None) for k, i, r in cards]


class ChestBonusTests(unittest.TestCase):
    def test_bonus_uses_the_configured_probability_and_excludes_items_and_common(self):
        pool = C.pools(CAT)
        rng = random.Random(86)
        self.assertEqual(E.CHEST_BONUS_RATE, 0.20)
        with mock.patch.object(rng, "random", return_value=0.20):
            self.assertIsNone(C.draw_chest_bonus(pool, rng))
        with mock.patch.object(rng, "random", return_value=0.199):
            self.assertIsNotNone(C.draw_chest_bonus(pool, rng))
        for _ in range(100):
            kind, cid, rarity = C.draw_chest_bonus(pool, rng, rate=1)
            self.assertIn(kind, {"hero", "pro", "team"})
            self.assertIn(cid, pool[kind])
            self.assertIn(rarity, {"rare", "epic", "legendary"})


class StarterChestTests(unittest.TestCase):
    def test_five_chests_of_seven(self):
        boxes = C.starter_chests(CAT, random.Random(1))
        self.assertEqual(len(boxes), E.STARTER_CHESTS)
        for b in boxes:
            self.assertEqual(len(b), E.CHEST_CARDS)

    def test_no_visible_theme_normal_odds(self):
        """PLAN-DOTA86-013 D1: os baús iniciais são comuns e aleatórios (chances normais de raridade)."""
        rars = Counter(r for seed in range(300) for b in C.starter_chests(CAT, random.Random(seed))[:4]
                       for k, _c, r in b if not E.is_item(k))        # itens têm tabela própria (PLAN-024 F1)
        self.assertAlmostEqual(rars["common"] / sum(rars.values()), E.RARITY_ODDS["common"], delta=0.03)

    def test_hidden_floor_covers_positions(self):
        """Piso: pros de STARTER_FLOOR posições e heróis aptos (sem repetir) a STARTER_FLOOR posições."""
        for seed in range(300):
            cards = as_collection([c for b in C.starter_chests(CAT, random.Random(seed)) for c in b])
            self.assertGreaterEqual(len({CAT.pros[i].position for k, i, *_ in cards if k == "pro"}),
                                    E.STARTER_FLOOR["pro"])
            heroes = {i for k, i, *_ in cards if k == "hero"}
            self.assertGreaterEqual(len(collector._hero_matching(CAT, heroes)), E.STARTER_FLOOR["hero"])

    def test_every_starter_pack_makes_a_team(self):
        """PLAN-DOTA86-073 §9-B C3: 5 pro-players e 5 heróis diferentes em qualquer pacote. 1915 é um caso em que o
        último baú, sozinho, não tinha carta para trocar."""
        for seed in [*range(600), 1915]:
            boxes = C.starter_chests(CAT, random.Random(seed))
            for kind, least in E.STARTER_DISTINCT.items():
                got = {i for b in boxes for k, i, _r in b if k == kind}
                self.assertGreaterEqual(len(got), least, f"seed {seed} {kind}")
            self.assertEqual([len(b) for b in boxes], [E.CHEST_CARDS] * E.STARTER_CHESTS)

    def test_floor_only_touches_last_chest(self):
        a = C.starter_chests(CAT, random.Random(11), floor={"pro": 5, "hero": 5})
        b = C.starter_chests(CAT, random.Random(11), floor={"pro": 0, "hero": 0})
        self.assertEqual(a[:4], b[:4])

    def test_e7_prime_day_one_completes_the_deck(self):
        """E7′ revisto em 2026-12-02 (2 pacotes avulsos por janela, piso mantido em 3 e 3; ECON-r16): na primeira janela
        quase toda conta nova completa o deck (medido 269/300); com os pacotes da janela seguinte, todas."""
        def completed(windows):
            with mock.patch.dict(E.DAILY_LIMITS["free"], singles=E.DAILY_LIMITS["free"]["singles"] * windows):
                done = 0
                for seed in range(300):
                    cards, info = collector.new_player_day_one(CAT, random.Random(seed))
                    self.assertGreaterEqual(info["points_left"], 0)
                    if info["complete"]:
                        done += 1
                        CAT.validate_lineup(pve.autofill(CAT, cards)[0])
                return done
        self.assertGreaterEqual(completed(1), 260)
        self.assertEqual(completed(2), 300)

    def test_day_one_deck_beats_first_stage_mostly(self):
        rng, wins, played, seed = random.Random(7), 0, 0, 500
        while played < 40:                  # só contas que completaram o deck no dia 1 (a taxa delas é o E7′)
            cards, info = collector.new_player_day_one(CAT, random.Random(seed))
            seed += 1
            if not info["complete"]:
                continue
            played += 1
            lu = pve.collection_deck(CAT, cards)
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
