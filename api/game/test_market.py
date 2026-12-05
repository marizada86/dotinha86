from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import StringIO
from threading import Barrier
from uuid import uuid4

from django.core.management import call_command
from django.db import close_old_connections
from django.test import TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature
from django.utils import timezone

from . import auctions, services, trades
from .models import Auction, Card, ChatMember, Ledger, ProfilePreference, Trade
from .tests import make_player


@override_settings(DOTA86_MARKET_ENABLED=True, DOTA86_MARKET_PILOT_IDS=None)
class TradeTests(TestCase):
    def setUp(self):
        self.ana = make_player("marketana", nick="Ana")
        self.bia = make_player("marketbia", nick="Bia")
        self.cai = make_player("marketcai", nick="Caio")
        self.offered = Card.objects.create(owner=self.ana, kind="pro", card_id="pro-test", rarity="rare", market_origin="shop", level=4, xp=420)
        self.requested = Card.objects.create(owner=self.bia, kind="item", card_id="item-test", rarity="common", market_origin="career",
                                             durability=1, durability_max=4)
        self.use(self.bia)
        self.assertEqual(self.post("preferences", policy="public").status_code, 200)
        self.assertEqual(self.post("listing", card_id=self.requested.pk, listed=True).status_code, 200)

    def use(self, player):
        self.client.force_login(player.user)

    def post(self, endpoint, **data):
        return self.client.post(f"/api/market/trades/{endpoint}", data, content_type="application/json")

    def offer(self, **data):
        return self.post("create", **{"nick": "Bia", "offered": [self.offered.pk], "requested": [self.requested.pk],
                                     "nonce": str(uuid4()), **data})

    def test_accept_revalidates_and_transfers_once(self):
        self.use(self.ana)
        nonce = str(uuid4())
        result = self.offer(nonce=nonce)
        self.assertEqual(result.status_code, 200, result.json())
        key = result.json()["id"]
        self.assertEqual(self.offer(nonce=nonce).json()["id"], key)
        self.use(self.cai)
        self.assertEqual(self.client.get("/api/market/trades").json()["pending"], [])
        self.assertEqual(self.post("action", trade_id=key, action="prepare").status_code, 400)
        third_card = Card.objects.create(owner=self.cai, kind="hero", card_id="hero-test", rarity="common", market_origin="shop")
        competing = self.offer(offered=[third_card.pk]).json()["id"]
        self.use(self.bia)
        self.assertEqual(self.post("action", trade_id=key, action="accept").status_code, 400)
        self.assertEqual(self.post("action", trade_id=key, action="prepare").status_code, 200)
        Trade.objects.filter(pk=key).update(reviewed_at=timezone.now()-timedelta(seconds=4))
        self.assertEqual(self.post("action", trade_id=key, action="accept").json()["status"], "accepted")
        self.assertEqual(self.post("action", trade_id=key, action="accept").json()["status"], "accepted")
        self.assertEqual(Trade.objects.get(pk=competing).status, "invalid")
        self.assertEqual(Ledger.objects.filter(action="market_trade").count(), 2)
        self.offered.refresh_from_db()
        self.requested.refresh_from_db()
        self.assertEqual((self.offered.owner_id, self.offered.level, self.offered.xp), (self.bia.pk, 1, 0))
        self.assertEqual((self.requested.owner_id, self.requested.durability, self.requested.durability_max), (self.ana.pk, 1, 4))

    def test_unknown_cards_and_blocked_players_are_unavailable(self):
        legacy = Card.objects.create(owner=self.bia, kind="pro", card_id="legacy", rarity="common")
        self.assertEqual(self.post("listing", card_id=legacy.pk, listed=True).status_code, 400)
        self.client.post("/api/friends/change", {"action": "block", "nick": "Ana"}, content_type="application/json")
        self.use(self.ana)
        self.assertEqual(self.client.get("/api/market/trades/inventory?nick=Bia").status_code, 400)
        self.assertEqual(self.offer().status_code, 400)

    def test_counter_replaces_parent_and_can_invert_value_order(self):
        self.use(self.ana)
        original = self.offer().json()["id"]
        self.use(self.bia)
        counter = self.offer(parent=original, offered=[self.requested.pk], requested=[self.offered.pk])
        self.assertEqual(counter.status_code, 200, counter.json())
        self.assertEqual(Trade.objects.get(pk=original).status, "countered")
        self.use(self.ana)
        self.assertEqual(self.post("action", trade_id=counter.json()["id"], action="decline").json()["status"], "declined")
        self.use(self.bia)
        self.assertEqual(len(self.client.get("/api/market/trades").json()["history"]), 2)

    def test_trade_chat_reference_rechecks_viewer_and_listing(self):
        for player in (self.ana, self.bia):
            ChatMember.objects.create(player=player)
        response = self.client.post("/api/chat/send", {
            "channel": "trades", "market_ref": self.requested.pk, "message": "", "nonce": str(uuid4()),
        }, content_type="application/json")
        self.assertEqual(response.status_code, 200, response.json())
        self.use(self.ana)
        self.assertEqual(self.client.get("/api/chat/feed").json()["messages"], [])
        shown = self.client.get("/api/chat/feed?channel=trades").json()["messages"][0]
        self.assertEqual(shown["market"]["card"]["id"], self.requested.pk)
        forged = self.client.post("/api/chat/send", {
            "channel": "trades", "market_ref": self.requested.pk, "message": "", "nonce": str(uuid4()),
        }, content_type="application/json")
        self.assertEqual(forged.status_code, 400)
        self.use(self.bia)
        self.post("preferences", policy="none")
        self.use(self.ana)
        self.assertEqual(self.client.get("/api/chat/feed?channel=trades").json()["messages"][0]["market"], {"state": "unavailable"})


@override_settings(DOTA86_MARKET_ENABLED=True, DOTA86_MARKET_PILOT_IDS=None)
class AuctionTests(TestCase):
    def setUp(self):
        self.seller = make_player("auctionana", nick="Ana", points=10)
        self.first = make_player("auctionbia", nick="Bia", points=100)
        self.second = make_player("auctioncaio", nick="Caio", points=100)
        self.card = Card.objects.create(owner=self.seller, kind="item", card_id="auction-test", rarity="common",
                                        market_origin="shop", durability=2, durability_max=4)
        self.client.force_login(self.seller.user)

    def post(self, endpoint, **data):
        return self.client.post(f"/api/market/auctions/{endpoint}", data, content_type="application/json")

    def create(self):
        response = self.post("create", card_id=self.card.pk, minimum=40, nonce=str(uuid4()))
        self.assertEqual(response.status_code, 200, response.json())
        return Auction.objects.get(pk=response.json()["id"])

    def test_outbid_refund_extension_and_idempotent_settlement(self):
        row = self.create()
        self.card.refresh_from_db()
        self.assertTrue(self.card.market_reserved)
        with self.assertRaises(services.GameError):
            services.dismantle(self.seller.pk, [self.card.pk])
        self.client.force_login(self.first.user)
        nonce = str(uuid4())
        first = self.post("bid", auction_id=row.pk, amount=40, nonce=nonce)
        self.assertEqual(first.status_code, 200, first.json())
        self.assertEqual(self.post("bid", auction_id=row.pk, amount=40, nonce=nonce).json(), first.json())
        self.assertEqual(self.post("bid", auction_id=row.pk, amount=41, nonce=str(uuid4())).status_code, 400)
        now = timezone.now()
        Auction.objects.filter(pk=row.pk).update(created=now-timedelta(hours=24)+timedelta(seconds=30), ends=now+timedelta(seconds=30))
        self.client.force_login(self.second.user)
        self.assertEqual(self.post("bid", auction_id=row.pk, amount=41, nonce=str(uuid4())).status_code, 200)
        row.refresh_from_db()
        self.assertGreater(row.ends, now+timedelta(seconds=110))
        self.first.refresh_from_db()
        self.second.refresh_from_db()
        self.assertEqual((self.first.points, self.second.points), (100, 59))
        Auction.objects.filter(pk=row.pk).update(ends=timezone.now()-timedelta(seconds=1))
        self.assertTrue(auctions.settle(row.pk))
        self.assertFalse(auctions.settle(row.pk))
        row.refresh_from_db()
        self.card.refresh_from_db()
        self.seller.refresh_from_db()
        self.assertEqual((row.status, row.fee, self.seller.points), ("sold", 3, 48))
        self.assertEqual((self.card.owner_id, self.card.durability, self.card.market_reserved), (self.second.pk, 2, False))
        self.assertEqual(Ledger.objects.filter(action="market_sale").count(), 1)

    def test_no_bid_worker_releases_card_and_closes_chat_preview(self):
        row = self.create()
        ChatMember.objects.create(player=self.seller)
        chat = self.client.post("/api/chat/send", {"channel": "auctions", "market_ref": row.pk, "message": "",
                                                  "nonce": str(uuid4())}, content_type="application/json")
        self.assertEqual(chat.status_code, 200, chat.json())
        self.assertEqual(self.client.get("/api/chat/feed?channel=auctions").json()["messages"][0]["market"]["state"], "active")
        Auction.objects.filter(pk=row.pk).update(ends=timezone.now()-timedelta(seconds=1))
        call_command("market_settle", stdout=StringIO())
        row.refresh_from_db()
        self.card.refresh_from_db()
        preview = self.client.get("/api/chat/feed?channel=auctions").json()["messages"][0]["market"]
        self.assertEqual(preview["state"], "closed")
        self.assertEqual((row.status, self.card.owner_id, self.card.market_reserved), ("expired", self.seller.pk, False))


@override_settings(DOTA86_MARKET_ENABLED=True, DOTA86_MARKET_PILOT_IDS=None)
class MarketConcurrencyTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_two_acceptances_cannot_transfer_the_same_card(self):
        recipient = make_player("race-recipient", nick="Bia")
        senders = [make_player(f"race-{nick}", nick=nick) for nick in ("Ana", "Caio")]
        target = Card.objects.create(owner=recipient, kind="item", card_id="race-target", rarity="common",
                                     market_origin="shop", trade_listed=True)
        ProfilePreference.objects.create(player=recipient, trade_visibility="public")
        proposals = []
        for sender in senders:
            card = Card.objects.create(owner=sender, kind="pro", card_id="race-offer", rarity="common", market_origin="shop")
            proposals.append(trades.create(sender, "Bia", [card.pk], [target.pk], uuid4())["id"])
        Trade.objects.filter(pk__in=proposals).update(reviewed_at=timezone.now()-timedelta(seconds=4))
        barrier = Barrier(2, timeout=8)

        def accept(key):
            close_old_connections()
            try:
                barrier.wait()
                return trades.respond(recipient, key, "accept")["status"]
            except services.GameError:
                return "rejected"
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as workers:
            self.assertCountEqual(workers.map(accept, proposals), ["accepted", "rejected"])
        target.refresh_from_db()
        self.assertIn(target.owner_id, [sender.pk for sender in senders])
        self.assertEqual(Ledger.objects.filter(action="market_trade").count(), 2)
