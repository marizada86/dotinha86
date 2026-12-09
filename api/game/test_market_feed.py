"""Feed de drops do Mercado (PLAN-DOTA86-080)."""
from datetime import timedelta
from unittest import mock
from uuid import uuid4

from django.test import TestCase, override_settings
from django.utils import timezone

from . import market_feed, services
from .models import Card, DefenseDeck, DropFeedEntry, Friendship, PlayerBlock, ProfilePreference
from .tests import make_player

ON = dict(DOTA86_MARKET_ENABLED=True, DOTA86_MARKET_PILOT_IDS=None, DOTA86_MARKET_FEED_ON=True)


def drop(owner, rarity="epic", origin="shop", kind="pro", code="pro-test", listed=False, record=True):
    card = Card.objects.create(owner=owner, kind=kind, card_id=code, rarity=rarity, market_origin=origin, trade_listed=listed,
                               **({"durability": 3, "durability_max": 3} if kind == "item" else {}))
    if record:
        market_feed.record(owner, [card], origin)
    return card


def prefer(player, **fields):
    ProfilePreference.objects.update_or_create(player=player, defaults=fields)


@override_settings(**ON)
class RecordTests(TestCase):
    def setUp(self):
        self.ana = make_player("feedana", nick="Ana")

    def test_records_rare_or_better_from_shop_and_career_only(self):
        for rarity in ("common", "rare", "epic", "legendary"):
            drop(self.ana, rarity)
        drop(self.ana, "epic", origin="starter")
        drop(self.ana, "epic", origin="career")
        self.assertEqual(sorted(DropFeedEntry.objects.values_list("rarity", flat=True)),
                         ["epic", "epic", "legendary", "rare"])

    @override_settings(DOTA86_MARKET_FEED_ON=False)
    def test_switch_off_records_nothing(self):
        drop(self.ana)
        self.assertFalse(DropFeedEntry.objects.exists())

    def test_friends_or_private_profile_records_nothing(self):
        for value in ("friends", "private"):
            prefer(self.ana, visibility=value)
            drop(self.ana)
        self.assertFalse(DropFeedEntry.objects.exists())

    def test_failure_never_breaks_the_chest(self):
        with mock.patch.object(DropFeedEntry.objects, "bulk_create", side_effect=RuntimeError("boom")), self.assertLogs(market_feed.log, "ERROR"):
            card = drop(self.ana)
        self.assertTrue(Card.objects.filter(pk=card.pk).exists())
        self.assertFalse(DropFeedEntry.objects.exists())

    def test_autolist_needs_public_trades_and_the_switch(self):
        prefer(self.ana, trade_visibility="friends", feed_autolist=True)
        drop(self.ana)
        self.assertFalse(Card.objects.filter(trade_listed=True).exists())
        prefer(self.ana, trade_visibility="public", feed_autolist=False)
        drop(self.ana)
        self.assertFalse(Card.objects.filter(trade_listed=True).exists())
        prefer(self.ana, trade_visibility="public", feed_autolist=True)
        drop(self.ana)
        self.assertEqual(Card.objects.filter(trade_listed=True).count(), 1)

    def test_real_chest_records_drops(self):
        player = services.ensure_player(self.ana.user)
        with mock.patch.object(market_feed, "record") as record:
            services.open_chest(player.pk, "free")
        record.assert_called()

    def test_prune_removes_old_entries(self):
        drop(self.ana)
        DropFeedEntry.objects.update(created=timezone.now() - market_feed.RETENTION - timedelta(minutes=1))
        drop(self.ana)
        self.assertEqual(market_feed.prune(), 1)
        self.assertEqual(DropFeedEntry.objects.count(), 1)


@override_settings(**ON)
class FeedViewTests(TestCase):
    def setUp(self):
        self.ana = make_player("feedvana", nick="Ana")
        self.bia = make_player("feedvbia", nick="Bia")
        self.cai = make_player("feedvcai", nick="Caio")
        prefer(self.bia, trade_visibility="public")
        self.client.force_login(self.ana.user)

    def get(self, **query):
        return self.client.get("/api/market/feed", query)

    def rows(self, **query):
        response = self.get(**query)
        self.assertEqual(response.status_code, 200, response.content)
        return response.json()["entries"]

    def test_listed_drop_is_tradable_and_exposes_the_card_id(self):
        card = drop(self.bia, listed=True)
        (row,) = self.rows()
        self.assertTrue(row["tradable"])
        self.assertEqual((row["nick"], row["card"]["id"], row["card"]["rarity"]), ("Bia", card.pk, "epic"))

    def test_unlisted_drop_is_hidden_by_default_and_without_id_when_shown(self):
        drop(self.bia)
        self.assertEqual(self.rows(), [])
        (row,) = self.rows(tradable=0)
        self.assertFalse(row["tradable"])
        self.assertNotIn("id", row["card"])
        self.assertTrue(row["reason"])

    def test_own_drops_are_not_listed(self):
        drop(self.ana, listed=True)
        self.assertEqual(self.rows(tradable=0), [])

    def test_visibility_and_blocks(self):
        drop(self.bia, listed=True)
        prefer(self.bia, visibility="private")
        self.assertEqual(self.rows(tradable=0), [])
        prefer(self.bia, visibility="friends")
        Friendship.objects.create(first=self.ana, second=self.bia, requested_by_first=True, status="accepted")
        self.assertEqual(self.rows(tradable=0), [])      # o Feed é só de perfil público (D2)
        prefer(self.bia, visibility="public")
        self.assertEqual(len(self.rows()), 1)
        PlayerBlock.objects.create(blocker=self.bia, blocked=self.ana)
        self.assertEqual(self.rows(tradable=0), [])

    def test_inactive_owner_disappears(self):
        drop(self.bia, listed=True)
        self.bia.user.is_active = False
        self.bia.user.save()
        self.assertEqual(self.rows(tradable=0), [])

    def test_card_that_changed_hands_or_is_busy_is_not_tradable(self):
        card = drop(self.bia, listed=True)
        card.locked = True
        card.save()
        self.assertEqual(self.rows(), [])
        card.locked = False
        card.owner = self.cai
        card.save()
        (row,) = self.rows(tradable=0)
        self.assertFalse(row["tradable"])

    def test_owner_policy_none_hides_the_proposal(self):
        drop(self.bia, listed=True)
        prefer(self.bia, trade_visibility="none")
        self.assertEqual(self.rows(), [])

    def test_item_at_zero_durability_is_not_tradable(self):
        card = drop(self.bia, kind="item", code="item-test", listed=True)
        Card.objects.filter(pk=card.pk).update(durability=0)
        self.assertEqual(self.rows(), [])

    def test_defense_deck_card_is_not_tradable(self):
        card = drop(self.bia, listed=True)
        DefenseDeck.objects.create(player=self.bia, snapshot={}, index=1.0, market_card_ids=[card.pk])
        self.assertEqual(self.rows(), [])

    def test_filters_and_pagination(self):
        for index in range(35):
            drop(self.bia, rarity="rare" if index % 2 else "legendary", listed=True)
        first = self.get().json()
        self.assertEqual(len(first["entries"]), market_feed.PAGE)
        self.assertTrue(first["next"])
        rest = self.get(before=first["next"]).json()
        self.assertEqual(len(rest["entries"]), 35 - market_feed.PAGE)
        self.assertIsNone(rest["next"])
        self.assertEqual({row["card"]["rarity"] for row in self.rows(rarity="rare")}, {"rare"})
        self.assertEqual(self.get(rarity="common").status_code, 400)
        self.assertEqual(self.get(kind="x").status_code, 400)
        self.assertEqual(self.get(before="abc").status_code, 400)

    def test_old_drops_expire(self):
        drop(self.bia, listed=True)
        DropFeedEntry.objects.update(created=timezone.now() - market_feed.RETENTION - timedelta(minutes=1))
        self.assertEqual(self.rows(tradable=0), [])

    def test_pending_proposal_count(self):
        card = drop(self.bia, listed=True)
        mine = Card.objects.create(owner=self.ana, kind="pro", card_id="mine", rarity="legendary", market_origin="shop")
        self.client.post("/api/market/trades/create", {"nick": "Bia", "offered": [mine.pk], "requested": [card.pk], "nonce": str(uuid4())},
                         content_type="application/json")
        (row,) = self.rows()
        self.assertEqual(row["proposals"], 1)

    def test_proposal_from_the_feed_uses_the_existing_trade_flow(self):
        card = drop(self.bia, listed=True)
        mine = Card.objects.create(owner=self.ana, kind="pro", card_id="mine", rarity="legendary", market_origin="shop")
        (row,) = self.rows()
        response = self.client.post("/api/market/trades/create", {"nick": row["nick"], "offered": [mine.pk], "requested": [row["card"]["id"]],
                                                                  "nonce": str(uuid4())}, content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content)

    @override_settings(DOTA86_MARKET_FEED_ON=False)
    def test_switch_off_means_404(self):
        self.assertEqual(self.get().status_code, 404)
        self.assertEqual(self.client.get("/api/me").json()["market_feed"], False)

    @override_settings(DOTA86_MARKET_PILOT_IDS=frozenset())
    def test_outside_the_pilot_means_404(self):
        self.assertEqual(self.get().status_code, 404)

    def test_pilot_hides_owners_outside_it(self):
        drop(self.bia, listed=True)
        with override_settings(DOTA86_MARKET_PILOT_IDS=frozenset({self.ana.pk})):
            self.assertEqual(self.rows(tradable=0), [])

    def test_preferences_and_me_flag(self):
        self.assertTrue(self.client.get("/api/me").json()["market_feed"])
        response = self.client.post("/api/market/feed/preferences", {"autolist": True}, content_type="application/json")
        self.assertEqual(response.json(), {"autolist": True})
        self.assertTrue(self.get().json()["autolist"])
        self.assertEqual(self.client.post("/api/market/feed/preferences", {"autolist": "sim"}, content_type="application/json").status_code, 400)

    def test_deleting_the_account_removes_entries(self):
        drop(self.bia, listed=True)
        self.bia.delete()
        self.assertFalse(DropFeedEntry.objects.exists())

    def test_name_filter(self):
        drop(self.bia, listed=True, code=next(iter(services.catalog().pros)))
        name = services.catalog().pros[next(iter(services.catalog().pros))].name
        self.assertEqual(len(self.rows(q=name[:3])), 1)
        self.assertEqual(self.rows(q="zzzzzz-nada"), [])
