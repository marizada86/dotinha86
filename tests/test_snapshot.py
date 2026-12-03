"""Testes do retrato congelado de deck (SPEC-DOTA86-008, M2)."""
import copy
import json
import random
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match, pve  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86.snapshot import lineup_from_json, lineup_to_json, snapshot_hash  # noqa: E402

CAT = load_catalog()


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.lu = smart_lineup(CAT, sorted(CAT.bot_teams())[1], random.Random(7), level=12)

    def test_round_trip_is_identical(self):
        data = lineup_to_json(self.lu)
        back = lineup_from_json(json.loads(json.dumps(data)))   # passa pelo JSON do banco
        self.assertEqual(back, self.lu)
        self.assertEqual(lineup_to_json(back), data)

    def test_replay_from_snapshots_matches(self):
        bot = pve.stage_bot(CAT, 12)
        a, b = lineup_to_json(self.lu), lineup_to_json(bot)
        r1 = play_match(CAT, self.lu, bot, seed=86)
        r2 = play_match(CAT, lineup_from_json(a), lineup_from_json(b), seed=86)
        self.assertEqual((r1.winner, r1.events), (r2.winner, r2.events))

    def test_frozen_values_not_references(self):
        data = lineup_to_json(self.lu)
        self.lu.slots[0].pro_level = 1                 # a coleção muda depois de salvar a defesa
        self.lu.slots[0].items[0].durability = 0
        back = lineup_from_json(data)
        self.assertEqual(back.slots[0].pro_level, 12)
        self.assertGreater(back.slots[0].items[0].durability, 0)

    def test_hash_stable_and_sensitive(self):
        data = lineup_to_json(self.lu)
        self.assertEqual(snapshot_hash(data), snapshot_hash(copy.deepcopy(data)))
        changed = copy.deepcopy(data)
        changed["tactic"] = "farm_late" if data["tactic"] != "farm_late" else "balanced"
        self.assertNotEqual(snapshot_hash(data), snapshot_hash(changed))

    def test_unknown_version_rejected(self):
        data = lineup_to_json(self.lu)
        data["v"] = 99
        with self.assertRaises(ValueError):
            lineup_from_json(data)


if __name__ == "__main__":
    unittest.main()
