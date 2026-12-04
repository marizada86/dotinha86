"""Melhorias por 1 Marizete (SPEC-DOTA86-051). Central falsa, sem rede."""
import uuid
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, RequestFactory, TestCase, override_settings

from dota86 import perks as P

from . import federation as F
from . import services as S
from . import wallet as W
from .models import Ledger, WalletDelivery, WalletIntent
from .test_account import CENTRAL, FakeCentral, make_player

OPEN_ALL = P.product_id("open_all")


class RefundingCentral(FakeCentral):
    def call(self, path, *, data=None, token=None):
        if path.endswith("/void"):
            pid = path.split("/")[2]
            self.queue = [{**e, "action": "void"} if e["purchaseId"] == pid else e for e in self.queue]
            return {}
        if path.endswith("/void-ack"):
            self.balance += self.price
            self.queue = [e for e in self.queue if e["purchaseId"] not in path]
            return {"state": "compensated"}
        return super().call(path, data=data, token=token)


@override_settings(**CENTRAL, WALLET_PERKS_ENABLED=True)
class PerkPurchaseTest(TestCase):
    def setUp(self):
        self.p = make_player()
        self.central = RefundingCentral(price=1)
        for target, value in (("delegated", ("conta-1", "token")), ("configured_wallet", self.central)):
            patcher = patch.object(W, target, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.req = RequestFactory().post("/api/wallet/intents")

    def prepare(self, product=OPEN_ALL):
        return W.prepare(self.req, self.p, product)["intent"]

    def confirm(self, intent):
        return W.confirm(self.req, self.p, intent["id"], str(uuid.uuid4()))

    def refused(self, code, call, *args):
        with self.assertRaises(W.WalletError) as ctx:
            call(*args)
        self.assertEqual(ctx.exception.code, code)

    def test_buys_without_use_or_fragments_once(self):
        before = (self.p.points, self.p.fragments, self.p.subscriber_until)
        quote = self.prepare()
        self.assertEqual((quote["price"], quote["label"]), (1, "Melhoria: Mãos extras"))
        body, status = self.confirm(quote)
        self.assertEqual((status, body["intent"]["state"]), (200, "delivered"))
        self.p.refresh_from_db()
        self.assertEqual(self.p.perks, ["open_all"])
        self.assertEqual((self.p.points, self.p.fragments, self.p.subscriber_until), before)
        self.assertEqual(self.central.balance, 99)
        self.assertEqual(Ledger.objects.get(player=self.p, action="marizetes_delivery").detail["perk"], "open_all")
        self.confirm(quote)                                   # repetir a confirmação não cobra nem entrega de novo
        self.assertEqual(self.central.balance, 99)
        self.refused("perk_owned", self.prepare)

    def test_same_event_applies_one_deck_slot(self):
        self.central.queue = []
        quote = self.prepare(P.product_id("deck_slots"))
        with patch.object(W, "reconcile", return_value={}):
            self.confirm(quote)
        event = self.central.queue[0]
        W.project(event)
        W.project(event)
        self.p.refresh_from_db()
        self.assertEqual((S.deck_slots(self.p), WalletDelivery.objects.count()), (2, 1))
        self.confirm(self.prepare(P.product_id("deck_slots")))
        self.p.refresh_from_db()
        self.assertEqual(S.deck_slots(self.p), 3)
        self.p.deck_slots = P.DECK_SLOTS_MAX
        self.p.save()
        self.refused("perk_owned", self.prepare, P.product_id("deck_slots"))

    def test_already_owned_at_delivery_is_refunded(self):
        with patch.object(W, "reconcile", return_value={}):
            quote = self.prepare()
            self.confirm(quote)
        self.p.perks = ["open_all"]                           # Fundador ou grant_perk no meio do caminho
        self.p.save()
        W.reconcile(self.central)                             # pede o estorno
        W.reconcile(self.central)                             # o void volta pela fila
        self.p.refresh_from_db()
        self.assertEqual((self.p.perks, self.central.balance), (["open_all"], 100))
        self.assertEqual(WalletIntent.objects.get(pk=quote["id"]).state, "compensated")

    def test_refusals(self):
        self.refused("invalid_product", self.prepare, "dota86_perk_nada")
        with override_settings(DOTA86_WHEEL_ON=False):
            self.refused("perk_unavailable", self.prepare, P.product_id("wheel_multi"))
        with override_settings(WALLET_PERKS_ENABLED=False):
            self.refused("perk_unavailable", self.prepare)
        quote = self.prepare()
        self.p.perks = ["open_all"]
        self.p.save()
        self.refused("perk_owned", self.confirm, quote)       # orçamento antigo: não cobra
        self.p.perks, self.p.playtester = [], True
        self.p.save()
        self.refused("perk_owned", self.prepare)
        self.assertEqual(self.central.balance, 100)

    def test_pending_purchase_blocks_the_other_path(self):
        with patch.object(W, "reconcile", return_value={}):
            self.confirm(self.prepare())
        self.refused("purchase_pending", self.prepare)
        with self.assertRaisesMessage(S.GameError, "em andamento"):
            S.buy_perk(self.p.pk, "open_all")

    def test_bench_list_shows_the_price_only_when_buyable(self):
        row = lambda: next(x for x in S.perks_state(self.p) if x["id"] == "open_all")
        self.assertEqual((row()["marizetes"], row()["product"]), (1, OPEN_ALL))
        with override_settings(WALLET_PERKS_ENABLED=False):
            self.assertIsNone(row()["marizetes"])
        self.p.playtester = True
        self.assertIsNone(row()["marizetes"])

    def test_product_ids_fit_the_column(self):
        limit = WalletIntent._meta.get_field("product").max_length
        self.assertLessEqual(max(len(P.product_id(k)) for k in P.PERKS), limit)


@override_settings(**CENTRAL)
class BenchReturnTest(TestCase):
    def test_callback_returns_to_the_bench_after_renewal(self):
        user = get_user_model().objects.create(username="mz_bancada")

        def finish(fed, request):
            request.dota86_return_to = "bancada"
            return user
        with patch.object(F.AccountFederation, "finish", autospec=True, side_effect=finish):
            r = Client().get("/api/auth/federation/callback?state=x&code=y")
        self.assertTrue(r["Location"].endswith("#/combate?bancada"))
