"""Chance estimada de vitória (PLAN-DOTA86-060 B-017): só o passado, complementar, sem favorito e calibrada."""
import copy
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, pve  # noqa: E402
from dota86 import winchance as W  # noqa: E402
from dota86.builders import random_lineup  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402
from dota86.winchance_data import MODEL  # noqa: E402

CAT = load_catalog()


def replays(n, first=1_000_001):
    """Partidas de uma faixa de seeds que a calibração (tools/win_chance_fit.py) não usa."""
    for i in range(n):
        seed = first + i
        rng = random.Random(seed)
        a = random_lineup(CAT, rng)
        b = pve.stage_bot(CAT, 1 + seed % pve.STAGE_COUNT) if seed % 3 == 0 else random_lineup(CAT, rng)
        yield play_fight_match(CAT, a, b, seed=seed).replay()


class OnlyThePastTests(unittest.TestCase):
    def test_what_the_engine_stores_is_what_the_replay_alone_gives(self):
        for replay in replays(60):
            again = W.replay_estimates(replay)
            self.assertEqual([e["win"] for e in replay["events"]], again["events"])
            self.assertEqual(replay["win"]["shops"], again["shops"])
            self.assertEqual(replay["win"]["start"], again["start"])

    def test_cutting_the_replay_short_changes_nothing_that_was_already_estimated(self):
        replay = next(replays(1))
        full = W.replay_estimates(replay)["events"]
        for k in range(1, len(replay["events"])):
            cut = {**replay, "events": replay["events"][:k]}
            self.assertEqual(W.replay_estimates(cut)["events"], full[:k], k)

    def test_the_winner_and_the_final_bar_never_reach_the_estimate(self):
        replay = next(replays(1))
        flipped = copy.deepcopy(replay)
        flipped["winner"] = "B" if replay["winner"] == "A" else "A"
        flipped["bar"] = -replay["bar"]
        flipped["minutes"] += 99
        self.assertEqual(W.replay_estimates(flipped), W.replay_estimates(replay))

    def test_it_starts_even_and_only_the_end_of_the_match_is_definitive(self):
        for replay in replays(40):
            self.assertEqual(replay["win"]["start"], 50.0)
            values = [e["win"] for e in replay["events"]] + list(replay["win"]["shops"].values())
            self.assertTrue(all(W.MIN_PCT <= v <= W.MAX_PCT for v in values), values)
            self.assertEqual(list(replay["win"]["shops"]), [r for r in W.SHOP_PHASE if r in replay["win"]["shops"]])


class ShapeTests(unittest.TestCase):
    def test_swapping_the_sides_swaps_the_percentages_and_nobody_is_the_favourite(self):
        rng = random.Random(7)
        for phase in W.PHASES:
            self.assertEqual(W.estimate(phase, (0.0,) * len(W.NAMES)), 50.0)
            for _ in range(200):
                x = tuple(rng.uniform(-1, 1) for _ in W.NAMES)
                self.assertAlmostEqual(W.estimate(phase, x) + W.estimate(phase, tuple(-v for v in x)), 100, delta=0.11)

    def test_an_advantage_never_lowers_the_chance(self):
        self.assertEqual(sorted(MODEL["coef"]), sorted(W.PHASES))
        for phase, weights in MODEL["coef"].items():
            self.assertEqual(len(weights), len(W.NAMES))
            self.assertTrue(all(w >= 0 for w in weights), (phase, weights))
        rng = random.Random(8)
        for phase in W.PHASES:
            for i in range(len(W.NAMES)):
                x = [rng.uniform(-1, 1) for _ in W.NAMES]
                low, high = list(x), list(x)
                high[i] += 0.5
                self.assertGreaterEqual(W.estimate(phase, high), W.estimate(phase, low), (phase, W.NAMES[i]))

    def test_feature_order_matches_the_coefficients(self):
        hp = copy.deepcopy(W.FULL_HP)
        hp["B"]["top"][0] = 0.0                                      # torre do adversário caiu
        hp["B"]["throne"] = 4.0
        x = W.features(hp, {"A": 3, "B": 1}, {"A": [1], "B": [2, 3]}, {"A": 4000.0, "B": 1000.0}, {"A": 120.0, "B": 100.0})
        self.assertEqual(len(x), len(W.NAMES))
        self.assertTrue(all(v > 0 for v in x), dict(zip(W.NAMES, x)))
        self.assertTrue(all(v < 0 for v in W.features(W.FULL_HP, {"A": 0, "B": 2}, {"A": [1, 2], "B": []},
                                                      {"A": 0.0, "B": 500.0}, {"A": 90.0, "B": 100.0})[2:]))


class HeldOutCalibrationTests(unittest.TestCase):
    def test_estimates_are_calibrated_on_matches_the_fit_never_saw(self):
        """Uma amostra pequena da faixa de validação: serve de alarme se o motor mudar e os coeficientes envelhecerem."""
        rows = []
        for replay in replays(300):
            won = replay["winner"] == "A"
            rows += [(e["win"] / 100, won, e["phase"]) for e in replay["events"][:-1]]
        brier = sum((p - y) ** 2 for p, y, _ in rows) / len(rows)
        late = [(p, y) for p, y, ph in rows if ph == "late"]
        self.assertLess(brier, 0.235)                                # 50% fixo dá 0,25
        self.assertLess(sum((p - y) ** 2 for p, y in late) / len(late), 0.19)
        for lo, hi in ((0.0, 0.2), (0.8, 1.0)):                      # os extremos precisam apontar o lado certo
            band = [(p, y) for p, y, _ in rows if lo <= p < hi + 1e-9]
            if len(band) >= 200:
                self.assertAlmostEqual(sum(p for p, _ in band) / len(band), sum(y for _, y in band) / len(band), delta=0.08)


if __name__ == "__main__":
    unittest.main()
