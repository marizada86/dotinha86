"""PLAN-DOTA86-025 M2: o histórico é por modo, com 20 partidas de cada."""
from django.test import TestCase

from game.models import Match
from game.tests import make_player


class MatchHistoryByModeTests(TestCase):
    def test_filtro_por_modo(self):
        p = make_player()
        for mode, n in (("pve", 22), ("pvp", 2), ("playtest", 1)):
            for i in range(n):
                Match.objects.create(owner=p, mode=mode, opponent=f"{mode}{i}", seed=i, won=True, reason="bar", ended_phase="late")
        self.client.force_login(p.user)
        get = lambda q: self.client.get(f"/api/matches{q}").json()
        self.assertEqual([m["mode"] for m in get("?mode=pvp")], ["pvp", "pvp"])
        self.assertEqual(len(get("?mode=pve")), 20)
        self.assertEqual(len(get("?mode=playtest")), 1)
        self.assertEqual(len(get("")), 20)
