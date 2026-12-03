"""Replay estruturado guardado na partida e servido pela API (SPEC-DOTA86-009 fase 3)."""
from django.test import Client, TestCase

from dota86 import rules as R

from . import services as S
from .tests import full_deck_cards, make_player


class ReplayApiTests(TestCase):
    def test_battle_stores_structured_replay(self):
        p = make_player("rep")
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        m = S.battle_pve(p.pk, d.pk, 1)
        rp = m.replay
        fights = R.MATCH_ENGINE == "fights"
        self.assertEqual(rp["version"], 2 if fights else 1)
        self.assertEqual(rp["winner"] == "A", m.won)
        self.assertEqual(rp["events" if fights else "phases"][0]["phase"], R.PHASES[0])
        self.assertTrue(any(s["side"] == "A" for s in rp["shops"]))

        c = Client()
        c.force_login(p.user)
        one = c.get(f"/api/matches/{m.pk}").json()
        self.assertEqual(one["replay"]["ended_phase"], m.ended_phase)
        listed = c.get("/api/matches").json()
        self.assertNotIn("replay", listed[0])                # a lista continua leve
        self.assertNotIn("log", listed[0])
