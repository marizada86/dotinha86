"""Pacote Fundador (PLAN-DOTA86-033 F-001)."""
from datetime import datetime, timedelta, timezone as tz
from io import StringIO

from django.core.management import call_command
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from . import achievements as AC
from . import founder as F
from .tests import make_player

ON = {"DOTA86_FOUNDER_ON": True, "DOTA86_FOUNDER_UNTIL": "2099-01-31"}


class FounderTests(TestCase):
    def player(self, name):
        p = make_player(name)
        p.playtester = True
        p.save(update_fields=["playtester"])
        return p

    def me(self, p):
        c = Client()
        c.force_login(p.user)
        return c.get("/api/me").json()["founder"]

    def test_off_by_default_and_needs_end_date(self):
        p = self.player("fund_off")
        self.assertEqual(self.me(p), {"is": False, "offer": None})
        with override_settings(DOTA86_FOUNDER_ON=True, DOTA86_FOUNDER_UNTIL=""):
            self.assertIsNone(self.me(p)["offer"])

    @override_settings(**ON)
    def test_offer_in_window(self):
        offer = self.me(self.player("fund_on"))["offer"]
        self.assertTrue(offer["test"])
        self.assertEqual((offer["price"], offer["until"]), ("29,90", "2099-01-31"))
        self.assertIn("540529.90", offer["pix_code"])
        self.assertEqual(offer["email"], "marizada86@gmail.com")

    @override_settings(**ON)
    def test_only_playtesters_until_audience_is_all(self):
        p = make_player("fund_common")
        self.assertIsNone(self.me(p)["offer"])
        with override_settings(DOTA86_FOUNDER_AUDIENCE="all"):
            self.assertFalse(self.me(p)["offer"]["test"])

    @override_settings(DOTA86_FOUNDER_ON=True, DOTA86_FOUNDER_UNTIL="2027-01-31")
    def test_last_day_is_brasilia(self):
        self.assertTrue(F.is_open(datetime(2027, 2, 1, 2, 59, tzinfo=tz.utc)))     # 23h59 do dia 31 em Brasília
        self.assertFalse(F.is_open(datetime(2027, 2, 1, 3, 1, tzinfo=tz.utc)))

    def test_grant_once_then_revoke_keeps_what_was_already_there(self):
        p = make_player("fund_g")
        p.perks, p.subscriber_until = ["open_all"], timezone.now() + timedelta(days=5)
        p.save()
        before = p.subscriber_until
        call_command("grant_founder", "fund_g", stdout=StringIO())
        call_command("grant_founder", "fund_g", stdout=StringIO())                 # não soma duas vezes
        p.refresh_from_db()
        self.assertEqual(p.subscriber_until, before + timedelta(days=90))
        self.assertIn("repair_all", p.perks)
        self.assertNotIn("deck_slots", p.perks)
        self.assertEqual(AC.title_of(p)["text"], "Fundador")
        with override_settings(**ON):
            self.assertEqual(self.me(p), {"is": True, "offer": None})
        call_command("grant_founder", "fund_g", "--revoke", stdout=StringIO())
        p.refresh_from_db()
        self.assertEqual((p.founder_since, p.perks, p.subscriber_until, p.title), (None, ["open_all"], before, ""))

    def test_title_only_for_founders(self):
        p = make_player("fund_t")
        from .services import GameError
        with self.assertRaises(GameError):
            AC.set_title(p, "fundador")
