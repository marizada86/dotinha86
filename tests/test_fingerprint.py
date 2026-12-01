"""Impressão digital do motor e do catálogo (dota86.fingerprint)."""
import re
import unittest

from dota86 import fingerprint


class FingerprintTest(unittest.TestCase):
    def test_short_hashes_and_stable(self):
        v = fingerprint.versions()
        self.assertEqual(set(v), {"engine", "catalog"})
        self.assertTrue(all(re.fullmatch(r"[0-9a-f]{12}", x) for x in v.values()))
        fingerprint.versions.cache_clear()
        self.assertEqual(fingerprint.versions(), v)          # mesmo código e catálogo → mesma impressão


if __name__ == "__main__":
    unittest.main()
