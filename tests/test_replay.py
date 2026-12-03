"""Resumo estruturado da partida para a tela de replay (SPEC-DOTA86-009 fase 3)."""
import json
import random
import sys
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import random_lineup  # noqa: E402


@mock.patch.object(R, "MATCH_ENGINE", "duels")      # motor de duelos (anterior ao B-007b)
class ReplayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load_catalog()

    def matches(self, n=40):
        for i in range(n):
            rng = random.Random(i)
            a, b = random_lineup(self.cat, rng), random_lineup(self.cat, rng)
            yield play_match(self.cat, a, b, seed=1000 + i)

    def test_replay_matches_engine(self):
        for res in self.matches():
            rp = res.replay()
            json.dumps(rp)                                       # cabe no JSONField
            self.assertEqual((rp["winner"], rp["reason"], rp["ended_phase"]), (res.winner, res.reason, res.ended_phase))
            duels = [d for ph in rp["phases"] for d in ph["duels"]]
            self.assertEqual(len(duels), len(res.duels))
            for d, e in zip(duels, res.duels):
                self.assertEqual(d["winner"], e.winner)
                self.assertEqual(len(d["heroes_a"]), len(d["pos_a"]))
                self.assertAlmostEqual(d["bar"], e.bar_after, places=0)
            # fases na ordem do motor e duelos na ordem de R.DUELS
            order = [ph["phase"] for ph in rp["phases"]]
            self.assertEqual(order, list(R.PHASES)[:len(order)])
            for ph in rp["phases"]:
                ids = [d[0] for d in R.DUELS[ph["phase"]]]
                self.assertEqual([d["id"] for d in ph["duels"]], ids[:len(ph["duels"])])

    def test_shops_structured(self):
        res = next(self.matches(1))
        rp = res.replay()
        self.assertTrue(rp["shops"])
        first = [s for s in rp["shops"] if s["shop"] == R.SHOPS[0][0]]
        self.assertEqual(len(first), 2 * len(R.POSITIONS))      # os dois lados, todas as posições
        for s in rp["shops"]:
            self.assertIn(s["side"], ("A", "B"))
            self.assertLessEqual(s["left"], s["gold"])

    def test_log_unchanged(self):
        # o texto do log continua igual (partidas antigas e o modo "Detalhes" dependem dele)
        res = next(self.matches(1))
        self.assertTrue(all(isinstance(x, str) for x in res.log))
        self.assertEqual(len([x for x in res.log if not x.startswith("[LOJA")]), len(res.duels))


if __name__ == "__main__":
    unittest.main()
