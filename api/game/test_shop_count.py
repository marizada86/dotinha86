"""Compra de 1 a 8 baús numa chamada (PLAN-DOTA86-028 B-002, SPEC-DOTA86-024): tudo ou nada."""
import json

from django.test import Client, TestCase

from dota86 import economy as E

from . import services as S
from .models import Card, Ledger
from .tests import make_player

VIP_CHESTS = E.DAILY_LIMITS["vip"]["chests"]


class OpenManyChestsTest(TestCase):
    def state(self, p):
        p.refresh_from_db()
        return (p.points, p.chests_bought, p.free_chests_claimed, p.starter_chests_left, p.pity_epic,
                p.pity_legendary, p.cards.count(), Ledger.objects.filter(player=p).count())

    def test_paid_returns_one_list_per_chest_and_one_entry_each(self):
        p = make_player(points=E.CHEST_PRICE * 3)
        lists = S.open_chests(p.pk, "paid", 3)
        self.assertEqual([len(x) for x in lists], [E.CHEST_CARDS] * 3)
        self.assertEqual(self.state(p)[:2], (0, 3))
        self.assertEqual(Ledger.objects.filter(player=p, action="chest_paid").count(), 3)

    def test_themed_many(self):
        p = make_player(points=E.THEMED_CHEST_PRICE * 2)
        lists = S.open_chests(p.pk, "themed", 2, "position", 4)
        self.assertEqual([len(x) for x in lists], [E.THEMED_CHEST_CARDS] * 2)
        self.assertEqual(self.state(p)[:2], (0, 2))

    def test_short_of_points_charges_nothing(self):
        p = make_player(points=E.CHEST_PRICE * 3 - 1)
        before = self.state(p)
        with self.assertRaisesMessage(S.GameError, "Pontos insuficientes"):
            S.open_chests(p.pk, "paid", 3)
        self.assertEqual(self.state(p), before)

    def test_over_daily_limit_charges_nothing(self):
        limit = E.DAILY_LIMITS["free"]["chests"]
        p = make_player(points=E.CHEST_PRICE * VIP_CHESTS)
        S.open_chests(p.pk, "paid", limit - 1)
        before = self.state(p)
        with self.assertRaisesMessage(S.GameError, "Limite diário de baús atingido"):
            S.open_chests(p.pk, "paid", 2)
        self.assertEqual(self.state(p), before)

    def test_vip_buys_eight_at_once(self):
        p = make_player(points=E.CHEST_PRICE * VIP_CHESTS, subscriber=True)
        self.assertEqual(len(S.open_chests(p.pk, "paid", VIP_CHESTS)), VIP_CHESTS)
        self.assertEqual(self.state(p)[:2], (0, VIP_CHESTS))

    def test_invalid_count_changes_nothing(self):
        p = make_player(points=E.CHEST_PRICE * 20, subscriber=True)
        before = self.state(p)
        for count in (0, -1, VIP_CHESTS + 1, "2", 2.5, True, None):
            with self.assertRaisesMessage(S.GameError, "Quantidade de baús inválida"):
                S.open_chests(p.pk, "paid", count)
        self.assertEqual(self.state(p), before)

    def test_starter_and_free_are_all_or_nothing(self):
        p = make_player()
        before = self.state(p)
        with self.assertRaises(S.GameError):
            S.open_chests(p.pk, "starter", E.STARTER_CHESTS + 1)
        with self.assertRaises(S.GameError):
            S.open_chests(p.pk, "free", E.DAILY_LIMITS["free"]["free_chests"] + 1)
        self.assertEqual(self.state(p), before)
        self.assertEqual(len(S.open_chests(p.pk, "starter", E.STARTER_CHESTS)), E.STARTER_CHESTS)
        self.assertEqual(self.state(p)[3], 0)

    def test_endpoint_shape_with_and_without_count(self):
        p = make_player(points=E.CHEST_PRICE * 3)
        c = Client()
        c.force_login(p.user)

        def post(body):
            return c.post("/api/shop/chest", json.dumps(body), content_type="application/json")

        one = post({"source": "paid"}).json()                       # sem count: lista de cartas, como antes
        self.assertEqual(len(one), E.CHEST_CARDS)
        self.assertIn("card_id", one[0])
        many = post({"source": "paid", "count": 1}).json()          # com count: uma lista por baú
        self.assertEqual([len(x) for x in many], [E.CHEST_CARDS])
        bad = post({"source": "paid", "count": 2})
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(bad.json()["error"], "Pontos insuficientes")
        self.assertEqual(post({"source": "paid", "count": None}).status_code, 400)
        p.refresh_from_db()
        self.assertEqual((p.points, p.chests_bought), (E.CHEST_PRICE, 2))
        self.assertEqual(Card.objects.filter(owner=p).count(), E.CHEST_CARDS * 2)
