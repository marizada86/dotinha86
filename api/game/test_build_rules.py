"""Regras de build do combate novo na API (SPEC-DOTA86-075-A R7 e R8): salvar, jogar com deck antigo, montador e
graduação do Pro Net, sempre com o catálogo novo no lugar do atual."""
from unittest import mock

from django.test import TestCase

from dota86 import builds as B
from dota86 import load_catalog, pve

from . import services as S
from .models import Card, Deck
from .tests import give, make_player

ON = load_catalog(combat_v2=True)


class BuildRulesApiTests(TestCase):
    def setUp(self):
        patcher = mock.patch.object(S, "catalog", return_value=ON)
        patcher.start()
        self.addCleanup(patcher.stop)

    def deck_cards(self, p, team="og_ti8"):
        slots, taken = [], set()
        for pos in (1, 2, 3, 4, 5):
            pro = next(x for x in ON.pros.values() if x.team == team and x.position == pos)
            hero = next(h for h in pro.signature_pool if pos in ON.heroes[h].positions and h not in taken)
            taken.add(hero)
            slots.append({"position": pos, "pro": give(p, "pro", pro.id, pro.required_rarity).pk,
                          "hero": give(p, "hero", hero, ON.heroes[hero].required_rarity).pk,
                          "starting": [give(p, "item", "tango").pk], "mid_items": [], "items": []})
        return slots

    def item(self, p, item_id):
        return give(p, "item", item_id, ON.items[item_id].required_rarity).pk

    def test_save_refuses_a_build_that_breaks_a_rule(self):
        p = make_player()
        slots = self.deck_cards(p)
        for bad, why in (([self.item(p, "glimmer_cape")], B.NOT_ROLE),
                         ([self.item(p, "butterfly"), self.item(p, "butterfly")], B.REPEATED)):
            slots[0]["items"] = bad
            with self.assertRaisesRegex(S.GameError, why):
                S.save_deck(p.pk, "d", "balanced", None, slots)
        slots[0]["items"] = [self.item(p, "butterfly")]
        slots[0]["mid_items"] = [self.item(p, "battle_fury")]          # completo no Mid vale no combate novo
        self.assertTrue(S.save_deck(p.pk, "d", "balanced", None, slots).pk)

    def test_old_deck_still_opens_and_plays_without_wearing_the_ignored_item(self):
        p = make_player(pve_cleared=6)
        slots = self.deck_cards(p)
        wrong = self.item(p, "glimmer_cape")
        slots[0]["items"] = [wrong]
        deck = Deck.objects.create(owner=p, name="antigo", tactic="balanced", slots=slots)
        preview = S.deck_preview(p, deck)
        self.assertEqual(preview["build"][1]["items"][0]["loja"], "fora da regra")
        match = S.battle_pve(p.pk, deck.pk, 6)
        self.assertNotIn(wrong, match.rewards["worn_cards"])
        card = Card.objects.get(pk=wrong)
        self.assertEqual(card.durability, card.durability_max)

    def test_montador_respects_role_and_the_mid_already_chosen(self):
        p = make_player()
        slots = self.deck_cards(p)
        slots[0]["mid_items"] = [self.item(p, "power_treads")]
        for item_id in ON.items:
            self.item(p, item_id)
            self.item(p, item_id)
        filled = S.fill_items(p, "balanced", slots)
        by_id = {c.pk: c.card_id for c in p.cards.all()}
        for row in filled:
            mid = slots[row["position"] - 1]["mid_items"]
            ids = [by_id[x] for x in [*row["starting"], *mid, *row["items"]]]
            self.assertFalse(any(B.problems(ON, row["position"], ids)), (row["position"], ids))
            self.assertTrue(row["items"])

    def test_pro_net_graduation_deck_follows_the_rules(self):
        p = make_player()
        give(p, "item", "wraith_band")                    # não serve às posições 3, 4 e 5
        region = next(iter(pve.career_regions()))
        deck = S._pronet_graduation(p, None, region)
        by_id = {c.pk: c.card_id for c in p.cards.all()}
        for slot in deck.slots:
            ids = [by_id[x] for x in slot["starting"]]
            self.assertEqual(len(ids), 1)
            self.assertEqual(B.problems(ON, slot["position"], ids), [None])
