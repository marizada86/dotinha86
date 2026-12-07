import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier, Lock
from unittest.mock import patch

from django.db import close_old_connections
from django.test import TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature
from django.utils import timezone

from . import diamonds as D, wallet as W
from . import auctions, trades
from .models import Auction, Card, DiamondEntry, ProfilePreference, Trade, WalletDelivery, WalletIntent
from .services import GameError
from .test_account import CENTRAL, FakeCentral, make_player


class ConversionCentral(FakeCentral):
    def __init__(self):
        super().__init__()
        self.by_key = {}
        self.lock = Lock()
        self.drop_reply = self.drop_ack = self.drop_void_ack = False
        self.void_instead_of_credit = False
        self.funding = "sandbox"

    def call(self, path, *, data=None, token=None):
        with self.lock:
            if path == "/intents":
                self.price = data["quantity"]
                return {**super().call(path, data=data), "funding": self.funding}
            if path == "/purchases":
                key = data["key"]
                if key in self.by_key:
                    return self.by_key[key]
                self.price = self.intents[data["intentId"]]["quantity"]
                result = super().call(path, data=data, token=token)
                result["receipt"]["funding"] = self.funding
                self.queue[-1]["funding"] = self.funding
                if self.void_instead_of_credit:
                    self.queue[-1]["action"] = "void"
                    result["state"] = "void_pending"
                self.by_key[key] = result
                if self.drop_reply:
                    self.drop_reply = False
                    raise W.WalletError("wallet_unavailable", 503)
                return result
            if path.endswith("/void-ack"):
                if self.drop_void_ack:
                    self.drop_void_ack = False
                    raise W.WalletError("wallet_unavailable", 503)
                purchase_id = path.split("/")[2]
                self.balance += self.purchases[purchase_id]["quantity"]
                self.queue = [event for event in self.queue if event["purchaseId"] != purchase_id]
                return {"state": "compensated"}
            if path.endswith("/ack") and self.drop_ack:
                self.drop_ack = False
                raise W.WalletError("wallet_unavailable", 503)
            return super().call(path, data=data, token=token)


@override_settings(**{**CENTRAL, "LOCAL": True})
class ConversionTests(TestCase):
    def setUp(self):
        self.player = make_player()
        self.client.force_login(self.player.user)
        self.central = ConversionCentral()
        provider = patch.object(W, "conversion_provider", return_value=self.central)
        delegation = patch.object(W, "delegated", return_value=("conta-1", "token"))
        provider.start()
        self.delegation = delegation.start()
        self.addCleanup(provider.stop)
        self.addCleanup(delegation.stop)

    def post(self, path, data):
        return self.client.post(path, data, content_type="application/json")

    def quote(self, amount):
        response = self.post("/api/wallet/intents", {"product": D.PRODUCT, "quantity": amount})
        self.assertEqual(response.status_code, 200, response.json())
        return response.json()["intent"]

    def confirm(self, quote):
        return self.post(f"/api/wallet/intents/{quote['id']}", {"key": str(uuid.uuid4()), "quantity": 999})

    def test_conversion_through_api_and_immutable_quote(self):
        quote = self.quote(7)
        self.assertEqual((quote["quantity"], quote["price"]), (7, 7))
        self.assertEqual(self.quote(7)["id"], quote["id"])
        self.assertNotEqual(self.quote(9)["id"], quote["id"])
        for result in (self.confirm(quote), self.confirm(quote)):
            self.assertEqual(result.json()["intent"]["state"], "delivered")
        history = D.summary(self.player, sandbox=True)
        self.assertEqual((self.central.balance, history["available"], len(history["history"])), (93, 7, 1))
        self.assertEqual(history["history"][0]["source"], "marizetes_conversion")
        with patch.object(W, "configured_wallet", return_value=self.central):
            actual = self.client.get("/api/wallet").json()["diamonds"]
        self.assertEqual(actual, {"balance": 0, "reserved": 0, "available": 0, "history": [], "conversion_available": False})

    def test_real_conversion_is_closed_before_registering_an_intent(self):
        with override_settings(LOCAL=False):
            self.assertEqual(self.post("/api/wallet/intents", {"product": D.PRODUCT, "quantity": 5}).json(),
                             {"error": "diamond_conversion_unavailable"})
        self.assertFalse(WalletIntent.objects.exists())
        self.assertEqual(self.central.intents, {})

    def test_rejects_invalid_amount_unattested_funding_and_wrong_account(self):
        for amount in (0, -1, True, "5", 32768, 1.5):
            response = self.post("/api/wallet/intents", {"product": D.PRODUCT, "quantity": amount})
            self.assertEqual(response.json(), {"error": "wallet_invalid_quantity"}, amount)
        self.central.funding = "unattested"
        response = self.post("/api/wallet/intents", {"product": D.PRODUCT, "quantity": 5})
        self.assertEqual(response.json(), {"error": "diamond_quote_refused"})
        self.central.funding = "sandbox"
        quote = self.quote(5)
        self.delegation.return_value = ("outra-conta", "token")
        self.assertEqual(self.confirm(quote).status_code, 404)
        self.assertEqual(self.central.balance, 100)

    def test_timeout_after_debit_and_ack_retry_credit_exactly_once(self):
        quote = self.quote(8)
        self.central.drop_reply = True
        self.central.drop_ack = True
        first = self.confirm(quote)
        self.assertTrue(first.json()["pending"])
        self.assertEqual(self.central.balance, 92)
        self.assertEqual(D.summary(self.player, sandbox=True)["balance"], 0)
        self.assertEqual(self.confirm(quote).json()["intent"]["state"], "delivered")
        self.assertEqual(len(self.central.queue), 1)
        self.assertEqual(W.reconcile(self.central)["processed"], 1)
        self.assertEqual(self.central.queue, [])
        self.assertEqual((self.central.balance, D.summary(self.player, sandbox=True)["balance"], DiamondEntry.objects.count()),
                         (92, 8, 1))

    def test_compensation_retries_without_credit_and_synthetic_reset_is_isolated(self):
        quote = self.quote(6)
        self.central.void_instead_of_credit = self.central.drop_void_ack = True
        self.assertEqual(self.confirm(quote).json()["intent"]["state"], "void")
        self.assertEqual(self.central.balance, 94)
        self.assertFalse(DiamondEntry.objects.exists())
        self.assertEqual(W.reconcile(self.central)["processed"], 1)
        self.assertEqual(WalletIntent.objects.get(pk=quote["id"]).state, "compensated")
        self.assertEqual(self.central.balance, 100)
        self.assertEqual(WalletDelivery.objects.get().state, "void")
        self.central.void_instead_of_credit = False
        self.confirm(self.quote(6))
        self.central.balance = 100  # Nova dotação de teste da Central simulada.
        self.confirm(self.quote(6))
        self.assertEqual(D.summary(self.player, sandbox=True)["balance"], 12)
        self.assertEqual(D.summary(self.player)["balance"], 0)


class DiamondLedgerTests(TestCase):
    def test_reserve_capture_and_refund_are_idempotent(self):
        player = make_player()
        source = {"source": "qa", "sandbox": True}
        ref = uuid.uuid4()
        D.record(player, D.Kind.CREDIT, 10, reference=uuid.uuid4(), **source)
        D.record(player, D.Kind.RESERVE, 7, reference=ref, **source)
        self.assertEqual(D.summary(player, sandbox=True)["available"], 3)
        with self.assertRaises(GameError):
            D.record(player, D.Kind.SPEND, 4, reference=uuid.uuid4(), **source)
        first = D.record(player, D.Kind.CAPTURE, 7, reference=ref, **source)
        self.assertEqual(D.record(player, D.Kind.CAPTURE, 7, reference=ref, **source).pk, first.pk)
        with self.assertRaises(GameError):
            D.record(player, D.Kind.RELEASE, 7, reference=ref, **source)
        D.record(player, D.Kind.REFUND, 7, reference=ref, **source)
        D.record(player, D.Kind.REFUND, 7, reference=ref, **source)
        with self.assertRaises(GameError):
            D.record(player, D.Kind.REFUND, 6, reference=ref, **source)
        self.assertEqual(D.summary(player, sandbox=True)["available"], 10)
        self.assertEqual(DiamondEntry.objects.count(), 4)

    @override_settings(DOTA86_MARKET_ENABLED=True, DOTA86_MARKET_PILOT_IDS=None)
    def test_auction_and_trade_leave_both_diamond_balances_unchanged(self):
        seller = make_player("seller")
        buyer = make_player("buyer")
        seller.nick = "Vendedor"
        buyer.nick = "Comprador"
        seller.save(update_fields=["nick", "nick_key"])
        buyer.save(update_fields=["nick", "nick_key"])
        buyer.points = 100
        buyer.save(update_fields=["points"])
        for player in (seller, buyer):
            for sandbox in (False, True):
                D.record(player, D.Kind.CREDIT, 8, source="fixture", reference=uuid.uuid4(), sandbox=sandbox)
        auction_card = Card.objects.create(owner=seller, kind="hero", card_id="axe", rarity="common", market_origin="shop")
        listing = auctions.create(seller, auction_card.pk, 40, uuid.uuid4())["id"]
        auctions.bid(buyer, listing, 40, uuid.uuid4())
        Auction.objects.filter(pk=listing).update(ends=timezone.now() - timedelta(seconds=1))
        self.assertTrue(auctions.settle(listing))
        left = Card.objects.create(owner=seller, kind="hero", card_id="lina", rarity="common", market_origin="shop")
        right = Card.objects.create(owner=buyer, kind="hero", card_id="luna", rarity="common", market_origin="shop",
                                    trade_listed=True)
        ProfilePreference.objects.create(player=buyer, trade_visibility="public")
        proposal = trades.create(seller, buyer.nick, [left.pk], [right.pk], uuid.uuid4())["id"]
        Trade.objects.filter(pk=proposal).update(reviewed_at=timezone.now() - timedelta(seconds=4))
        self.assertEqual(trades.respond(buyer, proposal, "accept")["status"], "accepted")
        for player in (seller, buyer):
            for sandbox in (False, True):
                self.assertEqual(D.summary(player, sandbox=sandbox)["available"], 8)
        self.assertEqual(DiamondEntry.objects.count(), 4)


@override_settings(**{**CENTRAL, "LOCAL": True})
class DiamondConcurrencyTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_two_confirmations_debit_once_then_only_one_concurrent_spend_succeeds(self):
        player = make_player()
        central = ConversionCentral()

        def race(task):
            barrier = Barrier(2, timeout=8)

            def run():
                close_old_connections()
                try:
                    barrier.wait()
                    return task()
                finally:
                    close_old_connections()

            with ThreadPoolExecutor(max_workers=2) as workers:
                futures = [workers.submit(run) for _ in range(2)]
                return [future.result(timeout=20) for future in futures]

        with (patch.object(W, "conversion_provider", return_value=central),
              patch.object(W, "delegated", return_value=("conta-1", "token"))):
            quote = W.prepare(None, player, D.PRODUCT, 9)["intent"]
            race(lambda: W.confirm(None, player, quote["id"], str(uuid.uuid4())))
        self.assertEqual((central.balance, D.summary(player, sandbox=True)["available"]), (91, 9))
        self.assertEqual(DiamondEntry.objects.filter(kind=D.Kind.CREDIT).count(), 1)

        def spend():
            try:
                D.record(player, D.Kind.SPEND, 6, reference=uuid.uuid4(), source="qa", sandbox=True)
                return True
            except GameError:
                return False

        self.assertCountEqual(race(spend), [True, False])
        self.assertEqual(D.summary(player, sandbox=True)["available"], 3)
