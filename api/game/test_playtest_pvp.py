"""SPEC-DOTA86-012 PT5: PvP do playtester.

PV1: nenhuma defesa de playtester na busca (coberto em tests.PvpTests) e nenhum playtester no ranking.
PV2: o desafio do playtester não muda nada do defensor nem do atacante (tests.PvpTests).
"""
from django.test import TestCase

from . import pvp as P
from .models import Player, Rating
from .tests import make_player


class PlaytesterRankingTests(TestCase):
    def test_playtester_out_of_ranking(self):
        """Playtester não aparece no ranking nem recebe posição, mesmo com registro de Rating."""
        a, b = make_player("pt_rank_a"), make_player("pt_rank_b")
        Rating.objects.create(player=b, rating=1100)
        Rating.objects.create(player=a, rating=1500)              # o mais alto, mas playtester
        Player.objects.filter(pk=a.pk).update(playtester=True)
        a = Player.objects.get(pk=a.pk)
        rk = P.ranking(a)
        self.assertEqual([r["name"] for r in rk["top"]], [P.display_name(b)])
        self.assertIsNone(rk["me"])
        self.assertEqual(P.ranking(b)["me"]["pos"], 1)            # o playtester não empurra ninguém para baixo
