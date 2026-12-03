"""Exclusão de conta (SPEC-DOTA86-044)."""
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import CommandError, call_command
from django.test import Client, TestCase

from . import services as S
from .models import FederatedIdentity, Ledger, Match, Player, Rating
from .tests import make_player


def log(p, action):
    Ledger.objects.create(player=p, action=action, points_after=0, fragments_after=0, detail={})


class DeleteAccountTests(TestCase):
    def setUp(self):
        self.a = make_player("apagar", nick="Apagado")
        self.a.user.email = "apagado@exemplo.test"
        self.a.user.save()
        self.b = make_player("fica", nick="Fica")
        Match.objects.create(owner=self.b, mode="pvp", opponent="Apagado", seed=1, won=True, reason="throne",
                             ended_phase="late", replay={"pvp": {"defender": self.a.pk}})
        Rating.objects.create(player=self.b, offer={"opponents": [{"kind": "human", "id": self.a.pk, "name": "Apagado"},
                                                                  {"kind": "bot", "id": 1, "name": "bot"}]})
        log(self.a, "chest_paid")
        log(self.b, "chest_paid")
        self.b_ledger = self.b.ledger.count()

    def run_cmd(self, *args):
        out = StringIO()
        call_command("delete_account", *args, stdout=out)
        return out.getvalue()

    def assert_name_gone(self):
        self.assertEqual(Match.objects.get(owner=self.b).opponent, "Jogador removido")
        self.assertEqual([o["kind"] for o in Rating.objects.get(player=self.b).offer["opponents"]], ["bot"])
        self.assertEqual(self.b.ledger.count(), self.b_ledger)      # os lançamentos dos outros não mudam
        self.assertEqual(Player.objects.get(pk=self.b.pk).nick, "Fica")

    def test_without_confirm_nothing_changes(self):
        self.assertIn("NADA foi apagado", self.run_cmd("Apagado"))
        with self.assertRaises(CommandError):
            self.run_cmd("Apagado", "--confirm", "apagado")
        self.assertTrue(Player.objects.filter(pk=self.a.pk).exists())
        self.assertEqual(Match.objects.get(owner=self.b).opponent, "Apagado")

    def test_delete_everything_when_no_money(self):
        pk, uid = self.a.pk, self.a.user_id
        self.run_cmd("Apagado", "--confirm", "Apagado")
        self.assertFalse(Player.objects.filter(pk=pk).exists())
        self.assertFalse(get_user_model().objects.filter(pk=uid).exists())
        self.assertFalse(Ledger.objects.filter(player_id=pk).exists())
        self.assert_name_gone()
        with self.assertRaises(CommandError):                      # rodar de novo não quebra nada
            self.run_cmd("Apagado", "--confirm", "Apagado")

    def test_money_keeps_only_financial_records(self):
        log(self.a, "founder_report")
        FederatedIdentity.objects.create(issuer="https://central.example", subject="s-apagar", user=self.a.user)
        c = Client()
        c.force_login(self.a.user)
        self.assertIn("anonimizado", self.run_cmd("Apagado", "--confirm", "Apagado"))
        p = Player.objects.get(pk=self.a.pk)
        self.assertEqual((p.nick, p.nick_history, p.user.username, p.user.email, p.user.is_active),
                         ("", [], f"removido_{p.pk}", "", False))
        self.assertEqual(list(p.ledger.values_list("action", flat=True)), ["founder_report"])
        self.assertFalse(p.cards.exists())
        self.assertFalse(FederatedIdentity.objects.filter(user=p.user).exists())
        self.assertEqual(c.get("/api/me").status_code, 401)        # a sessão aberta deixa de valer
        self.assert_name_gone()
