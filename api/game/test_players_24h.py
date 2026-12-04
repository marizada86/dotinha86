"""players_24h: contas com qualquer ação nas últimas 24 h (PLAN-MZ-ADMIN-PAINEL B-002)."""
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from . import activity as A
from . import metrics as M
from . import services as S
from .models import DailyActivity


class Players24hTests(TestCase):
    def setUp(self):
        self.now = timezone.now()
        self.today = timezone.localdate(self.now)

    def player(self, name, **fields):
        p = S.ensure_player(get_user_model().objects.create_user(name))
        for k, v in fields.items():
            setattr(p, k, v)
        p.save()
        return p

    def act(self, p, ago, action=True):
        A.touch(p.user_id, self.now - ago, action=action)

    def count(self):
        return M.players_24h(self.today, self.now)

    def test_window_is_the_last_24_hours(self):
        self.act(self.player("dentro"), timedelta(hours=23, minutes=59))
        self.act(self.player("fora"), timedelta(hours=24, minutes=1))
        self.assertEqual(self.count(), 1)

    def test_one_per_account_even_on_two_days(self):
        p = self.player("duas")
        self.act(p, timedelta(hours=23))
        self.act(p, timedelta())
        self.assertEqual(self.count(), 1)

    def test_reading_and_playtesters_do_not_count(self):
        self.act(self.player("leitor"), timedelta(hours=1), action=False)
        self.act(self.player("teste", playtester=True), timedelta(hours=1))
        self.assertEqual(self.count(), 0)

    def test_a_later_read_does_not_renew_the_action(self):
        p = self.player("antigo")
        old = self.now - timedelta(hours=30)
        A.touch(p.user_id, old, action=True)
        A.touch(p.user_id, old + timedelta(minutes=10), action=False)
        row = DailyActivity.objects.get(player=p)
        self.assertEqual(row.last_action_at, old)
        self.assertEqual(self.count(), 0)

    def test_closed_day_has_no_value(self):
        self.assertIsNone(M.players_24h(self.today - timedelta(days=1), self.now))
        self.assertEqual(M.compute_metrics(self.today, self.now)["players_24h"], 0)
