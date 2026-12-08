"""Sequência de compra e venda na API (SPEC-DOTA86-075-D, S6 e S7): salvar, prévia, conservação e defesa."""
from unittest import mock

from django.test import TestCase

from dota86 import builds as B
from dota86 import load_catalog
from dota86.snapshot import lineup_from_json, lineup_to_json

from . import services as S
from .models import Deck
from .test_build_rules import BuildRulesApiTests

ON = load_catalog(combat_v2=True)


class SalesApiTests(TestCase):
    deck_cards, item = BuildRulesApiTests.deck_cards, BuildRulesApiTests.item

    def setUp(self):
        patcher = mock.patch.object(S, "catalog", return_value=ON)
        patcher.start()
        self.addCleanup(patcher.stop)

    def build(self, sales):
        from .tests import make_player
        p = make_player()
        slots = self.deck_cards(p)
        slots[0]["starting"] = [self.item(p, "magic_wand")]
        slots[0]["mid_items"] = [self.item(p, "battle_fury")]
        slots[0]["sales"] = sales
        return p, slots

    def test_valid_sale_is_saved_and_goes_to_the_snapshot(self):
        p, slots = self.build([["magic_wand", "battle_fury"]])
        deck = S.save_deck(p.pk, "d", "balanced", None, slots)
        self.assertEqual(deck.slots[0]["sales"], [["magic_wand", "battle_fury"]])
        lu = S._lineup(p, deck.tactic, deck.team_card_id, deck.slots)[0]
        self.assertEqual(lineup_from_json(lineup_to_json(lu)).slot(1).sales, [("magic_wand", "battle_fury")])

    def test_invalid_or_malformed_sale_is_refused(self):
        p, slots = self.build([["battle_fury", "magic_wand"]])
        with self.assertRaisesRegex(S.GameError, B.NOT_SELLABLE):
            S.save_deck(p.pk, "d", "balanced", None, slots)
        for bad in ("x", [["magic_wand"]], [["magic_wand", "nao_existe"]], [[1, 2]]):
            slots[0]["sales"] = bad
            with self.assertRaisesRegex(S.GameError, "inválida"):
                S.save_deck(p.pk, "d", "balanced", None, slots)
        self.assertFalse(Deck.objects.filter(owner=p).exists())

    def test_preview_shows_the_steps_and_why_a_sale_no_longer_counts(self):
        p, slots = self.build([["magic_wand", "butterfly"]])
        preview = S.deck_draft_preview(p, "balanced", None, slots)
        sequence = preview["sequencia"][1]
        self.assertEqual(sequence["sales"], [B.NOT_IN_BUILD])
        self.assertEqual([s["item"] for s in sequence["steps"]], ["magic_wand", "battle_fury"])

    def test_editor_that_omits_the_sales_keeps_the_ones_still_valid(self):
        p, slots = self.build([["magic_wand", "battle_fury"]])
        deck = S.save_deck(p.pk, "d", "balanced", None, slots)
        slots[0].pop("sales")
        self.assertEqual(S.save_deck(p.pk, "d2", "balanced", None, slots, deck.pk).slots[0]["sales"],
                         [["magic_wand", "battle_fury"]])
        slots[0]["mid_items"] = [self.item(p, "butterfly")]          # o item da venda saiu da build
        self.assertEqual(S.save_deck(p.pk, "d3", "balanced", None, slots, deck.pk).slots[0]["sales"], [])

    def test_switch_off_has_no_sequence_in_the_preview(self):
        p, slots = self.build([])
        slots[0]["mid_items"] = []
        with mock.patch.object(S, "catalog", return_value=load_catalog(combat_v2=False)):
            self.assertNotIn("sequencia", S.deck_draft_preview(p, "balanced", None, slots))
