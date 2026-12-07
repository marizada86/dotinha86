"""Lojas da preparação (PLAN-DOTA86-060 B-018): a regra de elegibilidade do front é a do motor e a previsão bate com as compras."""
import collections
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import random_lineup  # noqa: E402
from dota86.catalog import item_fits_build_list  # noqa: E402
from dota86.export import catalog_json  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402
from dota86.forecast import forecast_build  # noqa: E402

import shop_fixture  # noqa: E402

CAT = load_catalog()
FIXTURE = ROOT / "tests" / "fixtures" / "shop_catalog.json"
SHOP_ORDER = {"inicial": 0, "fim do early": 1, "late": 2, "não chega": 3, "quebrado": 4}


def sold(item, queue):
    """O que a loja de cada fila vende, como o front decide (web/src/deck.js sellsIn)."""
    return item_fits_build_list(item, queue) and (queue != "starting" or item.cost <= R.STARTING_GOLD)


class FixtureTests(unittest.TestCase):
    def test_the_fixture_the_front_checks_is_not_stale(self):
        self.assertEqual(json.loads(FIXTURE.read_text(encoding="utf-8")), json.loads(json.dumps(shop_fixture.build())),
                         "rode `python -B tools/shop_fixture.py`")

    def test_the_catalog_the_front_gets_carries_the_engine_rule(self):
        for item in catalog_json(CAT)["items"]:
            self.assertEqual(item["build_lists"], [q for q in R.BUILD_LISTS if item_fits_build_list(CAT.items[item["id"]], q)])


class ShopCatalogTests(unittest.TestCase):
    def test_each_phase_sells_what_the_rules_say(self):
        by = {q: {i.id for i in CAT.items.values() if sold(i, q)} for q in R.BUILD_LISTS}
        initial = {i.id for i in CAT.items.values() if i.tier == "initial"}
        complete = {i.id for i in CAT.items.values() if i.tier == "complete"}
        self.assertEqual(by["starting"], {i for i in initial if CAT.items[i].cost <= R.STARTING_GOLD})
        self.assertEqual(by["mid_items"], initial | set(R.MID_COMPLETE_ITEMS))
        self.assertEqual(by["items"], complete)
        for phase, ids in by.items():
            self.assertTrue(ids, phase)
        self.assertTrue(any(CAT.items[i].cost > R.STARTING_GOLD for i in initial))     # há inicial caro que só o Mid vende

    def test_every_item_an_initial_shop_sells_is_bought_there_with_the_starting_gold(self):
        from dota86.shops import buy_queue
        from dota86.model import ItemInstance

        for item in CAT.items.values():
            if sold(item, "starting"):
                queue = [ItemInstance(item.id, "common", 3, 3)]
                _, _, bought, _ = buy_queue(CAT, queue, 0, float(R.STARTING_GOLD))
                self.assertEqual(bought, [0], item.id)


class ForecastMatchesPurchasesTests(unittest.TestCase):
    """O que a loja põe na fila é o que a previsão do build mostra e o que a partida compra."""

    @classmethod
    def setUpClass(cls):
        cls.count = collections.Counter()
        for seed in range(1, 81):
            rng = random.Random(seed)
            a, b = random_lineup(CAT, rng), random_lineup(CAT, rng)
            forecast = forecast_build(CAT, a)
            rows = [r for r in play_fight_match(CAT, a, b, seed=seed).replay()["shops"] if r["side"] == "A"]
            for pos, lists in forecast.items():
                bought = {}
                for r in rows:
                    if r["pos"] == pos:
                        for name in r["bought"]:
                            bought.setdefault(name, r["shop"])
                for items in lists.values():
                    for it in items:
                        actual = bought.get(CAT.items[it["item"]].name, "não chega")
                        kind = "initial" if it["loja"] == "inicial" else "later"
                        cls.count[(kind, actual == it["loja"])] += 1

    def test_the_initial_shop_forecast_is_exact(self):
        self.assertGreater(self.count[("initial", True)], 100)
        self.assertEqual(self.count[("initial", False)], 0)

    def test_the_later_shops_forecast_is_right_nearly_always(self):
        right, wrong = self.count[("later", True)], self.count[("later", False)]
        self.assertGreater(right / (right + wrong), 0.9, (right, wrong))          # o ouro real varia com a partida


if __name__ == "__main__":
    unittest.main()
