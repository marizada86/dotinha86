"""Quatro fases do combate novo (SPEC-DOTA86-075-B, F1 a F6 e F8). Só funcionamento, sem equilíbrio."""
import json
import dataclasses
import random
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86 import fights  # noqa: E402
from dota86 import winchance as W  # noqa: E402
from dota86.builders import random_lineup  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402

OFF = load_catalog(combat_v2=False)
ON = load_catalog(combat_v2=True)
NO_VOLTA = dataclasses.replace(ON, item_fx={k: {t: v for t, v in tags.items() if t != "VOLTA"} for k, tags in ON.item_fx.items()})


def matches(cat=ON, n=150, **kw):
    rng = random.Random(7502)
    for i in range(n):
        a = random_lineup(cat, rng)
        b = pve.stage_bot(cat, 1 + i % pve.STAGE_COUNT) if i % 3 == 0 else random_lineup(cat, rng)
        yield play_fight_match(cat, a, b, seed=900 + i, **kw)


def expected_phase(t):
    return "early" if t < 12 else "mid" if t < 25 else "late" if t < 40 else "superlate"


class FourPhaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = list(matches())

    def test_clock_decides_the_phase_and_every_match_ends(self):
        for r in self.results:
            self.assertIn(r.winner, ("A", "B"))
            self.assertEqual(r.reason, "throne")
            self.assertEqual(r.ended_phase, r.fights[-1]["phase"])
            for ev in r.fights:
                self.assertEqual(ev["phase"], expected_phase(ev["t"]), ev["t"])
            order = [R.MATCH_PHASES.index(ev["phase"]) for ev in r.fights]
            self.assertEqual(order, sorted(order))
        self.assertTrue(any(r.ended_phase == "superlate" for r in self.results))

    def test_early_is_four_rounds_of_three_lanes_and_only_t1_takes_damage(self):
        for r in self.results:
            early = [ev for ev in r.fights if ev["phase"] == "early"]
            self.assertEqual([ev["t"] for ev in early], [t for t in (0, 3, 6, 9) for _ in R.FIGHT_LANES])
            for ev in early:
                for side in "AB":
                    for lane in R.FIGHT_LANES:
                        self.assertEqual(ev["hp"][side][lane][1:], list(R.FIGHT_TOWER_HP[1:]))

    def test_throne_in_mid_only_with_the_whole_enemy_team_dead(self):
        for r in self.results:
            throne = {s: R.FIGHT_THRONE_HP for s in "AB"}
            for ev in r.fights:
                for s in "AB":
                    if ev["phase"] == "mid" and ev["hp"][s]["throne"] < throne[s]:
                        self.assertTrue(ev["push"]["ace"])
                    throne[s] = ev["hp"][s]["throne"]

    def test_superlate_is_mostly_full_fights(self):
        full = total = 0
        for r in self.results:
            for ev in r.fights:
                # vivos antes do confronto: os que sobraram vivos mais os que morreram nele
                up = [5 - len(ev["dead"][s]) + sum(k["side"] != s for k in ev["kills"]) for s in "AB"]
                if ev["phase"] == "superlate" and up == [5, 5]:
                    total += 1
                    full += len(ev["a"]) == len(ev["b"]) == 5
        self.assertGreater(total, 20)
        self.assertGreater(full / total, 0.8)

    def test_respawn_is_longer_only_in_superlate(self):
        def waits(mult):
            """Volta de cada morto, lida pela regra: quem está fora num confronto não passou do tempo de volta."""
            with mock.patch.object(R, "FIGHT_V2_SUPER_RESPAWN_MULT", mult):
                seen = 0
                for r in matches(NO_VOLTA, n=60):                     # VOLTA (itens) muda a espera: fora desta conta
                    until = {s: {p: 0.0 for p in R.POSITIONS} for s in "AB"}
                    for ev in r.fights:
                        for s, key in (("A", "a"), ("B", "b")):
                            for p in ev[key]:
                                self.assertLessEqual(until[s][p], ev["t"] + 0.01, "morto não luta")
                        for k in ev["kills"]:
                            loser = "B" if k["side"] == "A" else "A"
                            wait = R.FIGHT_RESPAWN_BASE + ev["t"] * R.FIGHT_RESPAWN_PER_MIN
                            until[loser][k["victim"]] = ev["t"] + wait * (mult if ev["phase"] == "superlate" else 1)
                        for sh in ev.get("shots", []):                    # morto pela torre do ancient (E2-b)
                            wait = R.FIGHT_RESPAWN_BASE + ev["t"] * R.FIGHT_RESPAWN_PER_MIN
                            loser = "B" if sh["side"] == "A" else "A"
                            until[loser][sh["victim"]] = ev["t"] + wait * (mult if ev["phase"] == "superlate" else 1)
                        for s in "AB":
                            down = sorted(p for p in R.POSITIONS if until[s][p] > ev["t"] + 0.01)
                            self.assertEqual(ev["dead"][s], down)
                        seen += ev["phase"] == "superlate" and bool(ev["kills"])
                self.assertGreater(seen, 0)

        waits(1.25)
        waits(3.0)

    def test_superlate_uses_late_power_and_has_no_shop(self):
        asked = set()
        real = fights.slot_power

        def spy(catalog, lineup, slot, phase, *args):
            asked.add(phase)
            return real(catalog, lineup, slot, phase, *args)

        with mock.patch.object(fights, "slot_power", spy):
            results = list(matches(n=40))
        self.assertTrue(any(r.ended_phase == "superlate" for r in results))
        self.assertEqual(asked, set(R.PHASES))                         # nunca pede um poder "superlate"
        for r in results:
            self.assertEqual((r.shops, r.shops_done), ([], []))       # sem loja fixa no combate novo
        self.assertEqual(W.SHOPS_DONE["superlate"], W.SHOPS_DONE["late"])
        self.assertEqual(W.estimate("superlate", (0.1, 0.1, 0.1, 0.1, 0.1, 0.1)),
                         W.estimate("late", (0.1, 0.1, 0.1, 0.1, 0.1, 0.1)))

    def test_replay_and_win_chance_open_with_superlate(self):
        res = next(r for r in self.results if r.ended_phase == "superlate")
        replay = json.loads(json.dumps(res.replay()))
        self.assertEqual(replay["version"], 2)
        estimates = W.replay_estimates(replay)
        self.assertEqual(estimates["events"], [ev["win"] for ev in replay["events"]])
        self.assertEqual(estimates["shops"], replay["win"]["shops"])
        self.assertFalse(res.throne_before_late)
        self.assertIn("[SUPER-LATE]", "\n".join(res.log))

    def test_switch_off_keeps_three_phases(self):
        for r in matches(OFF, n=60):
            self.assertLessEqual({ev["phase"] for ev in r.fights}, set(R.PHASES))
            self.assertEqual(sum(ev["phase"] == "early" for ev in r.fights), 9)
            self.assertTrue(all(ev["t"] >= 10 for ev in r.fights if ev["phase"] == "mid"))


if __name__ == "__main__":
    unittest.main()
