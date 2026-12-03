"""Testes do circuito PvE no motor (SPEC-DOTA86-005)."""
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog, play_match  # noqa: E402
from dota86 import pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.power import effective_power  # noqa: E402

CAT = load_catalog()


class LadderTests(unittest.TestCase):
    def test_bots_file_in_sync_with_specs(self):
        seeds = pve.load_bot_seeds()
        self.assertEqual(sorted(seeds), list(range(1, pve.STAGE_COUNT + 1)))

    def test_stale_bots_file_is_rejected(self):
        data = json.loads(pve.BOTS_FILE.read_text(encoding="utf-8"))
        data["stages"][0]["spec"][2] += 1                       # nível diferente da BotSpec
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "pve_bots.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(pve.StaleBotsError):
                pve.load_bot_seeds(path)

    def test_stage_bot_is_fixed_and_valid(self):
        for n in range(1, pve.STAGE_COUNT + 1):
            a, b = pve.stage_bot(CAT, n), pve.stage_bot(CAT, n)
            self.assertEqual(a, b)
            self.assertIsNot(a, b)                              # cópia: quem chama pode alterar
            CAT.validate_lineup(a)
            spec = pve.stage_info(n)[2]
            for s in a.slots:
                self.assertEqual(s.pro_level, spec.level)
                self.assertLessEqual(len(s.starting), spec.initial)
                self.assertLessEqual(len(s.items), spec.complete)
                for inst in s.items + s.starting:
                    self.assertLessEqual(R.RARITIES.index(inst.rarity), R.RARITIES.index(spec.rarity))

    def test_power_grows_within_each_circuit_and_between_circuits(self):
        medians = []
        for c in pve.CIRCUITS:
            powers = [pve.stage_power(CAT, n) for n in range(1, pve.STAGE_COUNT + 1) if pve.stage_info(n)[0] is c]
            for a, b in zip(powers, powers[1:]):
                self.assertGreaterEqual(b, a * (1 + pve.STAGE_MIN_STEP) - 1e-6)
            medians.append(sorted(powers)[len(powers) // 2])
        self.assertEqual(medians, sorted(medians))

    def test_stage_numbering(self):
        self.assertEqual(pve.STAGE_COUNT, sum(len(c.stages) for c in pve.CIRCUITS))
        self.assertTrue(pve.is_circuit_final(len(pve.CIRCUITS[0].stages)))
        self.assertFalse(pve.is_circuit_final(1))
        with self.assertRaises(ValueError):
            pve.stage_info(0)

    def test_rewards_defined_for_every_circuit(self):
        for c in pve.CIRCUITS:
            self.assertIn(c.id, E.PVE_FIRST_CLEAR)
            self.assertIn(c.id, E.PVE_CIRCUIT_CLEAR)


class NewPlayerTests(unittest.TestCase):
    def _collection(self, seed):
        rng = random.Random(seed)
        return [(k, i, "common", R.RARITY_DURABILITY["common"] if k == "item" else None)
                for k, i in pve.starter_pack(CAT, rng, E.STARTER_INITIAL_ITEMS, E.STARTER_COMPLETE_ITEMS)]

    def test_starter_pack_guarantees_a_deck(self):
        for seed in range(30):
            cards = self._collection(seed)
            pros = sorted(CAT.pros[i].position for k, i, *_ in cards if k == "pro")
            self.assertEqual(pros, list(R.POSITIONS))
            self.assertEqual(sum(k == "hero" for k, *_ in cards), 5)
            self.assertEqual(sum(k == "team" for k, *_ in cards), 1)
            self.assertEqual(sum(k == "item" for k, *_ in cards), E.STARTER_INITIAL_ITEMS + E.STARTER_COMPLETE_ITEMS)

    def test_autofill_is_valid_and_uses_each_card_once(self):
        for seed in range(30):
            cards = self._collection(seed)
            lu, keys = pve.autofill(CAT, cards)
            CAT.validate_lineup(lu)
            used = [keys["team"]] + [i for k in keys["slots"].values()
                                     for i in (k["pro"], k["hero"], *k["starting"], *k["items"])]
            self.assertEqual(len(used), len(set(used)))
            for s in lu.slots:                              # compra do mais barato ao mais caro
                costs = [CAT.items[i.item_id].cost for i in s.starting]
                self.assertEqual(costs, sorted(costs))
                if costs:
                    self.assertLessEqual(costs[0], R.STARTING_GOLD)

    def test_autofill_skips_broken_items(self):
        cards = [c if c[0] != "item" else (*c[:3], 0) for c in self._collection(1)]
        lu = pve.collection_deck(CAT, cards)
        self.assertFalse(any(s.items or s.starting for s in lu.slots))

    def test_new_deck_beats_first_stage_mostly(self):
        """Jogador novo no dia 1 (PLAN-DOTA86-013: pacote aleatório + dicas do colecionador com o kit).

        `new_player_day_one` usa uma janela de avulsos: cerca de 1,4% das contas ainda não monta o deck nela
        (o E7′ fecha 100% com as ferramentas do dia). Essas contas contam como não-vitória."""
        from dota86 import collector
        rng = random.Random(7)
        wins = 0
        for seed in range(40):
            cards, _ = collector.new_player_day_one(CAT, random.Random(100 + seed))
            match_seed = rng.randrange(1 << 31)
            try:
                lu = pve.collection_deck(CAT, cards)
            except ValueError:
                continue
            wins += play_match(CAT, lu, pve.stage_bot(CAT, 1), seed=match_seed).winner == "A"
        self.assertGreaterEqual(wins, 32)

    def test_chest_slots(self):
        slots = E.draw_chest_slots(random.Random(3))
        self.assertEqual(len(slots), E.CHEST_CARDS)
        for key, rar in slots:
            self.assertIn(key, E.CARD_TYPE_WEIGHTS)
            self.assertIn(rar, R.RARITIES)


if __name__ == "__main__":
    unittest.main()
