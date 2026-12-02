"""Atividade diária (D1): DailyActivity pelo middleware e `Deck.created` (D3)."""
import json
from datetime import datetime, timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.utils import timezone

from . import activity as A
from . import services as S
from .models import DailyActivity, Deck

TZ = timezone.get_current_timezone()


def at(h, m=0, s=0, day=(2026, 12, 2)):
    return timezone.make_aware(datetime(*day, h, m, s), TZ)


class TouchTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create(username="atividade")
        self.p = S.ensure_player(self.user)

    def row(self):
        return DailyActivity.objects.get(player=self.p, day=timezone.localdate(at(10)))

    def test_first_touch_opens_the_day(self):
        A.touch(self.user.pk, at(10), action=True)
        r = self.row()
        self.assertEqual((r.sessions, r.active_seconds, r.actions, r.first_at, r.last_at), (1, 0, 1, at(10), at(10)))

    def test_reads_inside_a_minute_do_not_write(self):
        A.touch(self.user.pk, at(10), action=False)
        A.touch(self.user.pk, at(10, 0, 40), action=False)
        self.assertEqual(self.row().last_at, at(10))

    def test_active_time_sums_gaps_capped_at_five_minutes(self):
        for t in (at(10), at(10, 2), at(10, 12), at(10, 13)):      # 2 min, 10 min (vira 5), 1 min
            A.touch(self.user.pk, t, action=False)
        r = self.row()
        self.assertEqual((r.sessions, r.active_seconds), (1, 120 + 300 + 60))

    def test_gap_over_thirty_minutes_opens_a_new_session(self):
        A.touch(self.user.pk, at(9), action=False)
        A.touch(self.user.pk, at(9, 30, 1), action=False)
        A.touch(self.user.pk, at(21), action=True)
        r = self.row()
        self.assertEqual((r.sessions, r.active_seconds, r.actions), (3, 0, 1))
        self.assertEqual((r.first_at, r.last_at), (at(9), at(21)))

    def test_actions_always_count_even_inside_the_throttle(self):
        A.touch(self.user.pk, at(10), action=False)
        A.touch(self.user.pk, at(10, 0, 5), action=True)
        self.assertEqual(self.row().actions, 1)

    def test_one_row_per_player_and_day(self):
        A.touch(self.user.pk, at(10), action=True)
        A.touch(self.user.pk, at(10, 5), action=True)
        A.touch(self.user.pk, at(10, day=(2026, 12, 3)), action=True)
        self.assertEqual(DailyActivity.objects.filter(player=self.p).count(), 2)

    def test_day_is_the_sao_paulo_day(self):
        A.touch(self.user.pk, at(23, 59, 30), action=True)
        A.touch(self.user.pk, at(0, 0, 30, day=(2026, 12, 3)), action=True)
        self.assertEqual(sorted(DailyActivity.objects.values_list("day", flat=True)),
                         [datetime(2026, 12, 2).date(), datetime(2026, 12, 3).date()])

    def test_is_action(self):
        self.assertTrue(A.is_action("POST", "pve/battle", 200))
        self.assertTrue(A.is_action("DELETE", "decks/3", 200))
        self.assertFalse(A.is_action("GET", "me", 200))
        self.assertFalse(A.is_action("POST", "pve/battle", 400))
        for sub in ("auth/logout", "guide", "nick", "title", "playtest/battle", "wallet/intents", "patch-notes"):
            self.assertFalse(A.is_action("POST", sub, 200), sub)


class MiddlewareTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create(username="jogador_mw")
        self.p = S.ensure_player(self.user)
        self.c = Client()
        self.c.force_login(self.user)

    def test_authenticated_api_requests_are_recorded(self):
        self.assertEqual(self.c.get("/api/me").status_code, 200)
        r = DailyActivity.objects.get(player=self.p)
        self.assertEqual((r.sessions, r.actions), (1, 0))

    def test_mutating_request_counts_as_an_action(self):
        r = self.c.post("/api/shop/chest", data=json.dumps({}), content_type="application/json")
        self.assertLess(r.status_code, 500)
        self.assertEqual(DailyActivity.objects.get(player=self.p).actions, 1 if r.status_code < 400 else 0)

    def test_health_and_anonymous_are_not_recorded(self):
        Client().get("/api/health")
        Client().get("/api/me")
        self.c.get("/api/health")
        self.assertFalse(DailyActivity.objects.exists())

    def test_non_api_paths_are_not_recorded(self):
        self.c.get("/admin/login/")
        self.assertFalse(DailyActivity.objects.exists())

    def test_a_recording_failure_never_breaks_the_request(self):
        with mock.patch("game.activity.touch", side_effect=RuntimeError("boom")):
            with self.assertLogs("game.activity", level="ERROR"):
                self.assertEqual(self.c.get("/api/me").status_code, 200)

    def test_time_comes_from_the_server_clock(self):
        with mock.patch("game.activity.timezone.now", return_value=at(10)):
            self.c.get("/api/me")
        with mock.patch("game.activity.timezone.now", return_value=at(10, 3)):
            self.c.get("/api/me")
        r = DailyActivity.objects.get(player=self.p)
        self.assertEqual((r.first_at, r.last_at, r.active_seconds), (at(10), at(10, 3), 180))


class DeckCreatedTests(TestCase):
    def test_new_deck_gets_a_creation_time(self):
        p = S.ensure_player(get_user_model().objects.create(username="dono_deck"))
        before = timezone.now()
        d = Deck.objects.create(owner=p, name="x")
        d.refresh_from_db()
        self.assertGreaterEqual(d.created, before)
        self.assertLessEqual(d.created, timezone.now() + timedelta(seconds=1))
