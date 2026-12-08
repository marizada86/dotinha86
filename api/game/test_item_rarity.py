"""Garantia da sorte acumulada sem item (PLAN-DOTA86-024 F1): o interruptor nasce desligado."""
from unittest import mock

from django.test import TestCase

from dota86 import economy as E

from . import services as S
from .tests import make_player


def all_items(rng, n=E.CHEST_CARDS):
    return [("item_complete", "common")] * n


class PityNoItemTests(TestCase):
    def draw(self, no_item):
        p = make_player("sorte")
        p.pity_epic = E.PITY["epic"]                                  # a garantia de Épica+ vence neste baú
        p.save(update_fields=["pity_epic"])
        with mock.patch.object(E, "draw_chest_slots", all_items), mock.patch.object(E, "PITY_NO_ITEM", no_item):
            return S._draw_chest(p)

    def test_default_guarantee_can_land_on_an_item(self):
        cards = self.draw(False)
        self.assertEqual((cards[0].kind, cards[0].rarity), ("item", "epic"))

    def test_guarantee_never_lands_on_an_item_when_on(self):
        cards = self.draw(True)
        self.assertIn(cards[0].kind, ("hero", "pro", "team"))
        self.assertEqual(cards[0].rarity, "epic")
        self.assertTrue(all(c.kind == "item" for c in cards[1:]))     # o resto do baú segue como sorteado


class ItemChestGuaranteeTests(TestCase):
    """PLAN-DOTA86-074 A1: no Baú de Itens a carta garantida é um item; nos outros temáticos nada muda."""

    def open(self, theme, position=None):
        p = make_player(f"tema_{theme}", points=1000)
        p.pity_epic = E.PITY["epic"]
        p.save(update_fields=["pity_epic"])
        with mock.patch.object(E, "draw_rarity", lambda rng, kind=None: "common"):
            return S.open_chest(p.pk, "themed", theme, position)

    def test_item_chest_guarantee_is_an_item(self):
        cards = self.open("items")
        self.assertEqual((cards[0].kind, cards[0].rarity), ("item", "epic"))
        self.assertTrue(all(c.kind == "item" for c in cards))

    def test_hero_chest_guarantee_stays_a_hero(self):
        cards = self.open("heroes")
        self.assertEqual((cards[0].kind, cards[0].rarity), ("hero", "epic"))
