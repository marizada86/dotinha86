"""Super-late nas métricas e no lote de testes (SPEC-DOTA86-075-B, F7)."""
import random
from unittest import mock

from django.test import TestCase

from dota86 import load_catalog, play_match
from dota86 import rules as R
from dota86.builders import random_lineup

from . import metrics as M
from . import sandbox as SB
from .test_metrics_values import D, at, match, player


class SuperLateApiTests(TestCase):
    def test_metrics_only_show_superlate_with_the_switch_or_with_matches(self):
        p = player()
        for _ in range(6):
            match(p, at(10), phase="late")
        with mock.patch.object(R, "COMBAT_V2", False):
            self.assertNotIn("superlate", M.combat(D)["matches_ended_phase"])
        with mock.patch.object(R, "COMBAT_V2", True):
            self.assertEqual(M.combat(D)["matches_ended_phase"]["superlate"], 0)
        for _ in range(7):
            match(p, at(11), phase="superlate")
        with mock.patch.object(R, "COMBAT_V2", False):
            self.assertEqual(M.combat(D)["matches_ended_phase"]["superlate"], 7)

    def test_batch_summary_counts_superlate_and_its_bar(self):
        cat = load_catalog(combat_v2=True)
        rng = random.Random(75)
        a, b = random_lineup(cat, rng), random_lineup(cat, rng)
        res = [(s, play_match(cat, a, b, seed=s)) for s in range(40)]
        out = SB.summarize(res)
        n = sum(r.ended_phase == "superlate" for _, r in res)
        self.assertGreater(n, 0)
        self.assertEqual(out["ended_phase"]["superlate"], n)
        self.assertEqual(out["bar_by_phase"]["superlate"]["n"], n)
        self.assertIn("late", out["bar_by_phase"])
