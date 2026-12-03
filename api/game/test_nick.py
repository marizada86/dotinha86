"""Nick público do jogador (PLAN-DOTA86-022 N1)."""
import json
import re
from datetime import timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import Client, SimpleTestCase, TestCase
from django.utils import timezone

from dota86 import load_catalog

from . import nick as N
from . import pvp as P
from . import services as S
from .models import FederatedIdentity, Player
from .nick import blocked, validate
from .services import GameError


def federated(email="ana@example.com", sub="conta-ana"):
    user = get_user_model().objects.create(username="mz_" + sub, email=email)
    FederatedIdentity.objects.create(issuer="https://central.example", subject=sub, user=user)
    return S.ensure_player(user)


def login(p):
    c = Client()
    c.force_login(p.user)
    return c


def post(c, nick):
    return c.post("/api/nick", data=json.dumps({"nick": nick}), content_type="application/json")


class NickRulesTests(TestCase):
    def test_accepts_good_nicks(self):
        for n in ("Ana", "ana_86", "Capitao-Mariz", "x1y", "A" * 16):
            self.assertEqual(N.validate(n), n)

    def test_rejects_bad_shape(self):
        for n in ("", "ab", "A" * 17, "ana bia", "ana@x.com", "João", "_ana", "ana-", "123", "a.b"):
            with self.assertRaises(S.GameError, msg=n):
                N.validate(n)
        with self.assertRaises(S.GameError):
            N.validate(None)

    def test_rejects_reserved_names(self):
        for n in ("Admin", "Jogador7", "jogador_12", "mz_abc", "pvp_def_a", "Marizverso", "d-o-t-a-86", "Bot", "e2e159567"):
            with self.assertRaises(S.GameError, msg=n):
                N.validate(n)

    def test_blocklist_is_applied(self):
        old = N.BLOCKED_SUBSTRINGS
        N.BLOCKED_SUBSTRINGS = ("feio",)
        try:
            with self.assertRaises(S.GameError):
                N.validate("Fe-io_99")
        finally:
            N.BLOCKED_SUBSTRINGS = old


class NickApiTests(TestCase):
    def test_marizverso_account_never_sees_the_email(self):
        p = federated()
        c = login(p)
        me = c.get("/api/me").json()
        self.assertTrue(me["needs_nick"])
        self.assertEqual((me["username"], me["nick"]), ("", ""))
        self.assertNotIn("ana@example.com", json.dumps(me))
        self.assertEqual(post(c, "Ana86").status_code, 200)
        me = c.get("/api/me").json()
        self.assertEqual((me["username"], me["nick"], me["needs_nick"]), ("Ana86", "Ana86", False))
        self.assertNotIn("@", json.dumps(me))

    def test_dev_account_keeps_login_name_and_does_not_need_a_nick(self):
        user = get_user_model().objects.create(username="dev_ana")
        me = login(S.ensure_player(user)).get("/api/me").json()
        self.assertEqual((me["username"], me["needs_nick"]), ("dev_ana", False))

    def test_unique_without_case(self):
        a, b = federated(sub="a"), federated(email="b@example.com", sub="b")
        self.assertEqual(post(login(a), "Capitao").status_code, 200)
        r = post(login(b), "cApItAo")
        self.assertEqual(r.status_code, 400)
        self.assertIn("em uso", r.json()["error"])
        self.assertFalse(Player.objects.get(pk=b.pk).nick)

    def test_db_constraint_blocks_duplicate_key(self):
        from django.db import IntegrityError, transaction
        a, b = federated(sub="a"), federated(email="b@example.com", sub="b")
        a.nick = "Dup"
        a.save()
        b.nick = "dUP"
        with self.assertRaises(IntegrityError), transaction.atomic():
            b.save()

    def test_check_endpoint(self):
        a, b = federated(sub="a"), federated(email="b@example.com", sub="b")
        post(login(a), "Ocupado")
        c = login(b)
        self.assertEqual(c.get("/api/nick/check", {"nick": "Livre1"}).json(), {"ok": True, "nick": "Livre1"})
        self.assertFalse(c.get("/api/nick/check", {"nick": "ocupado"}).json()["ok"])
        self.assertFalse(c.get("/api/nick/check", {"nick": "ab"}).json()["ok"])
        self.assertFalse(Player.objects.get(pk=b.pk).nick)          # conferir não grava

    def test_requires_login(self):
        self.assertEqual(Client().post("/api/nick", data="{}", content_type="application/json").status_code, 401)


class NickChangeTests(TestCase):
    def setUp(self):
        self.p = federated()
        self.c = login(self.p)

    def set_at(self, days_ago=0, minutes_ago=0):
        Player.objects.filter(pk=self.p.pk).update(nick_changed=timezone.now() - timedelta(days=days_ago, minutes=minutes_ago))

    def test_first_choice_can_be_fixed_once_within_an_hour(self):
        self.assertEqual(post(self.c, "Anna").status_code, 200)
        self.assertEqual(post(self.c, "Ana").status_code, 200)        # correção de digitação
        r = post(self.c, "Ana2")
        self.assertEqual(r.status_code, 400)                          # a correção já usou a janela
        self.assertIn("próxima troca", r.json()["error"])

    def test_change_blocked_for_30_days_then_allowed(self):
        post(self.c, "Ana")
        self.set_at(minutes_ago=120)                                  # fora da hora de correção
        self.assertEqual(post(self.c, "AnaB").status_code, 400)
        me = self.c.get("/api/me").json()
        self.assertIsNotNone(me["nick_next_change"])
        self.set_at(days_ago=31)
        self.assertEqual(post(self.c, "AnaB").status_code, 200)
        self.assertEqual([h["nick"] for h in Player.objects.get(pk=self.p.pk).nick_history], ["Ana", "AnaB"])

    def test_same_nick_is_a_noop(self):
        post(self.c, "Ana")
        self.set_at(minutes_ago=120)
        self.assertEqual(post(self.c, "Ana").status_code, 200)

    def test_history_is_capped(self):
        for i in range(N.HISTORY_MAX + 3):
            self.set_at(days_ago=40)
            Player.objects.filter(pk=self.p.pk).update(nick_history=[{"nick": "a", "at": None}] * 2)
            self.assertEqual(post(self.c, f"Nick{i}x").status_code, 200)
        self.assertLessEqual(len(Player.objects.get(pk=self.p.pk).nick_history), N.HISTORY_MAX)


class DisplayNameTests(TestCase):
    def test_public_name_uses_nick_then_falls_back(self):
        p = federated()
        self.assertEqual(P.display_name(p), f"Jogador {p.pk}")        # sem nick, o e-mail nunca aparece
        self.assertNotIn("ana", P.display_name(p).lower().replace("jogador", ""))
        post(login(p), "Ana86")
        p.refresh_from_db()
        self.assertEqual(P.display_name(p), "Ana86")
        dev = S.ensure_player(get_user_model().objects.create(username="dev_ana"))
        self.assertEqual(P.display_name(dev), "dev_ana")


class BlockListTests(SimpleTestCase):
    """Lista de bloqueio: pega os disfarces e não barra nome do catálogo."""

    def test_disguises_are_blocked(self):
        for nick in ("Porra86", "p0rra", "P_O_R_R_A", "porrra", "xX_Hitler_Xx", "n4z1", "Caralh0", "puta", "cu123", "b0st4"):
            with self.assertRaises(GameError, msg=nick):
                validate(nick)

    def test_innocent_names_pass(self):
        for nick in ("Documento", "Canal", "Curumim", "Paulo", "Aviador", "Therapist", "Capitao86", "Mariz"):
            self.assertEqual(validate(nick), nick)

    def test_catalog_names_are_not_blocked(self):
        cat = load_catalog()
        names = [x.name for g in (cat.heroes, cat.pros, cat.teams, cat.items) for x in g.values()]
        self.assertEqual([n for n in names if blocked(re.sub(r"[^A-Za-z0-9_-]", "", n))], [])


class RenameCommandTests(TestCase):
    """manage.py rename_nick: moderação sem o admin exposto."""

    def setUp(self):
        self.p = federated(email="mod@example.com", sub="conta-mod")
        N.set_nick(self.p, "Ruim86")

    def run_cmd(self, *args):
        call_command("rename_nick", *args, stdout=StringIO())
        self.p.refresh_from_db()

    def test_rename_and_clear(self):
        self.run_cmd("ruim86", "Capitao86", "--note", "teste")
        self.assertEqual((self.p.nick, self.p.nick_history[-1]["by"]), ("Capitao86", "moderacao"))
        self.assertIsNone(N.next_change(self.p))                     # a pessoa pode trocar na hora
        self.run_cmd("Capitao86", "--clear")
        self.assertEqual((self.p.nick, self.p.nick_key), ("", ""))

    def test_refuses_bad_or_taken(self):
        N.set_nick(federated(email="o@example.com", sub="conta-o"), "Ocupado")
        for args in (("Ruim86",), ("Ruim86", "Novo", "--clear"), ("Ruim86", "porra"), ("Ruim86", "ocupado"), ("ninguem", "Novo")):
            with self.assertRaises(CommandError, msg=args):
                self.run_cmd(*args)
        self.p.refresh_from_db()
        self.assertEqual(self.p.nick, "Ruim86")
