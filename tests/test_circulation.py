"""PLAN-DOTA86-025 R3a: marcador de circulação (beta/lenda), nível e região dos times."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from dota86 import catalog as C, pve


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
        current_teams = {team.id for team in self.cat.teams.values() if team.edition == "Atual 2026"}
        self.assertEqual(set(self.cat.visible_teams()), current_teams)
        self.assertEqual(set(self.cat.visible_pros()),
                         {pro.id for pro in self.cat.pros.values() if pro.team in current_teams})
        self.assertIn("navi_ti1", self.cat.teams)
        self.assertNotIn("navi_ti1", current_teams)

    def test_regional_teams_enter_fixed_routes_but_stay_out_of_random_bot_pool(self):
        regional = {team.id for team in self.cat.teams.values() if team.level in ("aberta", "regional")}
        random_teams = set(self.cat.teams) - regional
        self.assertEqual(set(self.cat.bot_teams()), random_teams)
        self.assertEqual(set(self.cat.bot_pros()),
                         {pro.id for pro in self.cat.pros.values() if pro.team in random_teams})
        sa = next(track for track in pve.career_manifest()["tracks"] if track["id"] == "SA")
        route_teams = {entry if isinstance(entry, str) else entry["team_id"] for entry in sa["teams"]}
        self.assertTrue(route_teams & regional)
        self.assertTrue(all(self.cat.teams[team].region == "SA" for team in route_teams))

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
