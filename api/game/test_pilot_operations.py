from datetime import timedelta
from io import StringIO
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth.models import Permission
from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from . import pilot_operations as ops
from .market import snapshot
from .models import Auction, Card, ChatMessage, PilotOperation
from .tests import make_player


class PilotOperationsTests(TestCase):
    def setUp(self):
        self.player = make_player("pilot-operator")
        self.now = timezone.now()

    def test_cycle_settles_and_purges_once_and_reports_backlog(self):
        card = Card.objects.create(owner=self.player, kind="item", card_id="pilot-item", rarity="common",
                                   market_origin="shop", market_reserved=True)
        auction = Auction.objects.create(seller=self.player, card=card, nonce=uuid4(), minimum=40,
                                         snapshot=snapshot(card),
                                         created=self.now - timedelta(days=2), ends=self.now - timedelta(days=1))
        ChatMessage.objects.create(author=self.player, nonce=uuid4(), body="Antiga", created=self.now - timedelta(days=31))
        ChatMessage.objects.create(author=self.player, nonce=uuid4(), body="Nova", created=self.now)
        self.assertEqual(ops.status()["overdue_auctions"], 1)
        call_command("pilot_operations", once=True, stdout=StringIO())
        state = ops.status()
        auction.refresh_from_db()
        card.refresh_from_db()
        self.assertEqual(auction.status, Auction.Status.EXPIRED)
        self.assertFalse(card.market_reserved)
        self.assertEqual(list(ChatMessage.objects.values_list("body", flat=True)), ["Nova"])
        self.assertEqual(state["overdue_auctions"], 0)
        self.assertEqual(state["tasks"][ops.MARKET]["result"], {"settled": 1})
        self.assertEqual(state["tasks"][ops.CHAT]["result"]["messages"], 1)
        with patch.object(ops.timezone, "now", return_value=self.now + timedelta(hours=23)):
            self.assertIsNone(ops.run_cycle()[ops.CHAT])
        with patch.object(ops.timezone, "now", return_value=self.now + timedelta(hours=24, seconds=10)):
            self.assertTrue(ops.run_cycle()[ops.CHAT])

    def test_task_failure_rolls_back_then_is_retried_and_keeps_last_failure(self):
        def fail():
            ChatMessage.objects.create(author=self.player, nonce=uuid4(), body="Reverter")
            raise RuntimeError("Falha simulada")

        with self.assertLogs(ops.logger, level="ERROR"):
            self.assertFalse(ops.run_if_due(ops.CHAT, fail))
        self.assertFalse(ChatMessage.objects.exists())
        self.assertEqual(ops.status()["tasks"][ops.CHAT]["status"], "failed")
        with patch.object(ops.timezone, "now", return_value=self.now + timedelta(seconds=30)):
            self.assertIsNone(ops.run_if_due(ops.CHAT, ops.chat.purge))
        with patch.object(ops.timezone, "now", return_value=self.now + timedelta(minutes=2)):
            self.assertTrue(ops.run_if_due(ops.CHAT, ops.chat.purge))
            self.assertEqual(ops.status()["tasks"][ops.CHAT]["status"], "ok")
        self.assertIsNotNone(PilotOperation.objects.get(task=ops.CHAT).last_failure)

    def test_status_permission_and_staleness(self):
        url = "/api/pilot/operations"
        self.assertEqual(self.client.get(url).status_code, 401)
        user = self.player.user
        self.client.force_login(user)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertFalse(self.client.get("/api/me").json()["pilot_operations"])
        user.user_permissions.add(Permission.objects.get(content_type__app_label="game", codename="view_pilotoperation"))
        PilotOperation.objects.create(task=ops.MARKET, last_success=self.now - timedelta(seconds=40))
        data = self.client.get(url).json()["tasks"]
        self.assertTrue(self.client.get("/api/me").json()["pilot_operations"])
        self.assertEqual(data[ops.MARKET]["status"], "late")
        self.assertEqual(data[ops.CHAT]["status"], "waiting")
