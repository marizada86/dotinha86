"""Avisos do Início (SPEC-DOTA86-039, B-010a)."""
from datetime import timedelta
from io import StringIO

from django.core.management import CommandError, call_command
from django.test import Client, TestCase
from django.utils import timezone

from .models import Notice, NoticeRead
from .tests import make_player


class NoticeTests(TestCase):
    def setUp(self):
        self.p = make_player("avisos")
        self.c = Client()
        self.c.force_login(self.p.user)

    def get(self):
        return self.c.get("/api/notices").json()

    def read(self, pk):
        return self.c.post("/api/notices", {"read": pk}, content_type="application/json")

    def make(self, title, days_ago=0, **kw):
        return Notice.objects.create(title=title, text="x", starts=timezone.now() - timedelta(days=days_ago), **kw)

    def test_home_keeps_pinned_outside_the_limit(self):
        self.make("velho fixo", 9, pinned=True)
        for i in range(4):
            self.make(f"n{i}", 4 - i)
        out = self.get()
        self.assertEqual([n["title"] for n in out["home"]], ["velho fixo", "n3", "n2", "n1"])
        self.assertEqual(len(out["history"]), 5)

    def test_pinned_cannot_be_dismissed(self):
        old = self.make("guia", 2, pinned=True)
        new = self.make("discord", 1, pinned=True)
        NoticeRead.objects.create(player=self.p, notice=old)       # "Entendi" dado na versão anterior
        self.assertEqual(self.read(new.pk).status_code, 400)
        self.assertEqual([n["title"] for n in self.get()["home"]], ["guia", "discord"])

    def test_command_link_is_restricted(self):
        for link in ("https://exemplo.com/x", "javascript:alert(1)", "https://marizverso.com.evil.com/", "#/ok\n"):
            with self.assertRaises(CommandError):
                call_command("notice", "add", "t", "x", "--link", link, "--link-label", "Ir", stdout=StringIO())
        with self.assertRaises(CommandError):
            call_command("notice", "add", "t", "x", "--link", "#/guia", stdout=StringIO())
        for link in ("#/guia", "https://marizverso.com/discord/dotinha"):
            call_command("notice", "add", "t", "x", "--pin", "--link", link, "--link-label", "Ir", stdout=StringIO())
        self.assertEqual([n["link"] for n in self.get()["home"]], ["#/guia", "https://marizverso.com/discord/dotinha"])

    def test_read_leaves_home_and_stays_in_history(self):
        n = self.make("um")
        self.assertEqual(self.read(n.pk).json()["home"], [])
        self.assertEqual(self.read(n.pk).status_code, 200)          # duas vezes não duplica
        self.assertEqual([(h["title"], h["read"]) for h in self.get()["history"]], [("um", True)])
        self.assertEqual(n.reads.count(), 1)

    def test_window_and_audience(self):
        future = self.make("futuro", -2)
        vip = self.make("plus", audience="vip")
        self.make("acabou", 5, ends=timezone.now() - timedelta(days=1))
        out = self.get()
        self.assertEqual(out["home"], [])
        self.assertEqual([h["title"] for h in out["history"]], ["acabou"])
        self.assertEqual(self.read(future.pk).status_code, 400)
        self.assertEqual(self.read(vip.pk).status_code, 400)
        self.p.subscriber = True
        self.p.save()
        self.assertEqual([n["title"] for n in self.get()["home"]], ["plus"])

    def test_read_is_per_player_and_needs_login(self):
        n = self.make("um")
        self.read(n.pk)
        other = Client()
        other.force_login(make_player("avisos2").user)
        self.assertEqual(len(other.get("/api/notices").json()["home"]), 1)
        self.assertEqual(Client().get("/api/notices").status_code, 401)

    def test_command_add_and_end(self):
        call_command("notice", "add", "Manutenção", "Volta já", "--kind", "manutencao", "--days", "2", "--pin",
                     stdout=StringIO())
        n = Notice.objects.get()
        self.assertEqual((n.kind, n.pinned, n.audience), ("manutencao", True, "all"))
        self.assertEqual(len(self.get()["home"]), 1)
        call_command("notice", "end", str(n.pk), stdout=StringIO())
        self.assertEqual(self.get()["home"], [])
        with self.assertRaises(CommandError):
            call_command("notice", "add", "t" * 81, "x", stdout=StringIO())
