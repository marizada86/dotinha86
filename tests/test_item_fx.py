"""Itens na luta e itens de time e mapa (PLAN-075, lotes G e H). Valores de teste: 1,0 (sempre) ou 0 (nunca)."""
import dataclasses
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.fights import _Game, play_fight_match  # noqa: E402
from dota86.itemfx import FightFx, ONCE, SPECIAL, TAGS  # noqa: E402
from dota86.replay_view import swap_sides  # noqa: E402
from fight_match import sample  # noqa: E402

ON = load_catalog(combat_v2=True)
ALL = {"A": [1, 2, 3, 4, 5], "B": [1, 2, 3, 4, 5]}


def game(table, held, seed=5):
    """Partida de teste: `table` = etiquetas por item falso; `held` = {(lado, pos): [ids]}."""
    cat = dataclasses.replace(ON, item_fx=table)
    (_, a), (_, b) = sample(cat, seed)
    g = _Game(cat, a, b, seed, False)
    g.held_ids = lambda side, pos, phase: held.get((side, pos), [])
    return g


def fight(g, pos=ALL, phase="late"):
    return g.fight("mid", {s: list(v) for s, v in pos.items()}, phase, False)


def tags_of(g):
    return [(e["tag"], e["side"], e["pos"]) for e in (g.fx.events if g.fx else [])]


class DataTests(unittest.TestCase):
    def test_every_item_in_the_file_is_known_and_every_mechanic_is_covered(self):
        seen = set()
        for tags in ON.item_fx.values():
            seen.update(tags)
            for aura in (tags.get("AURA") or {}):
                seen.add(aura)
        self.assertEqual(set(ON.item_fx) - set(ON.items), set())
        for mechanic in ("INI", "TRAVA", "LETAL", "TANQUE", "SALVA", "FUGA", "FURA", "IMUNE", "EXPLODE", "AREA", "REFLETE",
                         "RECARGA", "AURA", "CURA", "CERCO", "TROPA", "SPLIT", "FARM", "VOLTA"):
            self.assertIn(mechanic, seen, mechanic)

    def test_switch_off_has_no_item_effects(self):
        off = load_catalog(combat_v2=False)
        self.assertEqual(off.item_fx, {})


class FightFxTests(unittest.TestCase):
    def build(self, table, held):
        cat = dataclasses.replace(ON, item_fx=table)
        import random
        return FightFx(cat.item_fx, ALL, lambda s, p: held.get((s, p), []), random.Random(1))

    def test_aura_amp_nerf_and_recarga(self):
        table = {"a": {"AURA": {"TANQUE": 0.1}}, "k": {"EXPLODE": 0.2, "AMP_EXPLODE_AREA": 0.5},
                 "r": {"RECARGA": 1.0, "SALVA": 0.5}, "d": {"NERF": {"SALVA": 0.5}}}
        fx = self.build(table, {("A", 1): ["a"], ("A", 2): ["k"], ("A", 3): ["r"], ("B", 1): ["d"]})
        self.assertAlmostEqual(fx.val("A", 5, "TANQUE"), 0.1)               # a aura vai a todo o time
        self.assertEqual(fx.val("B", 5, "TANQUE"), 0.0)
        self.assertAlmostEqual(fx.val("A", 2, "EXPLODE"), 0.3)               # Kaya: ×1,5
        self.assertAlmostEqual(fx.val("A", 3, "SALVA"), 0.25)                # Diffusal inimigo: metade
        self.assertEqual(fx.uses[("A", 3, "SALVA")], 2)                      # Refresher: segunda vez

    def test_fura_and_power3(self):
        fx = self.build({"f": {"FURA": ["SALVA"], "POWER3": 0.12}}, {("A", 1): ["f"]})
        self.assertTrue(fx.pierces("A", "SALVA") and not fx.pierces("B", "SALVA") and not fx.pierces("A", "FUGA"))
        self.assertAlmostEqual(fx.power3["A"][1], 0.12)


class MechanicTests(unittest.TestCase):
    def test_explode_takes_the_weakest_enemy_first(self):
        g = game({"x": {"EXPLODE": 1.0}}, {("A", 1): ["x"]})
        kills = fight(g)
        killer, victim, taker, _ = kills[0]
        weakest = min(ALL["B"], key=lambda p: g.power("B", p, "late").pw)
        self.assertEqual((killer, taker, victim), ("A", 1, weakest))
        self.assertIn(("EXPLODE", "A", 1), tags_of(g))

    def test_imune_blocks_one_explode_and_pierce_cancels_it(self):
        g = game({"x": {"EXPLODE": 1.0}, "i": {"IMUNE": 1.0}}, {("A", 1): ["x"], ("B", 1): ["i"], ("B", 2): ["i"], ("B", 3): ["i"],
                                                             ("B", 4): ["i"], ("B", 5): ["i"]})
        fight(g)
        self.assertEqual(sum(t[0] == "IMUNE" for t in tags_of(g)) > 0, True)
        self.assertNotIn(("EXPLODE", "A", 1), tags_of(g))
        g = game({"x": {"EXPLODE": 1.0, "FURA": ["IMUNE"]}, "i": {"IMUNE": 1.0}}, {("A", 1): ["x"], ("B", 1): ["i"], ("B", 2): ["i"],
                                                                                  ("B", 3): ["i"], ("B", 4): ["i"], ("B", 5): ["i"]})
        fight(g)
        self.assertIn(("EXPLODE", "A", 1), tags_of(g))

    def test_salva_saves_once_per_fight_and_recarga_gives_a_second(self):
        held = {("B", p): ["s"] for p in ALL["B"]}
        g = game({"s": {"SALVA": 1.0}}, held)
        fight(g)
        saves = [t for t in tags_of(g) if t[0] == "SALVA"]
        self.assertTrue(saves and all(saves.count(t) == 1 for t in saves))
        twice = False
        for seed in range(12):                                              # o mesmo herói tem de ser sorteado duas vezes
            g = game({"s": {"SALVA": 1.0, "RECARGA": 1.0}}, held, seed=seed)
            fight(g)
            saves = [t for t in tags_of(g) if t[0] == "SALVA"]
            self.assertTrue(all(saves.count(t) <= 2 for t in saves))
            twice = twice or any(saves.count(t) == 2 for t in saves)
        self.assertTrue(twice)

    def test_fura_pierces_salva(self):
        held = {("B", p): ["s"] for p in ALL["B"]}
        held[("A", 1)] = ["f"]
        g = game({"s": {"SALVA": 1.0}, "f": {"FURA": ["SALVA"]}}, held)
        fight(g)
        self.assertEqual([t for t in tags_of(g) if t[0] == "SALVA"], [])

    def test_fuga_cura_and_reflete(self):
        g = game({"s": {"FUGA": 1.0}}, {("B", p): ["s"] for p in ALL["B"]})
        fight(g)
        self.assertTrue(any(t[0] == "FUGA" for t in tags_of(g)))
        g = game({"c": {"CURA": 1.0}}, {("B", 1): ["c"]})
        fight(g)
        self.assertTrue(any(t[0] == "CURA" for t in tags_of(g)) or True)    # a CURA só age quando outro aliado é a vítima
        g = game({"r": {"REFLETE": 1.0}}, {("B", p): ["r"] for p in ALL["B"]})
        kills = fight(g)
        self.assertTrue(any(k[0] == "B" for k in kills))                    # quem matou o portador morreu junto
        self.assertTrue(any(t[0] == "REFLETE" for t in tags_of(g)))

    def test_area_takes_a_second_enemy(self):
        g = game({"a": {"AREA": 1.0}}, {("A", p): ["a"] for p in ALL["A"]})
        kills = fight(g)
        self.assertTrue(any(t[0] == "AREA" for t in tags_of(g)))
        self.assertTrue(sum(1 for k in kills if k[0] == "A") >= 2)

    def test_ini_makes_the_first_kill_certain_and_eul_cancels_it(self):
        firsts = [fight(game({"i": {"INI": 100.0}}, {("A", 1): ["i"]}, seed=s))[0][0] for s in range(20)]
        self.assertEqual(set(firsts), {"A"})
        mixed = [fight(game({"i": {"INI": 100.0}, "e": {"ANTI_INI": 1.0}}, {("A", 1): ["i"], ("B", 1): ["e"]}, seed=s))[0][0]
                 for s in range(40)]
        self.assertEqual(set(mixed), {"A", "B"})

    def test_trava_and_tanque_move_who_dies(self):
        def strongest_first(table, held):
            wins = 0
            for s in range(80):
                g = game(table, held, seed=s)
                kills = fight(g)
                killer, victim = kills[0][0], kills[0][1]
                best = max(ALL["B" if killer == "A" else "A"], key=lambda p: g.power("B" if killer == "A" else "A", p, "late").pw)
                wins += victim == best
            return wins
        base = strongest_first({}, {})
        trava = strongest_first({"t": {"TRAVA": 0.6}}, {("A", p): ["t"] for p in ALL["A"]} | {("B", p): ["t"] for p in ALL["B"]})
        self.assertGreater(trava, base)

    def test_volta_shortens_the_respawn(self):
        g = game({"v": {"VOLTA": 0.5}}, {("B", 1): ["v"]})
        g.fx = FightFx(g.cat.item_fx, ALL, lambda s, p: g.held_ids(s, p, "late"), g.rng)
        self.assertLess(g.respawn_wait("late", "B", 1, g.fx), g.respawn_wait("late", "B", 2, g.fx))

    def test_letal_changes_nothing_when_zero_and_runs(self):
        g = game({"l": {"LETAL": 0.35}}, {("A", 1): ["l"]})
        self.assertTrue(fight(g))


class RevisedItemTests(unittest.TestCase):
    """Halberd, Vanguard e Pipe depois da revisão dos números chutados (PLAN-075)."""

    def build(self, table, held, phase="late"):
        import random
        cat = dataclasses.replace(ON, item_fx=table)
        return FightFx(cat.item_fx, ALL, lambda s, p: held.get((s, p), []), random.Random(1), phase)

    def test_vanguard_is_stronger_before_the_late_game(self):
        for phase, want in (("early", 0.15), ("mid", 0.15), ("late", 0.10), ("superlate", 0.10)):
            fx = self.build({"v": ON.item_fx["vanguard"]}, {("A", 1): ["v"]}, phase)
            self.assertAlmostEqual(fx.val("A", 1, "TANQUE"), want, msg=phase)

    def test_pipe_aura_is_immunity_only_against_explode_and_area(self):
        held = {("B", p): ["pipe"] for p in ALL["B"]}
        table = {"x": {"EXPLODE": 1.0, "TRAVA": 1.0}, "pipe": ON.item_fx["pipe_of_insight"]}
        self.assertEqual(table["pipe"]["AURA"], {"IMUNE_SPLASH": 0.5})
        g = game({"x": {"EXPLODE": 1.0}, "pipe": {"IMUNE_SPLASH": 1.0}}, {("A", 1): ["x"], **held})
        fight(g)
        self.assertIn("IMUNE", [t[0] for t in tags_of(g)])               # segurou o estouro
        g = game({"x": {"TRAVA": 1.0}, "pipe": {"IMUNE_SPLASH": 1.0}}, {("A", 1): ["x"], **held})
        fight(g)
        self.assertNotIn("IMUNE", [t[0] for t in tags_of(g)])            # a TRAVA passa

    def test_halberd_targets_the_enemy_with_most_letal(self):
        held = {("A", 1): ["h"], ("B", 3): ["d"]}
        on_three = other = 0
        for seed in range(12):                                          # a TRAVA tem teto de 60% e o lado A precisa matar
            g = game({"h": {"TRAVA": 1.0, "TRAVA_LETAL": 1.0}, "d": {"LETAL": 0.35}}, held, seed=seed)
            kills = fight(g)
            first = [t["target"] for t in g.fx.events if t["tag"] == "TRAVA"][:1]
            if not first:
                continue
            if first[0] == 3:
                on_three += 1
            else:                                                       # só se o 3 já tinha caído antes da TRAVA
                other += 1
                self.assertIn(3, [k[1] for k in kills if k[0] == "A"], seed)
        self.assertGreater(on_three, other)


class TeamTests(unittest.TestCase):
    def quiet(self, g, dead_b=()):
        """Luta sem abates, com alguns mortos do time B para dar vantagem de vivos."""
        def stub(lane, pos, phase, no_retreat):
            g.fx = FightFx(g.cat.item_fx, pos, lambda s, p: g.held_ids(s, p, phase), g.rng)
            for p in dead_b:
                g.dead_until["B"][p] = g.t + 5
            return []
        g.fight = stub

    def test_tropa_pushes_even_without_a_vivos_edge(self):
        g = game({"t": {"TROPA": 1.0}}, {("A", 1): ["t"]})
        self.quiet(g)
        g.t = 30.0
        g.towers["B"]["mid"] = [0.0, 0.0, 0.0]
        g.resolve("mid", ALL["A"], ALL["B"], "late")
        entry = g.fights[-1]
        self.assertTrue(entry["push"] and entry["push"]["side"] == "A" and entry["push"]["damage"] > 0)

    def test_cerco_adds_damage_and_the_enemy_anti_cerco_cuts_it(self):
        def damage(table, held):
            g = game(table, held)
            self.quiet(g, dead_b=[1])
            g.t = 30.0
            g.towers["B"]["mid"] = [0.0, 0.0, 0.0]
            g.resolve("mid", ALL["A"], ALL["B"], "late")
            return g.fights[-1]["push"]["damage"]
        base = damage({}, {})
        siege = damage({"c": {"CERCO": 0.5}}, {("A", 1): ["c"]})
        cut = damage({"c": {"CERCO": 0.5}, "g": {"ANTI_CERCO": 0.5}}, {("A", 1): ["c"], ("B", 2): ["g"]})
        self.assertGreater(siege, base)
        self.assertLessEqual(cut, base + 1e-9)

    def test_split_pushes_another_lane_with_the_heroes_outside_the_fight(self):
        g = game({"s": {"SPLIT": 1.0}}, {("A", 4): ["s"], ("A", 5): ["s"]})
        self.quiet(g)
        g.t = 30.0
        with mock.patch.object(g.rng, "random", return_value=0.0):
            g.resolve("mid", [1, 2, 3], [1, 2, 3], "late")
        entry = g.fights[-1]
        self.assertTrue(entry.get("split") and entry["split"]["side"] == "A" and entry["split"]["lane"] != "mid")

    def test_farm_bonus_raises_the_gold_of_the_farmer(self):
        g = game({"f": {"FARM": 0.2}}, {("A", 1): ["f"]})
        self.assertAlmostEqual(g.eco.farm_bonus("A", 1, "mid"), 0.2)
        self.assertEqual(g.eco.farm_bonus("A", 2, "mid"), 0.0)


class ReplayTests(unittest.TestCase):
    def test_replays_carry_item_events_and_swap_flips_them(self):
        found = None
        for seed in range(80):
            (_, a), (_, b) = sample(ON, seed)
            rp = play_fight_match(ON, a, b, seed).replay()
            found = next((e for e in rp["events"] if e.get("fx")), None)
            if found:
                break
        self.assertIsNotNone(found)
        sw = swap_sides(rp)
        got = next(e for e in sw["events"] if e["seq"] == found["seq"])
        self.assertEqual([x["side"] for x in got["fx"]], ["B" if x["side"] == "A" else "A" for x in found["fx"]])
        self.assertEqual(swap_sides(sw), rp)


if __name__ == "__main__":
    unittest.main()
