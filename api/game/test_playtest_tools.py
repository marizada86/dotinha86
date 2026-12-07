import json
import uuid

from django.test import Client, TestCase, override_settings

from . import achievements as AC
from . import guide
from . import services as S
from .models import (Achievement, Card, Deck, Ledger, Match, Player, PlaytestBatch, SandboxDeck, WheelState)
from .tests import make_player


@override_settings(DEBUG=True)
class PlaytestAccountToolTests(TestCase):
    def setUp(self):
        self.player = make_player("reset_tools", playtester=True, points=900, fragments=800, deck_slots=5)
        self.client = Client()
        self.client.force_login(self.player.user)

    def post(self, body, client=None):
        return (client or self.client).post("/api/playtest/tools", json.dumps(body), content_type="application/json")

    def test_reset_restores_new_game_state_and_keeps_audit_identity(self):
        p = self.player
        p.vip_trial_used = True
        p.pve_cleared = 7
        p.starter_chests_left = 0
        p.pity_epic = 6
        p.guide = {"seen": ["fuse"]}
        p.title = "old-title"
        p.patch_seen = "old-patch"
        p.perks = ["repair_all"]
        p.favorite_items = ["black_king_bar"]
        p.decks_saved = 5
        p.save()
        old = Ledger.objects.create(player=p, action="chest_starter", points_after=p.points,
                                    fragments_after=p.fragments, detail={"test": True})
        card = Card.objects.create(owner=p, kind="pro", card_id="test-pro", rarity="common")
        deck = Deck.objects.create(owner=p, name="Real", slots=[])
        Match.objects.create(owner=p, deck=deck, mode="pve", stage=1, opponent="bot", seed=3, won=True,
                             reason="destroyed", ended_phase="late")
        SandboxDeck.objects.create(owner=p, name="Sandbox", deck={"v": 1})
        PlaytestBatch.objects.create(owner=p, a={}, b={}, a_name="A", b_name="B", n=50, seed0=1)
        Achievement.objects.create(player=p, achievement_id="old")
        WheelState.objects.create(player=p, spins=5, window=1)
        operation = str(uuid.uuid4())

        response = self.post({"action": "reset_account", "operation_id": operation})
        self.assertEqual(response.status_code, 200, response.content)
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments, p.starter_chests_left), (160, 10, 5))
        self.assertEqual((p.pve_cleared, p.pity_epic, p.vip_trial_used), (0, 0, False))
        self.assertEqual((p.title, p.patch_seen, p.perks, p.deck_slots, p.decks_saved), ("", "", [], None, 0))
        self.assertEqual(p.career_progress, S.new_player_career_progress())
        self.assertEqual(p.favorite_items, [])
        self.assertTrue(p.playtester)
        self.assertEqual(p.user.username, "reset_tools")
        self.assertEqual((Card.objects.filter(owner=p).count(), p.decks.count(), p.matches.count()), (0, 0, 0))
        self.assertEqual((p.sandbox_decks.count(), p.playtest_batches.count(), p.achievements.count()), (0, 0, 0))
        self.assertFalse(WheelState.objects.filter(player=p).exists())
        self.assertTrue(Ledger.objects.filter(pk=old.pk).exists())
        self.assertFalse(Ledger.progress(p).filter(action="chest_starter").exists())
        self.assertEqual(S.chests_opened(p), 0)
        self.assertNotIn("chest_starter", guide._ledger_actions(p))
        self.assertEqual(Ledger.objects.filter(player=p, operation_id=operation).count(), 1)

        repeated = self.post({"action": "reset_account", "operation_id": operation})
        self.assertEqual(repeated.status_code, 200)
        self.assertEqual(Ledger.objects.filter(player=p, action="playtest_account_reset").count(), 1)
        self.assertEqual((Card.objects.filter(owner=p).count(), p.matches.count()), (0, 0))

    def test_balance_adjustment_is_bounded_audited_and_idempotent(self):
        p = self.player
        operation = str(uuid.uuid4())
        body = {"action": "adjust_balance", "operation_id": operation, "resource": "points", "delta": 500,
                "reason": "Testar loja com saldo maior"}
        response = self.post(body)
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json(), {"resource": "points", "delta": 500, "points": 1400, "fragments": 800})
        self.assertEqual(self.post(body).json(), response.json())
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments), (1400, 800))

        negative = self.post({"action": "adjust_balance", "operation_id": str(uuid.uuid4()), "resource": "fragments",
                              "delta": -300, "reason": "Testar sem Fragmentos"})
        self.assertEqual(negative.status_code, 200, negative.content)
        self.assertEqual(negative.json()["fragments"], 500)
        led = Ledger.objects.filter(player=p, action="playtest_balance_adjustment")
        self.assertEqual(led.count(), 2)
        self.assertEqual(led.get(operation_id=operation).points_delta, 500)
        self.assertEqual(led.get(operation_id=operation).detail["signature"]["reason"], body["reason"])

        conflict = self.post({**body, "delta": 501})
        self.assertEqual(conflict.status_code, 400)
        for bad in ({"resource": "points", "delta": -2000, "reason": "below zero"},
                    {"resource": "invalid", "delta": 1, "reason": "bad resource"},
                    {"resource": "points", "delta": 0, "reason": "zero"},
                    {"resource": "points", "delta": 1.5, "reason": "float"},
                    {"resource": "points", "delta": 1, "reason": ""}):
            r = self.post({"action": "adjust_balance", "operation_id": str(uuid.uuid4()), **bad})
            self.assertEqual(r.status_code, 400)

    def test_adjustment_rejects_overflow_and_reset_waits_for_listed_cards(self):
        p = self.player
        p.points = 2_147_483_647
        p.save(update_fields=["points"])
        r = self.post({"action": "adjust_balance", "operation_id": str(uuid.uuid4()), "resource": "points",
                       "delta": 1, "reason": "overflow"})
        self.assertEqual(r.status_code, 400)
        card = Card.objects.create(owner=p, kind="pro", card_id="listed", rarity="common", trade_listed=True)
        before = (p.points, p.fragments, p.progress_generation)
        r = self.post({"action": "reset_account", "operation_id": str(uuid.uuid4())})
        self.assertEqual(r.status_code, 400)
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments, p.progress_generation), before)
        self.assertTrue(Card.objects.filter(pk=card.pk).exists())
        self.assertFalse(Ledger.objects.filter(player=p, action="playtest_account_reset").exists())

    def test_non_playtester_cannot_use_new_tools(self):
        other = make_player("reset_tools_denied")
        client = Client()
        client.force_login(other.user)
        for action in ("reset_account", "adjust_balance"):
            response = self.post({"action": action, "operation_id": str(uuid.uuid4()), "resource": "points",
                                  "delta": 10, "reason": "test"}, client)
            self.assertEqual(response.status_code, 403)

