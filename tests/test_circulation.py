"""PLAN-DOTA86-025 R3a: marcador de circulação (beta/lenda), nível e região dos times."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from dota86 import catalog as C


class CirculationTests(unittest.TestCase):
    def setUp(self):
        self.cat = C.load_catalog()

    def test_historic_teams_are_lenda_and_2026_are_beta(self):
        for t in self.cat.teams.values():
            self.assertEqual(t.circulation, "beta" if t.edition == "Atual 2026" else "lenda", t.id)

    def test_pros_inherit_team_circulation(self):
        for p in self.cat.pros.values():
            self.assertEqual(p.circulation, self.cat.teams[p.team].circulation, p.id)

    def test_visible_only_beta_while_all_stays_complete(self):
        self.assertEqual(len(self.cat.visible_teams()), 26)
        self.assertEqual(len(self.cat.visible_pros()), 130)
        self.assertEqual(len(self.cat.teams), 35)
        self.assertEqual(len(self.cat.pros), 175)

    def test_south_american_teams_stay_out_of_bots(self):
        sa = {k for k, t in self.cat.teams.items() if t.level in ("aberta", "regional")}
        self.assertEqual(len(sa), 10)
        self.assertEqual(sum(1 for p in self.cat.pros.values() if p.team in sa), 50)
        self.assertEqual((len(self.cat.bot_teams()), len(self.cat.bot_pros())), (25, 125))

    def _broken(self, file, field, value):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, True)
        for f in C.DEFAULT_SEED.glob("*.json"):
            shutil.copy(f, tmp / f.name)
        rows = json.loads((tmp / f"{file}.json").read_text(encoding="utf-8"))
        rows[0][field] = value
        (tmp / f"{file}.json").write_text(json.dumps(rows), encoding="utf-8")
        return tmp

    def test_invalid_values_are_rejected(self):
        for file, field, value in (("teams", "circulation", "x"), ("teams", "level", "x"), ("teams", "region", "x"),
                                   ("pros", "circulation", "x"), ("pros", "position_source", "x")):
            with self.assertRaises(C.CatalogError, msg=field):
                C.load_catalog(self._broken(file, field, value))


if __name__ == "__main__":
    unittest.main()
