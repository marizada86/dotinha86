"""Tarefa do Guia do combate novo (PLAN-DOTA86-075): só existe com a chave ligada e fica fora das métricas."""
from unittest import mock

from django.test import TestCase

from dota86 import rules as R

from . import guide as G
from .tests import make_player


class CombatGuideTaskTests(TestCase):
    def test_hidden_and_uncounted_with_the_switch_off(self):
        p = make_player("guia_cv2_off")
        with mock.patch.object(R, "COMBAT_V2", False):
            g = G.progress(p)
        self.assertIn("combat-v2", g["hidden"])
        self.assertNotIn("combat-v2", G.active_ids(p))
        self.assertNotEqual(g["next"], "combat-v2")
        self.assertNotIn("combat-v2", G.CORE_TASK_IDS)                       # as métricas seguem com as mesmas tarefas

    def test_visible_with_the_switch_on_and_done_when_the_script_ends(self):
        p = make_player("guia_cv2_on")
        with mock.patch.object(R, "COMBAT_V2", True):
            self.assertNotIn("combat-v2", G.progress(p)["hidden"])
            self.assertFalse(G.progress(p)["done"]["combat-v2"])
            G.mark(p, seen="combat-v2")
            self.assertTrue(G.progress(p)["done"]["combat-v2"])
            self.assertIn("combat-v2", G.active_ids(p))
