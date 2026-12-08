"""Fim das Marizetes como compra (PLAN-DOTA86-073 L4): com a porta dos Diamantes aberta, nada é vendido em Marizetes."""
from django.test import TestCase, override_settings

from dota86 import economy as E
from dota86 import perks as P

from . import patch_notes as PN
from . import services as S
from . import vip_shop as VS
from .tests import make_player

OPEN = {"VIP_SHOP_ENABLED": True, "VIP_SHOP_SANDBOX": False, "DIAMOND_SOURCE": "marizetes",
        "WALLET_ENABLED": True, "WALLET_PERKS_ENABLED": True}


class EndOfMarizeteSalesTests(TestCase):
    def setUp(self):
        self.p = make_player("fim")
        self.client.force_login(self.p.user)

    def facts(self):
        perks = {x["id"]: x["marizetes"] for x in S.perks_state(self.p)}
        numbers = self.client.get("/api/manual").json()["numbers"]
        notes = {patch["version"] for patch in PN._visible(PN.load())}
        return perks, "diamonds_only" in numbers, "2026-12-07.10" in notes

    @override_settings(**OPEN)
    def test_door_open_removes_every_marizete_sale(self):
        perks, manual, note = self.facts()
        self.assertEqual({v for v in perks.values()}, {None})
        self.assertTrue(all(VS.migrated(P.product_id(perk)) for perk in P.PERKS))
        self.assertTrue(all(VS.migrated(plan) for plan in E.MARIZETE_PRODUCTS))
        self.assertTrue(manual and note)

    @override_settings(**{**OPEN, "DIAMOND_SOURCE": ""})
    def test_door_closed_brings_both_ways_back(self):
        perks, manual, note = self.facts()
        self.assertIn(P.MARIZETE_PRICE, perks.values())
        self.assertFalse(any(VS.migrated(plan) for plan in E.MARIZETE_PRODUCTS))
        self.assertFalse(manual or note)
