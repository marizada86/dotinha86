"""Preços do combate novo (SPEC-DOTA86-075-0): tabela da §6A do PLAN-DOTA86-075 e chave desligada = preços de hoje."""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import fingerprint, load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.export import catalog_json  # noqa: E402

TABLE = {
    "abyssal_blade": 6150, "aeon_disk": 3000, "aether_lens": 2100, "aghanim_s_scepter": 4200, "arcane_blink": 6800,
    "arcane_boots": 1500, "armlet_of_mordiggian": 2500, "assault_cuirass": 5125, "battle_fury": 3900,
    "black_king_bar": 4050, "blade_mail": 2350, "blink_dagger": 2250, "bloodstone": 4700, "bloodthorn": 6250,
    "boots_of_speed": 500, "boots_of_travel": 2500, "bracer": 505, "butterfly": 5000, "crimson_guard": 3725,
    "daedalus": 5200, "dagon": 3000, "desolator": 3500, "diffusal_blade": 2500, "disperser": 6100,
    "drum_of_endurance": 1625, "echo_sabre": 2700, "ethereal_blade": 5200, "eul_s_scepter": 2600,
    "eye_of_skadi": 5900, "force_staff": 2200, "glimmer_cape": 2150, "guardian_greaves": 4350, "healing_salve": 100,
    "heart_of_tarrasque": 5300, "heaven_s_halberd": 2400, "helm_of_the_dominator": 2550, "hurricane_pike": 4550,
    "iron_branch": 55, "kaya": 2000, "kaya_and_sange": 4000, "linken_s_sphere": 4800, "lotus_orb": 3850,
    "magic_wand": 460, "manta_style": 4550, "mekansm": 1775, "mjollnir": 5500, "monkey_king_bar": 5000,
    "necronomicon": 2700, "null_talisman": 505, "nullifier": 4350, "octarine_core": 5100, "orb_of_corrosion": 880,
    "overwhelming_blink": 6800, "phase_boots": 1450, "pipe_of_insight": 3725, "poor_man_s_shield": 700,
    "power_treads": 1400, "radiance": 4700, "refresher_orb": 5000, "sange": 2000, "sange_and_yasha": 4000,
    "satanic": 5050, "scythe_of_vyse": 5200, "shiva_s_guard": 4500, "silver_edge": 5700, "solar_crest": 2575,
    "soul_ring": 805, "spirit_vessel": 2725, "swift_blink": 6800, "tango": 90, "tranquil_boots": 900,
    "urn_of_shadows": 875, "vanguard": 1700, "vladmir_s_offering": 2200, "wraith_band": 505, "yasha": 2000,
}

SEED = {i["id"]: i for i in json.loads((ROOT / "data" / "seed" / "items.json").read_text(encoding="utf-8"))}
OFF = load_catalog(combat_v2=False)
ON = load_catalog(combat_v2=True)


class CombatPricesTests(unittest.TestCase):
    def test_off_by_default_keeps_todays_prices(self):
        self.assertFalse(R.COMBAT_V2)
        cat = load_catalog()
        self.assertEqual({k: i.cost for k, i in cat.items.items()}, {k: i["cost"] for k, i in SEED.items()})
        self.assertTrue(all(i.sell is None for i in cat.items.values()))
        self.assertTrue(all("sell" not in row for row in catalog_json(cat)["items"]))

    def test_the_76_prices_match_the_plan_table(self):
        self.assertEqual(len(TABLE), 76)
        self.assertEqual({k: i.cost for k, i in ON.items.items()}, TABLE)

    def test_only_initial_items_sell_for_half(self):
        for key, item in ON.items.items():
            self.assertEqual(item.sell, item.cost // 2 if item.tier == "initial" else None, key)
        rows = {row["id"]: row for row in catalog_json(ON)["items"]}
        self.assertEqual((rows["wraith_band"]["cost"], rows["wraith_band"]["sell"]), (505, 252))
        self.assertNotIn("sell", rows["butterfly"])

    def test_attributes_and_rarity_do_not_change(self):
        # a fase de algumas passivas muda no lote A (tests/test_build_rules.py); o tipo e o valor, não
        for key, item in ON.items.items():
            old = OFF.items[key]
            passive = lambda i: i.passive and (i.passive["type"], i.passive["value"])  # noqa: E731
            self.assertEqual((item.attrs, item.push, passive(item), item.required_rarity, item.tier),
                             (old.attrs, old.push, passive(old), old.required_rarity, old.tier), key)

    def test_what_the_starting_shop_sells_does_not_change(self):
        for key, item in ON.items.items():
            if item.tier == "initial":
                self.assertEqual(item.cost <= R.STARTING_GOLD, OFF.items[key].cost <= R.STARTING_GOLD, key)

    def test_the_switch_loads_the_new_prices_and_renames_engine_caches(self):
        fingerprint.versions.cache_clear()
        self.addCleanup(fingerprint.versions.cache_clear)
        before = fingerprint.versions()["engine"]
        fingerprint.versions.cache_clear()
        with mock.patch.object(R, "COMBAT_V2", True):
            self.assertEqual(load_catalog().items["heart_of_tarrasque"].cost, 5300)
            self.assertNotEqual(fingerprint.versions()["engine"], before)


if __name__ == "__main__":
    unittest.main()
