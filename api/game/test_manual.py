"""SPEC-DOTA86-014 MAN0: rota dos números do Manual."""
from django.test import Client, TestCase

from dota86 import manual

from .tests import make_player


class ManualRouteTests(TestCase):
    def test_numbers_from_engine_for_any_player(self):
        p = make_player("manual_leitor")
        c = Client()
        c.force_login(p.user)
        r = c.get("/api/manual")
        self.assertEqual(r.status_code, 200, r.content)
        served = {k: v for k, v in r.json()["numbers"].items() if k != "combat_v2_on"}      # a chave do combate novo é do servidor
        self.assertEqual(served, manual.numbers())

    def test_needs_login(self):
        self.assertEqual(Client().get("/api/manual").status_code, 401)
