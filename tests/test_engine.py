import copy
import json
import random
import shutil
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import CatalogError, ItemInstance, Lineup, Slot, load_catalog, play_match  # noqa: E402
from dota86 import pve, rules as R  # noqa: E402
from dota86.builders import as_common, best_items, fresh, random_lineup, smart_lineup  # noqa: E402
from dota86.durability import burn_repair, consume_after_match  # noqa: E402
from dota86.forecast import card_potentials, forecast_build  # noqa: E402
from dota86.match import _apply_high_ground, _shop, _SideState  # noqa: E402
from dota86.power import (effective_power, inventory, item_attr_value, potential,  # noqa: E402
                          pro_level_cap, slot_power, synergy, team_bonus)
from dota86.sets import COLLECTION_ROSTER  # noqa: E402
from dota86.snapshot import lineup_from_json, lineup_to_json  # noqa: E402

CAT = load_catalog()


def lineup_from_team(team_id, tactic="balanced", items=None, rarity="common", starting=None):
    slots = []
    for pos in R.POSITIONS:
        pro = next(p for p in CAT.pros.values() if p.team == team_id and p.position == pos)
        hero = next(h for h in pro.signature_pool if pos in CAT.heroes[h].positions)
        its = [fresh(CAT, i, rarity) for i in (items or [])]
        st = [fresh(CAT, i, rarity) for i in (starting or [])]
        slots.append(Slot(pos, pro.id, hero, its, 10, st))
    return Lineup(slots, team_id, tactic)


def shop_line(res, shop, side, pos):
    return next(l for l in res.log if l.startswith(f"[LOJA {shop}] {side} pos{pos} "))


def copy_seed():
    tmp = Path(tempfile.mkdtemp())
    for f in (ROOT / "data" / "seed").glob("*.json"):
        shutil.copy(f, tmp / f.name)
    return tmp


class CatalogTests(unittest.TestCase):
    def test_seed_preserves_published_cards(self):
        self.assertEqual((len(CAT.heroes), len(CAT.items)), (60, 76))
        self.assertLessEqual(set(COLLECTION_ROSTER["pros"]), set(CAT.pros))
        self.assertLessEqual(set(COLLECTION_ROSTER["teams"]), set(CAT.teams))
        tiers = [it.tier for it in CAT.items.values()]
        self.assertEqual((tiers.count("complete"), tiers.count("initial")), (60, 16))

    def test_each_route_roster_has_five_positions(self):
        for group, route in pve.career_routes().items():
            for local, entry in enumerate(route["teams"], start=1):
                team = entry if isinstance(entry, str) else entry["team_id"]
                snapshot = (entry.get("snapshot_id") if isinstance(entry, dict) else None) or route.get("snapshots", {}).get(team)
                with self.subTest(route=route["id"], team=team, snapshot=snapshot):
                    stage = pve.career_stage_number(group, local)
                    roster = pve.career_route_bot(CAT, team, stage, snapshot)
                    self.assertEqual(sorted(CAT.pro(slot.pro_id).position for slot in roster.slots), list(R.POSITIONS))
                    self.assertEqual({CAT.pro(slot.pro_id).team for slot in roster.slots}, {team})

    def test_twelve_heroes_per_main_position(self):
        """Catálogo beta (PLAN-DOTA86-006): 60 heróis, 12 por posição principal."""
        for pos in R.POSITIONS:
            self.assertEqual(sum(1 for h in CAT.heroes.values() if h.positions[0] == pos), 12)

    def test_items_have_cost_and_no_rarity(self):
        for it in CAT.items.values():
            self.assertGreater(it.cost, 0)
            self.assertFalse(hasattr(it, "rarity"))

    def test_heroes_have_farm(self):
        self.assertGreater(CAT.heroes["anti_mage"].farm, CAT.heroes["lion"].farm)

    def test_item_definition_with_rarity_rejected(self):
        tmp = copy_seed()
        try:
            items = json.loads((tmp / "items.json").read_text(encoding="utf-8"))
            items[0]["rarity"] = "epic"
            (tmp / "items.json").write_text(json.dumps(items), encoding="utf-8")
            with self.assertRaises(CatalogError):
                load_catalog(tmp)
        finally:
            shutil.rmtree(tmp)

    def test_duplicate_id_rejected(self):
        tmp = copy_seed()
        try:
            heroes = json.loads((tmp / "heroes.json").read_text(encoding="utf-8"))
            heroes.append(heroes[0])
            (tmp / "heroes.json").write_text(json.dumps(heroes), encoding="utf-8")
            with self.assertRaises(CatalogError):
                load_catalog(tmp)
        finally:
            shutil.rmtree(tmp)

    def test_same_hero_twice_in_team_rejected(self):
        lu = lineup_from_team("og_ti8")
        lu.slot(2).hero_id = lu.slot(1).hero_id
        with self.assertRaises(CatalogError):
            CAT.validate_lineup(lu)

    def test_same_hero_on_both_sides_allowed(self):
        a, b = lineup_from_team("og_ti8"), lineup_from_team("og_ti8")
        play_match(CAT, a, b)   # não levanta erro

    def test_lineup_validation(self):
        lu = lineup_from_team("og_ti8")
        lu.slots.pop()
        with self.assertRaises(CatalogError):
            CAT.validate_lineup(lu)
        lu = lineup_from_team("og_ti8", items=["kaya"] * 7)
        with self.assertRaises(CatalogError):
            CAT.validate_lineup(lu)
        lu = lineup_from_team("og_ti8", items=["kaya"])
        lu.slot(1).items[0].durability = 7          # comum vai até 6
        with self.assertRaises(CatalogError):
            CAT.validate_lineup(lu)
        with self.assertRaises(CatalogError):       # inicial na lista de completos
            CAT.validate_lineup(lineup_from_team("og_ti8", items=["bracer"]))
        with self.assertRaises(CatalogError):       # completo na lista de iniciais
            CAT.validate_lineup(lineup_from_team("og_ti8", starting=["butterfly"]))


class PowerTests(unittest.TestCase):
    def test_main_attribute_rule_from_audio(self):
        invoker = CAT.heroes["invoker"]
        self.assertEqual(invoker.attr, "int")
        tarrasque = item_attr_value(invoker, CAT.items["heart_of_tarrasque"])
        scythe = item_attr_value(invoker, CAT.items["scythe_of_vyse"])
        self.assertGreater(scythe, 3 * tarrasque)

    def test_universal_hero_formula(self):
        ds = CAT.heroes["snapfire"]             # Universal no patch atual
        self.assertEqual(ds.attr, "uni")
        sk = CAT.items["eye_of_skadi"].attrs
        expected = sum(sk.values()) * R.UNIVERSAL_SUM_WEIGHT + max(sk.values()) * R.UNIVERSAL_MAX_WEIGHT
        self.assertAlmostEqual(item_attr_value(ds, CAT.items["eye_of_skadi"]), expected)

    def test_synergy_levels(self):
        dendi = "dendi_navi_ti1"
        self.assertEqual(synergy(CAT, Slot(2, dendi, "invoker"))[0], R.SYN_SIGNATURE)
        self.assertEqual(synergy(CAT, Slot(2, dendi, "storm_spirit"))[0], R.SYN_APT)
        self.assertEqual(synergy(CAT, Slot(2, dendi, "axe"))[0], R.SYN_INAPT)
        self.assertAlmostEqual(synergy(CAT, Slot(3, dendi, "axe"))[0], R.SYN_APT * R.PRO_OFF_POSITION)

    def test_team_bonus_scales_with_roster_and_signature_tactic(self):
        lu = lineup_from_team("og_ti8", tactic="balanced")
        self.assertAlmostEqual(team_bonus(CAT, lu, "mid"), R.TEAM_BONUS[5])
        lu.tactic = "gank_mid"  # tática assinatura do OG, favorece o mid
        self.assertAlmostEqual(team_bonus(CAT, lu, "mid"), R.TEAM_BONUS[5] + R.TEAM_SIGNATURE_TACTIC_BONUS)
        self.assertAlmostEqual(team_bonus(CAT, lu, "late"), R.TEAM_BONUS[5])
        other = next(p for p in CAT.pros.values() if p.team == "liquid_ti7" and p.position == 1)
        lu.slots[0].pro_id = other.id
        self.assertAlmostEqual(team_bonus(CAT, lu, "late"), R.TEAM_BONUS[4])

    def test_balanced_signature_gets_bonus_every_phase(self):
        lu = lineup_from_team("navi_ti1", tactic="balanced")  # assinatura da Na'Vi TI1
        for phase in R.PHASES:
            self.assertAlmostEqual(team_bonus(CAT, lu, phase), R.TEAM_BONUS[5] + R.TEAM_SIGNATURE_BALANCED_BONUS)

    def test_only_active_items_count(self):
        lu = lineup_from_team("og_ti8", items=["butterfly", "daedalus"])
        s = lu.slot(1)
        none = slot_power(CAT, lu, s, "late", active=[]).pw
        one = slot_power(CAT, lu, s, "late", active=s.items[:1]).pw
        both = slot_power(CAT, lu, s, "late", active=s.items).pw
        self.assertLess(none, one)
        self.assertLess(one, both)

    def test_inventory_rules(self):
        lu = lineup_from_team("og_ti8", items=["butterfly", "daedalus"],
                              starting=["wraith_band", "magic_wand", "phase_boots", "bracer", "tango", "iron_branch"])
        s = lu.slot(1)
        self.assertEqual([i.item_id for i in inventory(s, "mid")], [i.item_id for i in s.starting])
        late = [i.item_id for i in inventory(s, "late")]
        self.assertEqual(late, ["butterfly", "daedalus", "wraith_band", "magic_wand", "phase_boots", "bracer"])
        self.assertEqual([i.item_id for i in inventory(s, "late", {0, 2}, {1})],
                         ["daedalus", "wraith_band", "phase_boots"])

    def test_broken_item_contributes_nothing(self):
        lu = lineup_from_team("og_ti8", items=["butterfly"])
        s = lu.slot(1)
        s.items[0].durability = 0
        self.assertAlmostEqual(slot_power(CAT, lu, s, "late", active=s.items).pw,
                               slot_power(CAT, lu, s, "late", active=[]).pw)

    def test_potential_table(self):
        self.assertEqual(potential("epic", "epic"), 1.0)
        self.assertEqual(potential("legendary", "rare"), 1.0)      # acima do requisito: sem bônus
        self.assertAlmostEqual(potential("rare", "epic"), 0.85)
        self.assertAlmostEqual(potential("common", "epic"), 0.70)
        self.assertAlmostEqual(potential("common", "legendary"), 0.55)

    def test_item_rarity_below_requirement_cuts_power(self):
        self.assertEqual(CAT.items["butterfly"].required_rarity, "epic")
        pw = {}
        for r in R.RARITIES:
            lu = lineup_from_team("og_ti8", items=["butterfly"], rarity=r)
            pw[r] = slot_power(CAT, lu, lu.slot(1), "late").pw
        self.assertLess(pw["common"], pw["rare"])
        self.assertLess(pw["rare"], pw["epic"])
        self.assertAlmostEqual(pw["epic"], pw["legendary"])        # acima do requisito: igual

    def test_initial_items_always_full(self):
        for it in CAT.items.values():
            if it.tier == "initial":
                self.assertEqual(it.required_rarity, "common")

    def test_hero_rarity_cuts_curve(self):
        lu = lineup_from_team("og_ti8")
        s = lu.slot(1)
        full = slot_power(CAT, lu, s, "early").pw
        s.hero_rarity = R.RARITIES[R.RARITIES.index(CAT.heroes[s.hero_id].required_rarity) - 1]
        self.assertAlmostEqual(slot_power(CAT, lu, s, "early").pw, full * 0.85)

    def test_pro_level_cap_by_rarity(self):
        self.assertEqual(pro_level_cap("epic", "epic"), 20)
        self.assertEqual(pro_level_cap("rare", "epic"), 15)
        self.assertEqual(pro_level_cap("common", "epic"), 10)
        lu = lineup_from_team("og_ti8")
        s = lu.slot(1)
        s.pro_level = 20
        at20 = slot_power(CAT, lu, s, "early").pw
        s.pro_rarity = "common"                                    # teto 10
        capped = slot_power(CAT, lu, s, "early").pw
        s.pro_rarity, s.pro_level = "epic", 10
        self.assertAlmostEqual(capped, slot_power(CAT, lu, s, "early").pw)
        self.assertLess(capped, at20)

    def test_effective_power_reflects_rarity(self):
        full = lineup_from_team("og_ti8", items=["butterfly", "daedalus"])
        common = as_common(full)
        self.assertLess(effective_power(CAT, common), effective_power(CAT, full))

    def test_team_rarity_cuts_team_bonus(self):
        lu = lineup_from_team("og_ti8")
        full = team_bonus(CAT, lu, "mid")
        lu.team_rarity = "rare"
        self.assertAlmostEqual(team_bonus(CAT, lu, "mid"), full * 0.85)

    def test_late_carry_grows(self):
        am = CAT.heroes["anti_mage"]
        self.assertLess(am.base["early"], CAT.heroes["phantom_assassin"].base["early"])
        self.assertGreater(am.base["late"], CAT.heroes["phantom_assassin"].base["late"])

    def test_best_items_follow_main_attribute_and_cost_order(self):
        for hid in ("invoker", "anti_mage", "axe"):
            hero = CAT.heroes[hid]
            chosen = best_items(CAT, hid)
            for i in chosen:
                self.assertIn(CAT.items[i].category, (hero.attr, "universal"))
                self.assertEqual(CAT.items[i].tier, "complete")
            costs = [CAT.items[i].cost for i in chosen]
            self.assertEqual(costs, sorted(costs))


@mock.patch.object(R, "MATCH_ENGINE", "duels")      # motor de duelos (anterior ao B-007b)
class MatchTests(unittest.TestCase):
    def test_deterministic(self):
        rng = random.Random(7)
        a, b = random_lineup(CAT, rng), random_lineup(CAT, rng)
        r1 = play_match(CAT, copy.deepcopy(a), copy.deepcopy(b))
        r2 = play_match(CAT, copy.deepcopy(a), copy.deepcopy(b))
        self.assertEqual((r1.winner, r1.reason, r1.bar, r1.log, r1.bought),
                         (r2.winner, r2.reason, r2.bar, r2.log, r2.bought))

    def test_same_seed_same_result(self):
        rng = random.Random(21)
        a, b = random_lineup(CAT, rng), random_lineup(CAT, rng)
        r1 = play_match(CAT, copy.deepcopy(a), copy.deepcopy(b), seed=86)
        r2 = play_match(CAT, copy.deepcopy(a), copy.deepcopy(b), seed=86)
        self.assertEqual((r1.winner, r1.bar, r1.log), (r2.winner, r2.bar, r2.log))
        self.assertEqual(r1.seed, 86)
        self.assertIn("rolagem", r1.duels[0].line)

    def test_seed_changes_outcome_sometimes(self):
        a = lineup_from_team("og_ti8", items=["butterfly"])
        b = lineup_from_team("liquid_ti7", items=["butterfly"])
        bars = {round(play_match(CAT, copy.deepcopy(a), copy.deepcopy(b), seed=s).bar, 3) for s in range(20)}
        self.assertGreater(len(bars), 1)

    def test_variance_is_bounded(self):
        rng = random.Random(4)
        a, b = random_lineup(CAT, rng), random_lineup(CAT, rng)
        base = play_match(CAT, copy.deepcopy(a), copy.deepcopy(b))
        varied = play_match(CAT, copy.deepcopy(a), copy.deepcopy(b), seed=1)
        d0, d1 = base.duels[0], varied.duels[0]
        v = R.DUEL_VARIANCE
        self.assertTrue(d0.pw_a * (1 - v) - 1e-9 <= d1.pw_a <= d0.pw_a * (1 + v) + 1e-9)
        self.assertNotIn("rolagem", d0.line)

    def test_mirror_is_a_tie_resolved_by_rule(self):
        a = lineup_from_team("og_ti8", items=["kaya", "butterfly"])
        res = play_match(CAT, a, copy.deepcopy(a))
        self.assertEqual(res.bar, 0)
        self.assertEqual(res.reason, "tie_default")

    def test_complete_items_only_in_late(self):
        b = lineup_from_team("liquid_ti7")
        with_items = play_match(CAT, lineup_from_team("og_ti8", items=["butterfly", "daedalus"]), b)
        without = play_match(CAT, lineup_from_team("og_ti8"), b)
        before_late = lambda r: [(d.pw_a, d.pw_b) for d in r.duels if d.phase != "late"]
        self.assertEqual(before_late(with_items), before_late(without))

    def test_initial_shop_uses_starting_gold(self):
        a = lineup_from_team("og_ti8", starting=["magic_wand", "phase_boots"])
        res = play_match(CAT, a, lineup_from_team("og_ti8"))
        line = shop_line(res, "inicial", "A", 1)
        self.assertIn("600 de ouro", line)
        self.assertIn("compra Magic Wand", line)
        self.assertIn("próximo: Phase Boots", line)
        self.assertEqual(res.shops_done[0], "inicial")

    def test_starting_items_change_early_power(self):
        b = lineup_from_team("liquid_ti7")
        with_start = play_match(CAT, lineup_from_team("og_ti8", starting=["wraith_band"]), b)
        without = play_match(CAT, lineup_from_team("og_ti8"), b)
        self.assertNotEqual(with_start.duels[0].pw_a, without.duels[0].pw_a)

    def test_late_shop_sells_only_complete_items(self):
        a = lineup_from_team("og_ti8", starting=["phase_boots", "power_treads", "arcane_boots"])
        res = play_match(CAT, a, lineup_from_team("og_ti8"))
        if "late" in res.shops_done:
            self.assertIn("lista vazia", shop_line(res, "late", "A", 5))
            self.assertNotIn("Boots", shop_line(res, "late", "A", 1))

    def test_every_duel_and_shop_has_a_log_line(self):
        rng = random.Random(3)
        res = play_match(CAT, random_lineup(CAT, rng), random_lineup(CAT, rng))
        for d in res.duels:
            self.assertIn(d.label, d.line)
            self.assertIn(d.line, res.log)
        shops = [l for l in res.log if l.startswith("[LOJA")]
        self.assertEqual(len(shops), 10 * len(res.shops_done))

    def test_strict_build_order_saves_gold(self):
        # inicial caro primeiro: com 600 de ouro não compra nada e não pula para o barato
        a = lineup_from_team("og_ti8", starting=["phase_boots", "wraith_band"])
        res = play_match(CAT, a, lineup_from_team("og_ti8"))
        line = shop_line(res, "inicial", "A", 1)
        self.assertIn("não compra", line)
        self.assertIn("próximo: Phase Boots", line)

    def test_cheap_first_buys_earlier(self):
        a = lineup_from_team("og_ti8", starting=["wraith_band", "phase_boots"])
        res = play_match(CAT, a, lineup_from_team("og_ti8"))
        self.assertIn("compra Wraith Band", shop_line(res, "inicial", "A", 1))

    def test_broken_item_is_skipped(self):
        a = lineup_from_team("og_ti8", starting=["wraith_band", "bracer"])
        for s in a.slots:
            s.starting[0].durability = 0
        res = play_match(CAT, a, lineup_from_team("og_ti8"))
        line = shop_line(res, "inicial", "A", 1)
        self.assertIn("pula (quebrado): Wraith Band", line)
        self.assertEqual(res.bought["A"][1]["starting"], [1])

    def test_farm_late_earns_more_gold(self):
        a = lineup_from_team("og_ti8", tactic="farm_late")
        b = lineup_from_team("og_ti8", tactic="balanced")
        res = play_match(CAT, a, b)
        if res.reason != "throne":
            self.assertGreater(sum(res.gold_earned["A"].values()), sum(res.gold_earned["B"].values()) * 0.95)

    def test_bar_bounded_and_throne_ends_match(self):
        rng = random.Random(11)
        for _ in range(200):
            res = play_match(CAT, random_lineup(CAT, rng), random_lineup(CAT, rng))
            self.assertLessEqual(abs(res.bar), R.PUSH_LIMIT)
            if res.reason == "throne":
                self.assertEqual(abs(res.duels[-1].bar_after), R.PUSH_LIMIT)
                self.assertIn("TRONO", res.duels[-1].line)
            else:
                self.assertEqual(res.ended_phase, "late")

    def test_high_ground(self):
        hg, m = R.HIGH_GROUND_THRESHOLD, R.HIGH_GROUND_PUSH_MULT
        self.assertEqual(_apply_high_ground(0, 10), 10)
        self.assertAlmostEqual(_apply_high_ground(hg, 10), 10 * m)
        self.assertAlmostEqual(_apply_high_ground(hg - 4, 10), 4 + 6 * m)
        self.assertAlmostEqual(_apply_high_ground(-hg, -10), -10 * m)
        self.assertEqual(_apply_high_ground(hg, -10), -10)   # recuar não sofre high ground

    def test_play_match_does_not_consume_durability(self):
        a = lineup_from_team("og_ti8", items=["kaya"])
        play_match(CAT, a, lineup_from_team("liquid_ti7"))
        self.assertEqual(a.slot(1).items[0].durability, R.RARITY_DURABILITY["common"])


class DurabilityTests(unittest.TestCase):
    def test_only_bought_items_consume(self):
        a = lineup_from_team("og_ti8", items=["yasha", "swift_blink"], starting=["wraith_band", "phase_boots"])
        res = play_match(CAT, a, lineup_from_team("og_ti8"))
        consume_after_match(a, res.bought["A"])
        for s in a.slots:
            for lst in ("starting", "items"):
                for idx, inst in enumerate(getattr(s, lst)):
                    full = R.RARITY_DURABILITY["common"]
                    expected = full - 1 if idx in res.bought["A"][s.position][lst] else full
                    self.assertEqual(inst.durability, expected)
        self.assertTrue(all(0 in res.bought["A"][p]["starting"] for p in R.POSITIONS))  # loja inicial sempre compra

    def test_never_below_zero(self):
        inst = ItemInstance("kaya", "common", 0)
        lu = Lineup([Slot(p, "dendi_navi_ti1", "invoker", [inst] if p == 1 else []) for p in R.POSITIONS])
        consume_after_match(lu, {1: {"items": [0]}})
        self.assertEqual(inst.durability, 0)

    def test_legendary_durability(self):
        self.assertEqual(fresh(CAT, "butterfly", "legendary").durability, R.RARITY_DURABILITY["legendary"])

    def test_rarity_sets_max_durability(self):
        for rarity, cap in R.RARITY_DURABILITY.items():
            self.assertEqual(fresh(CAT, "butterfly", rarity).durability, cap)

    def test_burn_donates_remaining_durability(self):
        target = ItemInstance("butterfly", "epic", 0)           # máx 8
        self.assertEqual(burn_repair(target, ItemInstance("kaya", "common", 3)), 3)
        self.assertEqual(burn_repair(target, ItemInstance("kaya", "rare", 1)), 1)
        self.assertEqual(target.durability, 4)
        burned = ItemInstance("kaya", "epic", 8)
        self.assertEqual(burn_repair(target, burned), 4)         # não passa do máximo
        self.assertEqual(target.durability, 8)
        self.assertEqual(burned.durability, 0)

    def test_burned_card_with_zero_repairs_nothing(self):
        target = ItemInstance("yasha", "common", 1)
        self.assertEqual(burn_repair(target, ItemInstance("kaya", "epic", 0)), 0)


class ForecastTests(unittest.TestCase):
    def test_mid_queue_has_priority_and_skips_broken_cards(self):
        lu = lineup_from_team("og_ti8", starting=["magic_wand", "phase_boots"], items=["kaya_and_sange"])
        slot = lu.slot(1)
        slot.mid_items = [fresh(CAT, "vanguard", "common"), fresh(CAT, "drum_of_endurance", "common")]
        slot.mid_items[0].durability = 0
        CAT.validate_lineup(lu)
        with mock.patch("dota86.forecast.expected_income", return_value=1700):
            forecast = forecast_build(CAT, lu)[1]
        self.assertEqual([item["loja"] for item in forecast["mid_items"]], ["quebrado", "fim do early"])
        self.assertEqual([item["loja"] for item in forecast["starting"]], ["inicial", "não chega"])

        state = _SideState(lu)
        shops = []
        _shop(CAT, "A", state, "inicial", "initial", shops)
        self.assertEqual(shops[0]["bought"], ["Magic Wand"])
        state.add_gold(1, 1700)
        _shop(CAT, "A", state, "fim do early", "initial", shops)
        self.assertEqual(shops[5]["bought"], ["Drum of Endurance"])
        self.assertEqual([item.item_id for item in state.active(slot, "mid")], ["drum_of_endurance", "magic_wand"])
        durability = slot.mid_items[1].durability
        consume_after_match(lu, state.owned)
        self.assertEqual(slot.mid_items[1].durability, durability - R.DURABILITY_PER_MATCH)

    def test_mid_queue_runs_in_duels_and_fights_and_survives_snapshot(self):
        a = lineup_from_team("og_ti8", starting=["magic_wand"], items=["kaya_and_sange"])
        legacy = lineup_to_json(a)
        self.assertEqual(legacy["v"], 2)
        self.assertEqual(lineup_to_json(lineup_from_json(legacy)), legacy)
        a.slot(1).mid_items = [fresh(CAT, "vanguard", "common")]
        snapshot = lineup_to_json(a)
        self.assertEqual(snapshot["v"], 3)
        self.assertEqual(lineup_to_json(lineup_from_json(snapshot)), snapshot)
        with_mid = lineup_from_json(snapshot)
        for engine in ("duels", "fights"):
            with self.subTest(engine=engine), mock.patch.object(R, "MATCH_ENGINE", engine):
                res = play_match(CAT, with_mid, with_mid, seed=6)
                sales = {row["shop"]: row["bought"] for row in res.shops if row["side"] == "A" and row["pos"] == 1}
                self.assertNotIn("Vanguard", sales["inicial"])
                self.assertIn("Vanguard", sales["fim do early"])
                self.assertIn("Kaya and Sange", sales["late"])
        a.slot(1).mid_items = [fresh(CAT, "kaya_and_sange", "common")]
        with self.assertRaises(CatalogError):
            CAT.validate_lineup(a)

    def test_forecast_follows_shops_and_order(self):
        lu = lineup_from_team("og_ti8", items=["butterfly", "swift_blink"], starting=["magic_wand", "phase_boots"])
        fc = forecast_build(CAT, lu)
        self.assertEqual(fc[1]["starting"][0]["loja"], "inicial")       # 450 cabe nos 600
        self.assertEqual(fc[1]["starting"][1]["loja"], "fim do early")
        self.assertEqual(fc[1]["items"][0]["loja"], "late")             # completos só no late
        self.assertIn(fc[5]["items"][1]["loja"], ("late", "não chega"))

    def test_card_potentials(self):
        lu = lineup_from_team("og_ti8")
        lu.slot(1).pro_rarity = "common"
        info = card_potentials(CAT, lu)
        self.assertEqual(info["slots"][1]["pro"]["teto_nivel"], 10)
        self.assertGreater(info["poder_efetivo"], 0)


class BalanceSmokeTests(unittest.TestCase):
    def test_smart_beats_random_most_of_the_time(self):
        rng = random.Random(5)
        wins = sum(play_match(CAT, smart_lineup(CAT, rng.choice(sorted(CAT.bot_teams())), rng),
                              random_lineup(CAT, rng)).winner == "A" for _ in range(200))
        self.assertGreaterEqual(wins, 150)


if __name__ == "__main__":
    unittest.main()
