"""Durabilidade máxima sorteada por carta (SPEC-DOTA86-015 DUR0: DR1–DR4)."""
import copy
import json
import random
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match, pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86.durability import burn_repair, consume_after_match, mid_max, roll_max  # noqa: E402
from dota86.model import ItemInstance  # noqa: E402
from dota86.snapshot import lineup_from_json, lineup_to_json  # noqa: E402

CAT = load_catalog()
N = 30_000


class RollTests(unittest.TestCase):
    def test_dr1_faixa_pesos_e_media(self):
        for rarity, (lo, hi) in R.RARITY_DURABILITY_RANGE.items():
            rng = random.Random(86)
            got = Counter(roll_max(rarity, rng) for _ in range(N))
            self.assertEqual(set(got), set(range(lo, hi + 1)), rarity)
            total = sum(R.DURABILITY_ROLL_WEIGHTS)
            for v, w in zip(range(lo, hi + 1), R.DURABILITY_ROLL_WEIGHTS):
                self.assertAlmostEqual(got[v] / N, w / total, delta=0.02, msg=f"{rarity} {v}")
            mean = sum(v * n for v, n in got.items()) / N
            self.assertAlmostEqual(mean, mid_max(rarity), delta=0.05, msg=rarity)

    def test_meio_igual_ao_valor_antigo(self):
        self.assertEqual(R.RARITY_DURABILITY, {"common": 3, "rare": 4, "epic": 5, "legendary": 6})

    def test_dr2_piso_da_fusao(self):
        rng = random.Random(1)
        for rarity, (lo, hi) in R.RARITY_DURABILITY_RANGE.items():
            for floor in range(0, hi + 3):
                for _ in range(200):
                    v = roll_max(rarity, rng, floor=floor)
                    self.assertTrue(lo <= v <= hi)
                    self.assertGreaterEqual(v, min(floor, hi))

    def test_instancia_sem_maximo_usa_o_meio(self):
        self.assertEqual(ItemInstance("x", "epic", 2).max_durability, 5)
        self.assertEqual(ItemInstance("x", "epic", 2, 6).max_durability, 6)


class RulesTests(unittest.TestCase):
    def test_dr3_queima_respeita_o_maximo_da_carta(self):
        alvo = ItemInstance("a", "common", 1, 4)
        self.assertEqual(burn_repair(alvo, ItemInstance("b", "epic", 6, 6)), 3)
        self.assertEqual(alvo.durability, 4)
        baixo = ItemInstance("a", "common", 0, 2)
        burn_repair(baixo, ItemInstance("b", "common", 4, 4))
        self.assertEqual(baixo.durability, 2)

    def test_dr3_catalogo_valida_o_maximo(self):
        lu = smart_lineup(CAT, sorted(CAT.bot_teams())[0], random.Random(3), level=5)
        CAT.validate_lineup(lu)
        inst = (lu.slots[0].items + lu.slots[0].starting)[0]
        lo, hi = R.RARITY_DURABILITY_RANGE[inst.rarity]
        inst.max_durability = hi
        inst.durability = hi
        CAT.validate_lineup(lu)
        inst.max_durability = hi + 1
        with self.assertRaises(Exception):
            CAT.validate_lineup(lu)
        inst.max_durability, inst.durability = lo, lo + 1
        with self.assertRaises(Exception):
            CAT.validate_lineup(lu)

    def test_dr3_desgaste_nao_mexe_no_maximo(self):
        lu = smart_lineup(CAT, sorted(CAT.bot_teams())[2], random.Random(4), level=5)
        before = [(i.max_durability) for s in lu.slots for i in s.items + s.starting]
        res = play_match(CAT, lu, pve.stage_bot(CAT, 3), seed=9)
        consume_after_match(lu, res.bought["A"])
        self.assertLess(sum(i.durability for s in lu.slots for i in s.items + s.starting), sum(before))
        after = [(i.max_durability) for s in lu.slots for i in s.items + s.starting]
        self.assertEqual(before, after)


class SnapshotV2Tests(unittest.TestCase):
    def setUp(self):
        self.lu = smart_lineup(CAT, sorted(CAT.bot_teams())[1], random.Random(7), level=12)
        inst = self.lu.slots[0].items[0]
        inst.max_durability = R.RARITY_DURABILITY_RANGE[inst.rarity][1]

    def test_dr4_ida_e_volta_v2(self):
        data = lineup_to_json(self.lu)
        self.assertEqual(data["v"], 2)
        self.assertEqual(len(data["slots"][0]["items"][0]), 4)
        back = lineup_from_json(json.loads(json.dumps(data)))
        self.assertEqual(back, self.lu)
        self.assertEqual(lineup_to_json(back), data)

    def test_dr4_le_retrato_v1(self):
        v1 = copy.deepcopy(lineup_to_json(self.lu))
        v1["v"] = 1
        for s in v1["slots"]:
            s["items"] = [i[:3] for i in s["items"]]
            s["starting"] = [i[:3] for i in s["starting"]]
        old = lineup_from_json(v1)
        for s in old.slots:
            for i in s.items + s.starting:
                self.assertEqual(i.max_durability, R.RARITY_DURABILITY[i.rarity])
        bot = pve.stage_bot(CAT, 12)
        r1 = play_match(CAT, self.lu, bot, seed=86)
        r2 = play_match(CAT, old, bot, seed=86)
        self.assertEqual((r1.winner, r1.events), (r2.winner, r2.events))


if __name__ == "__main__":
    unittest.main()
