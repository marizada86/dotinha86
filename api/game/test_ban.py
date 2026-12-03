"""Bloqueio de conta (`manage.py ban_account`): reversível, derruba a sessão e tira do ranking e do sorteio."""
from io import StringIO

from django.core.management import CommandError, call_command
from django.test import Client, TestCase, override_settings

from . import pvp as P
from .models import DefenseDeck, Rating
from .tests import make_player


class BanTests(TestCase):
    def setUp(self):
        self.bad = make_player("ruim", nick="Ruim")
        self.ok = make_player("bom", nick="Bom")
        Rating.objects.create(player=self.bad, rating=1200)
        Rating.objects.create(player=self.ok, rating=1100, offer={"opponents": [{"kind": "human", "id": self.bad.pk}]})
        DefenseDeck.objects.create(player=self.bad, snapshot={}, snapshot_hash="x", index=10.0)

    def ban(self, *args):
        call_command("ban_account", *args, stdout=StringIO())

    def test_ban_and_unban(self):
        c = Client()
        c.force_login(self.bad.user)
        self.assertEqual(c.get("/api/me").status_code, 200)
        self.ban("Ruim", "--note", "teste")
        self.assertEqual(c.get("/api/me").status_code, 401)                    # sessão aberta cai
        self.assertEqual([r["name"] for r in P.ranking(self.ok)["top"]], ["Bom"])
        self.assertEqual(P.ranking(self.ok)["me"]["pos"], 1)
        self.assertEqual(P._candidates(self.ok), [])
        self.assertEqual(Rating.objects.get(player=self.ok).offer["opponents"], [])
        self.assertEqual(self.bad.ledger.filter(action="mod_ban").get().detail, {"note": "teste"})
        self.ban("Ruim", "--unban")
        self.assertEqual([r["name"] for r in P.ranking(self.ok)["top"]], ["Ruim", "Bom"])
        self.assertEqual([i for i, _ in P._candidates(self.ok)], [self.bad.pk])  # nada se perdeu

    @override_settings(DOTA86_DEV_LOGIN=True)
    def test_dev_login_refused(self):
        self.ban("--id", str(self.bad.pk))
        r = Client().post("/api/auth/dev-login", {"username": "ruim"}, content_type="application/json")
        self.assertEqual((r.status_code, r.json()["error"]), (403, "Esta conta está bloqueada."))

    def test_arguments(self):
        for args in ((), ("Ruim", "--id", "1"), ("ninguem",)):
            with self.assertRaises(CommandError, msg=args):
                self.ban(*args)
