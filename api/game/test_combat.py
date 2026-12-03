"""Coleção no modo Combate (SPEC-DOTA86-039, B-010c): os números e a ordem batem com o motor."""
from django.test import Client, TestCase

from dota86 import rules as R

from . import combat as CB
from . import services as S
from .models import Card
from .tests import make_player


class CombatViewTests(TestCase):
    def setUp(self):
        self.p = make_player("combate")
        self.cat = S.catalog()
        self.c = Client()
        self.c.force_login(self.p.user)
        self.pro = next(x for x in sorted(self.cat.pros.values(), key=lambda x: x.id) if x.position == 1)
        self.heroes = sorted((h for h in self.cat.heroes.values() if 1 in h.positions), key=lambda h: h.id)[:3]
        self.item = next(i for i in sorted(self.cat.items.values(), key=lambda i: i.id)
                         if i.tier == "complete" and sum(i.attrs.values()) > 0)

    def card(self, kind, card_id, rarity="common", **kw):
        return Card.objects.create(owner=self.p, kind=kind, card_id=card_id, rarity=rarity, **kw)

    def get(self):
        return self.c.get("/api/collection/combat").json()

    def test_order_and_numbers_match_the_engine(self):
        pro = self.card("pro", self.pro.id, level=5)
        cards = [self.card("hero", h.id) for h in self.heroes]
        rows = self.get()["positions"]["1"]["hero"]
        want = {h.card_id: CB._powers(self.cat, 1, pro, h) for h in cards}
        self.assertEqual([r["card"]["card_id"] for r in rows], sorted(want, key=lambda k: -sum(want[k].values())))
        for r in rows:
            self.assertEqual(r["power"], {ph: round(want[r["card"]["card_id"]][ph], 1) for ph in R.PHASES})

    def test_only_owned_and_by_position(self):
        self.card("pro", self.pro.id)
        out = self.get()["positions"]
        self.assertEqual(len(out["1"]["pro"]), 1)
        self.assertEqual([out[str(n)]["pro"] for n in (2, 3, 4, 5)], [[], [], [], []])
        self.assertIsNone(out["1"]["pro"][0]["total"])           # sem herói: sem número
        self.assertIsNone(out["1"]["pair"])

    def test_complete_item_counts_only_late_and_broken_counts_zero(self):
        self.card("pro", self.pro.id)
        self.card("hero", self.heroes[0].id)
        it = self.card("item", self.item.id, durability=5, durability_max=5)
        row = self.get()["positions"]["1"]["item"][0]
        self.assertEqual((row["power"]["early"], row["power"]["mid"]), (0, 0))
        self.assertGreater(row["power"]["late"], 0)
        it.durability = 0
        it.save()
        self.assertEqual(self.get()["positions"]["1"]["item"][0]["total"], 0)

    def test_stack_and_login(self):
        self.card("hero", self.heroes[0].id)
        self.card("hero", self.heroes[0].id)
        row = self.get()["positions"]["1"]["hero"][0]
        self.assertEqual((row["count"], row["in_deck"]), (2, False))
        self.assertEqual(Client().get("/api/collection/combat").status_code, 401)
