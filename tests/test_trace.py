"""Trace estruturado do motor para o console do playtester (PLAN-DOTA86-011 §4.2, critérios T1 e T2)."""
import copy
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

CAT = load_catalog()
TYPES = {"loja", "duelo", "ouro", "fase", "trono", "resultado"}


def pairs(n=60):
    rng = random.Random(8611)
    return [(random_lineup(CAT, rng), random_lineup(CAT, rng)) for _ in range(n)]


@mock.patch.object(R, "MATCH_ENGINE", "duels")      # motor de duelos (anterior ao B-007b)
class TraceTest(unittest.TestCase):
    def test_t1_trace_does_not_change_the_match(self):
        """T1: com trace, mesma seed → mesmo vencedor, motivo, barra, compras, log e replay."""
        for i, (a, b) in enumerate(pairs()):
            for seed in (None, 1000 + i):
                plain = play_match(CAT, copy.deepcopy(a), copy.deepcopy(b), seed=seed)
                traced = play_match(CAT, copy.deepcopy(a), copy.deepcopy(b), seed=seed, trace=True)
                self.assertEqual(plain.trace, [])
                self.assertEqual((plain.winner, plain.reason, plain.ended_phase, plain.bar, plain.pw_total),
                                 (traced.winner, traced.reason, traced.ended_phase, traced.bar, traced.pw_total))
                self.assertEqual(plain.log, traced.log)
                self.assertEqual(plain.bought, traced.bought)
                self.assertEqual(plain.replay(), traced.replay())

    def test_t2_duel_detail_closes_the_account(self):
        """T2: o produto dos fatores de cada herói dá o poder; a soma × rolagem dá o poder do duelo (±0,05)."""
        for i, (a, b) in enumerate(pairs(30)):
            res = play_match(CAT, a, b, seed=2000 + i, trace=True)
            duels = [e for e in res.trace if e["type"] == "duelo"]
            self.assertEqual(len(duels), len(res.duels))
            for ev, duel in zip(duels, res.duels):
                d = ev["detail"]
                for side, pw in (("A", duel.pw_a), ("B", duel.pw_b)):
                    total = 0.0
                    for f in d[side]["heroes"]:
                        prod = (f["raw"] * f["passive_mult"] * f["level_mult"] * f["synergy"] * f["tactic_mult"]
                                * f["team_mult"])
                        self.assertAlmostEqual(prod, f["pw"], delta=0.05)
                        self.assertAlmostEqual(f["base"] * f["hero_potential"] + f["item_sum"] + f["flat"], f["raw"],
                                               delta=0.05)
                        total += f["pw"]
                    self.assertAlmostEqual(total * d[side]["roll"], pw, delta=0.05)
                limit = R.PUSH_LIMIT     # a barra para no trono
                self.assertAlmostEqual(max(-limit, min(limit, d["bar_before"] + d["push"])), duel.bar_after,
                                       delta=0.05)

    def test_trace_shape_and_order(self):
        a, b = pairs(1)[0]
        res = play_match(CAT, a, b, seed=7, trace=True)
        self.assertEqual([e["seq"] for e in res.trace], list(range(1, len(res.trace) + 1)))
        self.assertTrue({e["type"] for e in res.trace} <= TYPES)
        self.assertEqual(res.trace[0]["type"], "loja")
        self.assertEqual(res.trace[-1]["type"], "resultado")
        self.assertEqual(res.trace[-1]["detail"]["winner"], res.winner)
        json.dumps(res.trace)    # cabe num JSONField sem conversão

    def test_throne_event_when_throne_falls(self):
        for i, (a, b) in enumerate(pairs()):
            res = play_match(CAT, a, b, seed=3000 + i, trace=True)
            if res.reason == "throne":
                self.assertEqual(res.trace[-2]["type"], "trono")
                return
        self.skipTest("nenhum trono no pool")


if __name__ == "__main__":
    unittest.main()


@mock.patch.object(R, "MATCH_ENGINE", "duels")      # motor de duelos (anterior ao B-007b)
class TraceFixtureTest(unittest.TestCase):
    """O console do front (web/src/trace.js) é conferido contra tests/fixtures/trace_sample.json (SPEC-012 PT3b)."""

    def test_fixture_em_dia_com_o_motor(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import trace_fixture as F
        saved = json.loads(F.OUT.read_text(encoding="utf-8"))
        self.assertEqual(saved, json.loads(json.dumps(F.build(), ensure_ascii=False)),
                         "fixture velho: rode `python tools/trace_fixture.py` e `npm run test:trace`")
        self.assertEqual([m["reason"] for m in saved["matches"]].count("throne"), 1)
        self.assertIsNone(saved["matches"][1]["seed"])
