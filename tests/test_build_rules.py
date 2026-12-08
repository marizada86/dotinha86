"""Regras de build do combate novo (SPEC-DOTA86-075-A)."""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog, play_match, pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86 import builds as B  # noqa: E402
from dota86.builders import fresh, random_lineup, smart_lineup  # noqa: E402
from dota86.catalog import CatalogError, item_fits_build_list  # noqa: E402
from dota86.forecast import forecast_build  # noqa: E402
from dota86.power import inventory  # noqa: E402
from dota86.shops import buy_queue  # noqa: E402

import build_rules_fixture  # noqa: E402

OFF = load_catalog(combat_v2=False)
ON = load_catalog(combat_v2=True)


def lineup_with(position, starting=(), mid=(), items=(), cat=ON, seed=1):
    """Line-up válida com a build pedida numa posição e as outras vazias."""
    lu = random_lineup(cat, random.Random(seed), team_id=None)
    for slot in lu.slots:
        slot.starting, slot.mid_items, slot.items = [], [], []
    slot = lu.slot(position)
    slot.starting = [fresh(cat, i) for i in starting]
    slot.mid_items = [fresh(cat, i) for i in mid]
    slot.items = [fresh(cat, i) for i in items]
    return lu


def broken_rules(cat, lineup):
    return [(s.position, queue, getattr(s, queue)[i].item_id, why)
            for s in lineup.slots for queue, bad in B.slot_problems(cat, s).items() for i, why in bad.items()]


class RuleTests(unittest.TestCase):
    def test_every_item_has_a_role_and_the_counts_match_the_plan(self):
        counts = {p: tuple(sum(p in i.positions and i.tier == t for i in ON.items.values())
                           for t in ("initial", "complete")) for p in R.POSITIONS}
        self.assertEqual(counts, {1: (10, 32), 2: (11, 39), 3: (14, 36), 4: (11, 21), 5: (9, 19)})
        self.assertTrue(all(i.positions is None for i in OFF.items.values()))

    def test_role_repeat_boot_and_blink(self):
        def why(position, *items):
            return B.problems(ON, position, items)

        self.assertEqual(why(5, "glimmer_cape", "battle_fury"), [None, B.NOT_ROLE])
        self.assertEqual(why(1, "butterfly", "butterfly"), [None, B.REPEATED])
        self.assertEqual(why(1, "boots_of_speed", "power_treads"), [None, None])
        self.assertEqual(why(1, "boots_of_speed", "power_treads", "phase_boots"), [None, None, B.SECOND_BOOT])
        self.assertEqual(why(1, "power_treads", "boots_of_speed"), [None, B.SECOND_BOOT])
        self.assertEqual(why(1, "blink_dagger", "swift_blink", "overwhelming_blink"), [None, None, B.SECOND_BLINK])
        self.assertEqual(why(1, "swift_blink", "blink_dagger"), [None, B.SECOND_BLINK])
        self.assertEqual(B.problems(OFF, 5, ["battle_fury", "battle_fury"]), [None, None])

    def test_upgrade_charges_the_difference_and_replaces(self):
        cost = {k: v.cost for k, v in ON.items.items()}
        self.assertEqual(B.price(ON, "power_treads", ["boots_of_speed"]),
                         (cost["power_treads"] - cost["boots_of_speed"], ("boots_of_speed",)))
        self.assertEqual(B.price(ON, "sange_and_yasha", ["sange", "yasha"]), (0, ("sange", "yasha")))
        self.assertEqual(B.price(ON, "crimson_guard", []), (cost["crimson_guard"], ()))
        self.assertEqual(B.price(OFF, "power_treads", ["boots_of_speed"]), (OFF.items["power_treads"].cost, ()))
        held = []
        queue = [fresh(ON, "boots_of_speed"), fresh(ON, "power_treads")]
        gold, _, bought, _ = buy_queue(ON, queue, 0, 2000, held=held)
        self.assertEqual((gold, bought, held), (2000 - cost["power_treads"], [0, 1], ["power_treads"]))

    def test_replaced_item_leaves_the_inventory(self):
        slot = lineup_with(1, ["boots_of_speed"], ["power_treads"], ["abyssal_blade"]).slot(1)
        ids = lambda phase: [x.item_id for x in inventory(slot, phase, catalog=ON)]
        self.assertEqual(ids("early"), ["boots_of_speed"])
        self.assertEqual(ids("mid"), ["power_treads"])
        self.assertEqual(ids("late"), ["abyssal_blade", "power_treads"])
        slot.mid_items[0].durability = 0                      # evolução quebrada não substitui nada
        self.assertEqual(ids("mid"), ["power_treads", "boots_of_speed"])

    def test_ignored_item_is_out_of_the_inventory_and_is_not_bought(self):
        lu = lineup_with(5, ["tango"], [], ["battle_fury", "glimmer_cape"])
        self.assertEqual([x.item_id for x in inventory(lu.slot(5), "late", catalog=ON)], ["glimmer_cape", "tango"])
        result = play_match(ON, lu, lineup_with(1, ["tango"], seed=2), seed=3)
        self.assertEqual(result.bought["A"][5]["items"], [1])
        self.assertEqual(forecast_build(ON, lu)[5]["items"][0]["loja"], "fora da regra")

    def test_mid_takes_completes_only_with_the_switch(self):
        self.assertTrue(item_fits_build_list(ON.items["battle_fury"], "mid_items"))
        self.assertFalse(item_fits_build_list(OFF.items["battle_fury"], "mid_items"))
        lu = lineup_with(1, [], ["battle_fury"])
        ON.validate_lineup(lu)
        with self.assertRaises(CatalogError):
            OFF.validate_lineup(lu)

    def test_leftover_of_a_list_is_bought_before_the_next(self):
        # o que não coube até os 25 min é comprado depois, e a lista late espera por ele
        lu = lineup_with(5, [], ["refresher_orb"], ["glimmer_cape"])
        rows = forecast_build(ON, lu)[5]
        self.assertEqual(rows["mid_items"][0]["loja"], "late")
        self.assertEqual(rows["items"][0]["loja"], "não chega")       # a posição 5 não junta os dois até os 40

    def test_early_passive_of_a_complete_item_moves_to_mid(self):
        for key in ("armlet_of_mordiggian", "dagon", "swift_blink", "overwhelming_blink", "arcane_blink"):
            self.assertEqual((OFF.items[key].passive["phase"], ON.items[key].passive["phase"]), ("early", "mid"), key)
        self.assertEqual(ON.items["iron_branch"].passive["phase"], "early")


class BotTests(unittest.TestCase):
    def check_bot(self, lineup, where):
        ON.validate_lineup(lineup)
        self.assertEqual(broken_rules(ON, lineup), [], where)

    def test_circuit_bots(self):
        for stage in range(1, pve.STAGE_COUNT + 1):
            self.check_bot(pve.stage_bot(ON, stage), stage)

    def test_pro_net_bots_of_every_region(self):
        for region in pve.career_regions():
            for stage in range(1, 41):
                self.check_bot(pve.career_pronet_bot(ON, stage, region), (region, stage))

    def test_career_team_bots(self):
        for group, route in pve.career_routes().items():
            for local, team in enumerate(route["teams"], 1):
                stage = pve.CAREER_ROUTE_START + group * pve.CAREER_ROUTE_SPAN + local
                self.check_bot(pve.career_route_bot(ON, team["team_id"], stage, team["snapshot_id"]), stage)

    def test_smart_lineups_and_matches(self):
        rng = random.Random(11)
        teams = sorted(ON.bot_teams())
        for n in range(60):
            a, b = (smart_lineup(ON, t, rng) for t in rng.sample(teams, 2))
            self.check_bot(a, n)
            self.assertIn(play_match(ON, a, b, seed=n).winner, ("A", "B"))

    def test_random_builds_still_finish_ignoring_what_breaks_the_rules(self):
        rng = random.Random(5)
        for n in range(40):
            a, b = random_lineup(ON, rng), random_lineup(ON, rng)
            result = play_match(ON, a, b, seed=n)
            for slot in a.slots:
                for queue, bad in B.slot_problems(ON, slot).items():
                    self.assertFalse(set(bad) & set(result.bought["A"][slot.position][queue]))

    def test_autofill_follows_the_rules(self):
        rng = random.Random(3)
        cards = [("pro", p.id, "common", None) for p in ON.pros.values()][:60]
        cards += [("hero", h, "common", None) for h in ON.heroes]
        cards += [("item", i, "common", 3) for i in ON.items for _ in range(3)]
        for _ in range(5):
            rng.shuffle(cards)
            lineup, _ = pve.autofill(ON, cards)
            self.assertEqual(broken_rules(ON, lineup), [])
            self.assertTrue(all(s.starting or s.items for s in lineup.slots))


class FixtureTests(unittest.TestCase):
    def test_front_fixture_matches_the_engine(self):
        import json
        saved = json.loads(build_rules_fixture.OUT.read_text(encoding="utf-8"))
        self.assertEqual(saved, json.loads(json.dumps(build_rules_fixture.build())),
                         "regerar: python -B tools/build_rules_fixture.py")


if __name__ == "__main__":
    unittest.main()
