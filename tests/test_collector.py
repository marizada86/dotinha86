"""Caminho do colecionador e conquistas (PLAN-DOTA86-013: deck_gaps, dicas, catálogo de conquistas)."""
import random
import unittest

from dota86 import achievements as A
from dota86 import collector as K
from dota86 import economy as E
from dota86 import pve
from dota86 import rules as R
from dota86.catalog import load_catalog

CAT = load_catalog()


def pro_of(pos):
    return sorted(p.id for p in CAT.pros.values() if p.position == pos)[0]


def full_collection():
    """Pro da posição, herói apto distinto e 1 item completo por lane."""
    cards, heroes = [], set()
    item = sorted(i for i, it in CAT.items.items() if it.tier == "complete" and it.required_rarity == "common")[0]
    for pos in R.POSITIONS:
        h = sorted(h.id for h in CAT.heroes.values() if pos in h.positions and h.id not in heroes)[0]
        heroes.add(h)
        cards += [("pro", pro_of(pos), "common", None), ("hero", h, "common", None),
                  ("item", item, "common", R.RARITY_DURABILITY["common"])]
    return cards


class DeckGapsTests(unittest.TestCase):
    def test_full_collection_has_no_gaps(self):
        cards = full_collection()
        self.assertEqual(K.deck_gaps(CAT, cards), [])
        lu, _ = pve.autofill(CAT, cards)
        self.assertTrue(K.lineup_complete(CAT, lu))

    def test_missing_pro_hero_and_item(self):
        cards = full_collection()
        cards = [c for c in cards if not (c[0] == "pro" and CAT.pros[c[1]].position == 2)]
        cards.remove(next(c for c in cards if c[0] == "item"))
        gaps = K.deck_gaps(CAT, cards)
        self.assertIn({"pos": 2, "need": "pro"}, gaps)
        self.assertEqual(sum(g["need"] == "item" for g in gaps), 1)

    def test_broken_and_expensive_initial_items_do_not_count(self):
        cards = [c for c in full_collection() if c[0] != "item"]
        broken = sorted(i for i, it in CAT.items.items() if it.tier == "complete")[0]
        dear = [i for i, it in CAT.items.items() if it.tier == "initial" and it.cost > R.STARTING_GOLD]
        cards.append(("item", broken, "common", 0))
        cards += [("item", i, "common", R.RARITY_DURABILITY["common"]) for i in dear]
        self.assertEqual(sum(g["need"] == "item" for g in K.deck_gaps(CAT, cards)), 5)

    def test_hero_matching_uses_multi_position_heroes(self):
        """Herói de várias posições não pode esconder outro: o emparelhamento acha a melhor cobertura."""
        cards = full_collection()
        m = K._hero_matching(CAT, {c[1] for c in cards if c[0] == "hero"})
        self.assertEqual(sorted(m), list(R.POSITIONS))

    def test_autofill_is_complete_whenever_there_are_no_gaps(self):
        """O "Preencher com a coleção" fecha o deck completo sempre que deck_gaps diz que dá."""
        from dota86 import chests
        n = 0
        for seed in range(400):
            rng = random.Random(seed)
            cards = [K._card(c) for _ in range(6) for c in chests.random_cards(CAT, rng, E.CHEST_CARDS)]
            if K.deck_gaps(CAT, cards):
                continue
            n += 1
            lu, _ = pve.autofill(CAT, cards)
            self.assertTrue(K.lineup_complete(CAT, lu), f"seed {seed}")
        self.assertGreater(n, 30)

    def test_partial_autofill_leaves_gaps_empty(self):
        """D4: com pros/heróis de menos, o Preencher monta o que dá; a lane sem pro ou herói fica vazia."""
        cards = [c for c in full_collection() if not (c[0] == "pro" and CAT.pros[c[1]].position == 2)]
        cards = [c for c in cards if c[0] != "pro" or CAT.pros[c[1]].position != 2]
        with self.assertRaises(ValueError):
            pve.autofill(CAT, cards[:3])
        lu, keys = pve.autofill(CAT, [c for c in cards if c[0] != "pro" or CAT.pros[c[1]].position != 4][:9],
                                partial=True)
        self.assertIsNone(lu)
        self.assertTrue(any(k["pro"] is None or k["hero"] is None for k in keys["slots"].values()))
        for k in keys["slots"].values():
            if k["hero"] is None:
                self.assertEqual((k["starting"], k["items"]), ([], []))

    def test_off_position_deck_is_not_complete(self):
        lu, _ = pve.autofill(CAT, full_collection())
        lu.slots[0].pro_id, lu.slots[1].pro_id = lu.slots[1].pro_id, lu.slots[0].pro_id
        self.assertFalse(K.lineup_complete(CAT, lu))


class TipsTests(unittest.TestCase):
    def kw(self, **over):
        base = dict(discovered=set(), forges_left=1, points=160, fragments=10, singles_left=4, chests_left=5,
                    free_chest_left=True)
        return {**base, **over}

    def test_forge_for_missing_item_when_discovered(self):
        cards = full_collection()
        cards.remove(next(c for c in cards if c[0] == "item"))
        item = next(i for i, row in CAT.items.items() if row.tier == "complete" and row.required_rarity == "rare")
        t = K.tips(CAT, cards, **self.kw(discovered={item}))
        self.assertEqual(t[0]["tool"], "forge")
        self.assertEqual(t[0]["card"], item)

    def test_single_for_missing_pro(self):
        cards = [c for c in full_collection() if not (c[0] == "pro" and CAT.pros[c[1]].position == 3)]
        t = K.tips(CAT, cards, **self.kw())
        self.assertEqual((t[0]["pos"], t[0]["tool"]), (3, "single"))

    def test_position_chest_only_when_singles_are_not_enough(self):
        cards = [c for c in full_collection() if c[0] == "item"]          # nenhum pro nem herói: 10 buracos
        t = K.tips(CAT, cards, **self.kw(points=400))
        self.assertIn("themed_position", [x["tool"] for x in t])
        cards = [c for c in full_collection()
                 if not (c[0] in ("pro", "hero") and (CAT.pros[c[1]].position if c[0] == "pro" else None) == 4)]
        cards = [c for c in cards if not (c[0] == "hero" and 4 in CAT.heroes[c[1]].positions
                                          and c[1] == K._hero_matching(CAT, {c[1]}).get(4))]
        self.assertNotIn("themed_position", [x["tool"] for x in K.tips(CAT, cards, **self.kw())])

    def test_each_gap_gets_exactly_one_tip(self):
        """Sem dica repetida: uma posição resolvida pelo Baú de Posição não recebe avulsa, e vice-versa."""
        from dota86 import chests
        for seed in range(200):
            rng = random.Random(seed)
            cards: list = []
            for i in range(E.STARTER_CHESTS):
                cards += [K._card(c) for c in chests.starter_chest(CAT, rng, i, cards)]
            gaps = K.deck_gaps(CAT, cards)
            for pts in (0, 80, 160, 400):
                t = [x for x in K.tips(CAT, cards, **self.kw(points=pts)) if x["need"] != "rarity"]
                covered = []
                for x in t:
                    covered += [(x["pos"], "pro"), (x["pos"], "hero")] if x["need"] == "pro+hero" else [(x["pos"], x["need"])]
                want = sorted((g["pos"], g["need"]) for g in gaps)
                self.assertEqual(sorted(c for c in covered if c in want), want, f"seed {seed} pts {pts}")
                self.assertEqual(len(covered), len(set(covered)), f"seed {seed} pts {pts}: {t}")
                spent = sum({"single": E.SINGLE_CARD_PRICE, "themed_position": E.THEMED_CHEST_PRICE}.get(x["tool"], 0)
                            for x in t)
                self.assertLessEqual(spent, pts)

    def test_without_money_points_to_free_chest_then_pve(self):
        cards = [c for c in full_collection() if not (c[0] == "pro" and CAT.pros[c[1]].position == 1)]
        self.assertEqual(K.tips(CAT, cards, **self.kw(points=0))[0]["tool"], "free_chest")
        broke = self.kw(points=0, free_chest_left=False)
        self.assertEqual(K.tips(CAT, cards, **broke)[0]["tool"], "wait")      # 4 pros: não dá para jogar
        spare = next(c for c in full_collection() if c[0] == "pro" and CAT.pros[c[1]].position == 2)
        self.assertEqual(K.tips(CAT, cards + [spare], **broke)[0]["tool"], "pve")

    def test_with_points_and_no_single_left_says_to_wait(self):
        cards = [c for c in full_collection() if not (c[0] == "pro" and CAT.pros[c[1]].position == 1)]
        t = K.tips(CAT, cards, **self.kw(points=100, singles_left=0, chests_left=0, free_chest_left=False))[0]
        self.assertEqual(t["tool"], "wait")
        self.assertLessEqual(len(t["text"]), 160)

    def test_fuse_tip_for_pairs(self):
        cards = full_collection() + [("hero", "doom", "common", None)] * 2
        tools = [t["tool"] for t in K.tips(CAT, cards, **self.kw())]
        self.assertEqual(tools, ["fuse"])
        tools = [t["tool"] for t in K.tips(CAT, cards, **self.kw(fragments=0))]
        self.assertEqual(tools, ["dismantle"])

    def test_texts_fit_the_balloon(self):
        for seed in range(30):
            rng = random.Random(seed)
            cards: list = []
            from dota86 import chests
            for i in range(E.STARTER_CHESTS):
                cards += [K._card(c) for c in chests.starter_chest(CAT, rng, i, cards)]
            for t in K.tips(CAT, cards, **self.kw(discovered={c[1] for c in cards if c[0] == "item"})):
                self.assertLessEqual(len(t["text"]), 160)


class AchievementTests(unittest.TestCase):
    def test_ids_unique_and_fields(self):
        self.assertEqual(len(A.BY_ID), len(A.ACHIEVEMENTS))
        self.assertEqual(len(A.ACHIEVEMENTS), 36)                      # 25 + 10 de coleção completa (B-003) + Olheiro (B-007)
        self.assertEqual(len({a.title for a in A.ACHIEVEMENTS}), 36)    # cada título é de uma conquista só
        for a in A.ACHIEVEMENTS:
            self.assertIn(a.category, A.CATEGORIES)
            self.assertIn(a.title_rarity, R.RARITIES)
            self.assertTrue(a.title and a.name and a.condition)

    def test_empty_facts_unlock_nothing(self):
        self.assertEqual(A.unlocked({}), [])

    def test_arena_needs_deck_and_amateur(self):
        amateur = len(pve.CIRCUITS[0].stages)
        self.assertNotIn(A.ARENA, A.unlocked({"deck_complete": True, "pve_cleared": amateur - 1}))
        self.assertNotIn(A.ARENA, A.unlocked({"pve_cleared": amateur}))
        got = A.unlocked({"deck_complete": True, "pve_cleared": amateur})
        self.assertIn(A.ARENA, got)
        self.assertIn("deck-completo", got)
        self.assertNotIn("regional", got)

    def test_secret_is_hidden_until_unlocked(self):
        a = A.BY_ID["virada-no-late"]
        self.assertEqual(A.view(a, {})["name"], "???")
        self.assertIsNone(A.view(a, {})["title"])
        self.assertEqual(A.view(a, {}, at="2026-12-01")["title"], "Comeback")

    def test_progress(self):
        v = A.view(A.BY_ID["forja-diaria"], {"forge_days": 4})
        self.assertEqual(v["progress"], {"value": 4, "target": A.FORGE_DAYS})

    def test_comeback(self):
        self.assertTrue(A.is_comeback({"early": -3, "mid": -5, "late": 9}, "A"))
        self.assertFalse(A.is_comeback({"early": -3, "mid": 1, "late": 9}, "A"))
        self.assertTrue(A.is_comeback({"early": 2, "mid": 4, "late": -9}, "B", side="B"))
        self.assertFalse(A.is_comeback({"early": -3, "mid": -5}, "B"))

    def test_no_currency(self):
        """D8: a conquista só dá título (não há campo de recompensa)."""
        for a in A.ACHIEVEMENTS:
            self.assertFalse(hasattr(a, "reward"))


if __name__ == "__main__":
    unittest.main()
