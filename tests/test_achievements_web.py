"""A tela de Conquistas sabe para onde levar cada conquista do motor (PLAN-DOTA86-031 B-003)."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import achievements as A  # noqa: E402


class AchievementsScreenTest(unittest.TestCase):
    def test_every_public_achievement_has_a_destination(self):
        source = (ROOT / "web" / "src" / "achievementsPlan.js").read_text(encoding="utf-8")
        block = source[source.index("export const PLAN = {"):source.index("export const GO_LABEL")]
        planned = set(re.findall(r'^\s*"([a-z0-9-]+)": \{ to:', block, re.M))
        public = {a.id for a in A.ACHIEVEMENTS if not a.secret}
        self.assertEqual(public - planned, set(), "conquista sem destino na tela")
        self.assertEqual(planned - public, set(), "destino para conquista que não existe ou é secreta")


if __name__ == "__main__":
    unittest.main()
