from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from django.test import Client, TestCase

from . import activity
from .models import DailyActivity
from .tests import make_player


class RecentPlayersTests(TestCase):
    now = datetime(2026, 12, 3, 12, tzinfo=timezone.utc)
    path = "/api/recent-players"

    def touch(self, player, ago):
        activity.touch(player.user_id, self.now - ago, action=False)

    def test_lists_recent_public_nicks_once_in_most_recent_order(self):
        viewer = make_player("viewer")
        self.client.force_login(viewer.user)
        newest = make_player("private-name", nick="MaisNovo", playtester=True)
        self.touch(newest, timedelta(minutes=5))
        self.touch(newest, timedelta(hours=23))
        self.touch(make_player("other", nick="Anterior"), timedelta(hours=23, minutes=59))
        self.touch(make_player("old", nick="Expirado"), timedelta(hours=24))
        self.touch(make_player("no-public-nick"), timedelta(hours=1))
        inactive = make_player("inactive", nick="Inativo")
        inactive.user.is_active = False
        inactive.user.save(update_fields=["is_active"])
        self.touch(inactive, timedelta(hours=1))

        with patch("game.activity.timezone.now", return_value=self.now):
            response = self.client.get(self.path)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"nicks": ["MaisNovo", "Anterior"]})
        self.assertIn("no-store", response.headers["Cache-Control"])
        self.assertFalse(DailyActivity.objects.filter(player=viewer).exists())

    def test_requires_login(self):
        self.assertEqual(Client().get(self.path).status_code, 401)
