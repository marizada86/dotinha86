"""PLAN-DOTA86-063: o comando agendado apaga o item vencido e, em laço, sobrevive a uma rodada que falha."""
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone

from .models import Card
from .tests import give, make_player

PATH = "game.management.commands.broken_expire"


class Stop(BaseException):
    pass


class BrokenExpireCommandTests(TestCase):
    def test_one_round_deletes_only_expired_items(self):
        p = make_player("faxina")
        old = give(p, "item", "butterfly", "common", durability=0, broken_at=timezone.now() - timedelta(hours=25))
        fresh = give(p, "item", "yasha", "common", durability=0, broken_at=timezone.now() - timedelta(hours=1))
        out = StringIO()
        call_command("broken_expire", stdout=out)
        self.assertFalse(Card.objects.filter(pk=old.pk).exists())
        self.assertTrue(Card.objects.filter(pk=fresh.pk).exists())
        self.assertIn("Itens apagados: 1", out.getvalue())

    def test_loop_waits_and_survives_a_failed_round(self):
        with patch(f"{PATH}.expire_broken", side_effect=[RuntimeError("banco fora"), 0]) as run, \
                patch(f"{PATH}.close_old_connections"), patch(f"{PATH}.time.sleep", side_effect=[None, Stop]) as sleep, \
                self.assertLogs(PATH, "ERROR"):
            with self.assertRaises(Stop):
                call_command("broken_expire", every=900, stdout=StringIO())
        self.assertEqual(run.call_count, 2)
        sleep.assert_called_with(900)
