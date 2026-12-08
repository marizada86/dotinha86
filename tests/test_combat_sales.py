"""Sequência de compra e venda do combate novo (SPEC-DOTA86-075-D, S1 a S7, S10 e S11)."""
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match, pve  # noqa: E402
from dota86 import builds as B  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import fresh, random_lineup, smart_lineup  # noqa: E402
from dota86.fights import _Game  # noqa: E402
from dota86.forecast import build_sequence, forecast_build  # noqa: E402
from dota86.replay_view import swap_sides  # noqa: E402
from dota86.snapshot import lineup_from_json, lineup_to_json  # noqa: E402

OFF = load_catalog(combat_v2=False)
ON = load_catalog(combat_v2=True)


def pool(tier):
    """Itens do tier que servem à posição 1, sem botas, blinks, consumíveis nem peças de evolução."""
    chained = {x for base in R.UPGRADES.values() for x in base} | set(R.UPGRADES) | R.BOOT_UPGRADES | R.BLINK_UPGRADES
    return sorted((i.id for i in ON.items.values()
                   if i.tier == tier and 1 in i.positions and i.id not in chained and i.id not in R.CONSUMABLES),
                  key=lambda x: (ON.items[x].cost, x))


INITIAL, COMPLETE = pool("initial"), pool("complete")
A, B1 = "magic_wand", "wraith_band"                  # vendáveis, com atributo para qualquer herói
C = COMPLETE[:5]


def lineup(starting=(), mid=(), late=(), sales=(), seed=1):
    lu = random_lineup(ON, random.Random(seed), team_id=None)
    for slot in lu.slots:
        slot.starting, slot.mid_items, slot.items = [], [], []
    slot = lu.slot(1)
    slot.starting = [fresh(ON, x) for x in starting]
    slot.mid_items = [fresh(ON, x) for x in mid]
    slot.items = [fresh(ON, x) for x in late]
    slot.sales = [tuple(x) for x in sales]
    return lu


def full_build(sales=()):
    """Dois iniciais, quatro no mid e um no late: o sétimo item não cabe sem vender."""
    return lineup([A, B1], C[:4], [C[4]], sales)


def shopped(lu, gold=None, t=30):
    g = _Game(ON, lu, lineup(seed=2), 1, False)
    g.t = t
    if gold is not None:
        g.eco.unreliable["A"][1] = float(gold)
    g.shop()
    return g


def names(g):
    return [ON.items[x].name for x in g.state["A"].held[1]]


class SaleRuleTests(unittest.TestCase):
    def test_without_a_marked_sale_the_seventh_item_does_not_enter(self):
        g = shopped(full_build(), gold=100_000)
        self.assertEqual(len(g.state["A"].held[1]), R.MAX_ITEMS)
        self.assertNotIn(C[4], g.state["A"].held[1])
        self.assertEqual(g.eco.pocket("A", 1), 100_000 - sum(ON.items[x].cost for x in (A, B1, *C[:4])))
        self.assertFalse(any("sold" in b for b in g.eco.buys))

    def test_marked_sale_happens_with_the_purchase_and_pays_half(self):
        g = shopped(full_build([(A, C[4])]), gold=100_000)
        self.assertNotIn(A, g.state["A"].held[1])
        self.assertIn(C[4], g.state["A"].held[1])
        last = [b for b in g.eco.buys if b["side"] == "A" and b["pos"] == 1][-1]
        self.assertEqual((last["sold"], last["value"]), ([ON.items[A].name], ON.items[A].cost // 2))
        spent = sum(ON.items[x].cost for x in (A, B1, *C))
        self.assertEqual(g.eco.pocket("A", 1), 100_000 - spent + ON.items[A].cost // 2)

    def test_sale_waits_until_pocket_plus_sale_pays_the_item(self):
        before = sum(ON.items[x].cost for x in (A, B1, *C[:4]))
        short = ON.items[C[4]].cost - ON.items[A].cost // 2
        g = shopped(full_build([(A, C[4])]), gold=before + short - 1)
        self.assertIn(A, g.state["A"].held[1])
        self.assertNotIn(C[4], g.state["A"].held[1])
        self.assertEqual(g.eco.sold["A"][1], 0)
        g.eco.unreliable["A"][1] += 1
        g.shop()
        self.assertNotIn(A, g.state["A"].held[1])
        self.assertIn(C[4], g.state["A"].held[1])
        self.assertAlmostEqual(g.eco.pocket("A", 1), 0)

    def test_two_sales_before_the_same_purchase(self):
        lu = lineup([A, B1], C[:4], [C[4]], [(A, C[4]), (B1, C[4])])
        g = shopped(lu, gold=100_000)
        self.assertEqual(len(g.state["A"].held[1]), R.MAX_ITEMS - 1)
        self.assertEqual(g.eco.sold["A"][1], ON.items[A].cost // 2 + ON.items[B1].cost // 2)

    def test_sold_item_loses_power_and_still_counts_as_bought(self):
        kept = shopped(lineup([A], mid=[C[0]]), gold=100_000)
        sold = shopped(lineup([A], mid=[C[0]], sales=[(A, C[0])]), gold=100_000)
        self.assertNotIn(A, [i.item_id for i in sold.state["A"].active(sold.state["A"].lineup.slot(1), "mid")])
        self.assertIn(A, [i.item_id for i in kept.state["A"].active(kept.state["A"].lineup.slot(1), "mid")])
        self.assertLess(sold.power("A", 1, "mid").pw, kept.power("A", 1, "mid").pw)
        self.assertEqual(sold.state["A"].owned[1]["starting"], {0})          # durabilidade gasta o que foi comprado

    def test_consumables_end_at_twelve_minutes_without_gold_back(self):
        lu = lineup(["tango", "healing_salve", "iron_branch"])
        g = _Game(ON, lu, lineup(seed=2), 1, False)
        g.shop()
        pocket = g.eco.pocket("A", 1)
        self.assertEqual(len(g.state["A"].held[1]), 3)
        g.t = R.FIGHT_V2_EARLY_END
        g.shop()
        self.assertEqual(g.state["A"].held[1], ["iron_branch"])
        self.assertEqual(g.eco.pocket("A", 1), pocket)
        self.assertEqual({e["item"] for e in g.eco.expired}, {ON.items["tango"].name, ON.items["healing_salve"].name})


class SaleValidationTests(unittest.TestCase):
    def why(self, starting=(), mid=(), late=(), sales=()):
        return B.sale_problems(ON, lineup(starting, mid, late, sales).slot(1))

    def test_valid_and_each_invalid_reason(self):
        self.assertEqual(self.why([A], [C[0]], sales=[(A, C[0])]), [None])
        self.assertEqual(self.why([A], [C[0]], sales=[(B1, C[0])]), [B.NOT_IN_BUILD])
        self.assertEqual(self.why([A], [C[0], C[1]], sales=[(C[0], C[1])]), [B.NOT_SELLABLE])
        self.assertEqual(self.why([A, B1], sales=[(B1, A)]), [B.SELL_BEFORE_BUY])
        self.assertEqual(self.why([A], [C[0], C[1]], sales=[(A, C[0]), (A, C[1])]), [None, B.SOLD_TWICE])
        self.assertEqual(self.why([R.BASIC_BOOT], ["power_treads", C[0]], sales=[(R.BASIC_BOOT, C[0])]),
                         [B.SOLD_REPLACED])
        self.assertEqual(self.why(["tango"], [C[0]], sales=[("tango", C[0])]), [B.SOLD_EXPIRED])

    def test_invalid_sale_is_ignored_in_the_match(self):
        g = shopped(lineup([A], [C[0], C[1]], sales=[(C[0], C[1])]), gold=100_000)
        self.assertIn(C[0], g.state["A"].held[1])


class SequenceTests(unittest.TestCase):
    def test_steps_show_price_sale_and_inventory_and_flag_the_full_bag(self):
        steps = build_sequence(ON, full_build().slot(1))["steps"]
        self.assertEqual([s["problem"] for s in steps], [None] * 6 + ["sem espaço"])
        self.assertEqual(len(steps[5]["inventory"]), R.MAX_ITEMS)
        done = build_sequence(ON, full_build([(A, C[4])]).slot(1))["steps"]
        self.assertIsNone(done[6]["problem"])
        self.assertEqual(done[6]["sold"], [{"item": A, "value": ON.items[A].cost // 2}])
        self.assertNotIn(A, done[6]["inventory"])

    def test_after_a_full_bag_the_next_items_wait(self):
        lu = lineup([A, B1], C[:4], [C[4], COMPLETE[5]])
        self.assertEqual([s["problem"] for s in build_sequence(ON, lu.slot(1))["steps"][6:]],
                         ["sem espaço", "espera o item anterior"])

    def test_consumable_leaves_before_the_first_mid_step_and_upgrade_is_cheaper(self):
        lu = lineup(["tango", R.BASIC_BOOT], ["power_treads"])
        steps = build_sequence(ON, lu.slot(1))["steps"]
        self.assertEqual(steps[2]["expired"], ["tango"])
        self.assertEqual(steps[2]["replaces"], [R.BASIC_BOOT])
        self.assertEqual(steps[2]["price"], ON.items["power_treads"].cost - ON.items[R.BASIC_BOOT].cost)
        self.assertEqual(steps[2]["inventory"], ["power_treads"])

    def test_forecast_says_when_there_is_no_room(self):
        crowded = lineup([*INITIAL, R.BASIC_BOOT], late=[C[0]])
        self.assertEqual(forecast_build(ON, crowded)[1]["items"][0]["loja"], "sem espaço")
        crowded.slot(1).sales = [(A, C[0])]
        self.assertNotEqual(forecast_build(ON, crowded)[1]["items"][0]["loja"], "sem espaço")


class MatchAndSnapshotTests(unittest.TestCase):
    def test_gold_adds_up_and_the_replay_flips_the_sales(self):
        lu = lineup(["tango", A], C[:4], [C[4], COMPLETE[5]], [(A, COMPLETE[5])])
        sold = 0
        for seed in range(40):
            r = play_match(ON, lu, lineup(seed=2), seed=seed)
            sold += r.stats["A"][0]["sold"]
            row = r.stats["A"][0]
            self.assertAlmostEqual(R.STARTING_GOLD + sum(row["gold_by"].values()) - row["lost"] - row["spent"]
                                   + row["sold"], row["left"], delta=5)
        self.assertGreater(sold, 0)
        replay = r.replay()
        self.assertEqual(replay["expired"][0]["side"], "A")
        self.assertEqual(swap_sides(replay)["expired"][0]["side"], "B")

    def test_snapshot_keeps_the_sales_and_does_not_change_without_them(self):
        plain = lineup_to_json(full_build())
        self.assertTrue(all("sales" not in s for s in plain["slots"]))
        saved = lineup_to_json(full_build([(A, C[4])]))
        self.assertEqual(saved["slots"][0]["sales"], [[A, C[4]]])
        self.assertEqual(lineup_from_json(saved).slot(1).sales, [(A, C[4])])

    def test_switch_off_ignores_the_sales(self):
        with_sales, without = full_build([(A, C[4])]), full_build()
        for lu in (with_sales, without):                        # o motor de hoje não aceita as listas do combate novo
            lu.slot(1).mid_items = []
            lu.slot(1).items = [fresh(OFF, x) for x in C[:2]]
        other = lineup(seed=2)
        a, b = play_match(OFF, with_sales, other, seed=9), play_match(OFF, without, other, seed=9)
        self.assertEqual((a.replay(), a.log), (b.replay(), b.log))
        self.assertNotIn("expired", a.replay())


class BuilderSalesTests(unittest.TestCase):
    """Montador com critério e bots já saem com as vendas que fazem a build caber."""

    def built(self, catalog):
        rng = random.Random(75)
        yield from (smart_lineup(catalog, team, rng) for team in sorted(catalog.bot_teams())[:8])
        yield from (pve.stage_bot(catalog, n) for n in range(1, pve.STAGE_COUNT + 1))
        route = pve.career_routes()[max(pve.career_routes())]
        yield from (pve.career_team_bot(catalog, x["team_id"], 1, x["snapshot_id"],
                                        build=pve.CareerBuild(R.MAX_LEVEL, "legendary", 30))
                    for x in route["teams"])

    def test_every_build_fits_with_valid_sales(self):
        marked = 0
        for lu in self.built(ON):
            for slot in lu.slots:
                seq = build_sequence(ON, slot)
                self.assertEqual([x for x in seq["sales"] if x], [])
                self.assertNotIn("sem espaço", [step["problem"] for step in seq["steps"]])
                marked += len(slot.sales)
        self.assertGreater(marked, 0)

    def test_nothing_is_sold_with_the_switch_off(self):
        self.assertEqual([s.sales for lu in self.built(OFF) for s in lu.slots if s.sales], [])


if __name__ == "__main__":
    unittest.main()
