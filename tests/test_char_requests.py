"""Pedir personagem (PLAN-DOTA86-019 B-007, SPEC-DOTA86-017): regras puras (RQ1, RQ3 e RQ4 no motor)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from dota86 import charrequests as CR  # noqa: E402


class NormalizeTests(unittest.TestCase):
    def test_names_compare_without_accent_case_or_punctuation(self):
        for a, b in (("Dendi", "  dendi "), ("N0tail", "N0-tail"), ("Ame", "AME"), ("Törnqvist", "tornqvist"),
                     ("Anti-Mage", "anti mage")):
            self.assertEqual(CR.normalize_name(a), CR.normalize_name(b), (a, b))
        self.assertNotEqual(CR.normalize_name("Dendi"), CR.normalize_name("Dendy"))

    def test_key_carries_the_kind_and_stays_short(self):
        self.assertEqual(CR.norm_key("pro", "Dendi"), "pro:dendi")
        self.assertNotEqual(CR.norm_key("pro", "Axe"), CR.norm_key("hero", "Axe"))
        self.assertLessEqual(len(CR.norm_key("pro", "x" * 500)), 80)


class CleanTests(unittest.TestCase):
    def test_control_chars_spaces_and_limit(self):
        self.assertEqual(CR.clean_text("  Du\x00 ar​te \n\n  Pro  ", 60), "Du arte Pro")
        self.assertEqual(len(CR.clean_text("a" * 500, CR.NAME_MAX)), CR.NAME_MAX)
        self.assertEqual(CR.clean_text(None, 10), "")

    def test_links_are_detected_in_free_text(self):
        for bad in ("http://x.com", "https://liquipedia.net/dota2/Dendi", "www.site.com", "me chame @fulano"):
            self.assertTrue(CR.has_link(bad), bad)
        for ok in ("Dendi", "um pro ucraniano da Na'Vi", "carry de 2011"):
            self.assertFalse(CR.has_link(ok), ok)


class RefTests(unittest.TestCase):
    def test_only_the_three_formats(self):
        for ok in ("", "https://liquipedia.net/dota2/Dendi", "https://liquipedia.net/dota2/Team_Spirit",
                   "https://www.opendota.com/players/70388657", "opendota:70388657"):
            self.assertTrue(CR.valid_ref(ok), ok)
        for bad in ("http://liquipedia.net/dota2/Dendi", "https://liquipedia.net/dota2/", "https://evil.com/dota2/Dendi",
                    "https://liquipedia.net.evil.com/dota2/Dendi", "https://www.opendota.com/players/abc",
                    "opendota:", "opendota:12 34", "javascript:alert(1)", "https://liquipedia.net/dota2/<script>"):
            self.assertFalse(CR.valid_ref(bad), bad)


class LimitsTests(unittest.TestCase):
    def test_documented_limits_and_status_groups(self):
        self.assertEqual((CR.NEW_PER_DAY, CR.OPEN_MAX, CR.VOTES_PER_DAY), (3, 10, 20))
        self.assertEqual(set(CR.OPEN) | {"approved"}, set(CR.LIVE))
        self.assertTrue(set(CR.FINAL) <= set(CR.STATUSES))
        self.assertTrue(set(CR.OPEN).isdisjoint(CR.FINAL))


if __name__ == "__main__":
    unittest.main()
