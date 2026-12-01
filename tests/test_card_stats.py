"""Paridade dos números da carta com o motor (SPEC-DOTA86-010 C1, K1).

O fixture é gerado pelo motor; o front confere `cardStats` contra ele (web/scripts/check_card_stats.mjs).
Aqui garantimos que o fixture não ficou velho e que os casos cobrem o que importa.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "engine"))

import card_stats_fixture as F  # noqa: E402
from dota86 import load_catalog  # noqa: E402
from dota86.export import catalog_json  # noqa: E402


class CardStatsFixture(unittest.TestCase):
    def test_fixture_em_dia_com_o_motor(self):
        on_disk = F.OUT.read_text(encoding="utf-8")
        self.assertEqual(on_disk, F.dumps(F.build()),
                         "fixture velho: rode `python tools/card_stats_fixture.py` e o check do front")

    def test_casos_cobrem_tipos_e_potencial_reduzido(self):
        cases = F.build()["cases"]
        self.assertEqual({c["card"]["kind"] for c in cases}, {"hero", "item", "pro", "team"})
        for kind in ("hero", "item", "pro", "team"):
            self.assertTrue(any(c["card"]["kind"] == kind and c["expected"]["potential"] < 1 for c in cases),
                            f"falta caso de {kind} abaixo do requisito")

    def test_catalogo_exporta_regras(self):
        rules = catalog_json(load_catalog())["rules"]
        for k in ("potential_step", "max_level", "pro_level_cap_step", "pro_level_bonus", "syn_signature",
                  "team_bonus", "tactic_favored"):
            self.assertIn(k, rules)
        json.dumps(rules)  # serializável


if __name__ == "__main__":
    unittest.main()
