"""Cache do índice de força dos bots (pvp.bot_indexes): arquivo pela impressão digital do motor e do catálogo."""
import json
import tempfile
from pathlib import Path
from unittest import mock

from django.test import SimpleTestCase

from dota86 import fingerprint, pve

from . import pvp as P


class BotIndexCacheTests(SimpleTestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patcher = mock.patch.object(P, "BOT_INDEX_DIR", Path(self.tmp.name))
        patcher.start()
        self.addCleanup(patcher.stop)
        P.bot_indexes.cache_clear()
        self.addCleanup(P.bot_indexes.cache_clear)
        self.fake = {n: float(n) for n in range(1, pve.STAGE_COUNT + 1)}

    def test_writes_file_named_by_fingerprint_and_reads_it_back(self):
        with mock.patch.object(P.ST, "strength_index", side_effect=lambda cat, lu: 1.5) as calc:
            first = P.bot_indexes()
        self.assertEqual(calc.call_count, pve.STAGE_COUNT)
        v = fingerprint.versions()
        f = Path(self.tmp.name) / f"dota86-bot-index-{v['engine']}-{v['catalog']}.json"
        self.assertTrue(f.exists())
        P.bot_indexes.cache_clear()                    # processo novo: lê o arquivo, sem refazer a conta
        with mock.patch.object(P.ST, "strength_index", side_effect=AssertionError("não devia calcular")):
            self.assertEqual(P.bot_indexes(), first)

    def test_broken_or_incomplete_file_is_recomputed(self):
        f = P._bot_index_file()
        for content in ("{não é json", json.dumps({"1": 2.0})):
            f.write_text(content, encoding="utf-8")
            P.bot_indexes.cache_clear()
            with mock.patch.object(P.ST, "strength_index", side_effect=lambda cat, lu: 2.5) as calc:
                data = P.bot_indexes()
            self.assertEqual(calc.call_count, pve.STAGE_COUNT)
            self.assertEqual(set(data), set(range(1, pve.STAGE_COUNT + 1)))

    def test_other_fingerprint_does_not_reuse(self):
        (Path(self.tmp.name) / "dota86-bot-index-velho-velho.json").write_text(json.dumps(self.fake), encoding="utf-8")
        with mock.patch.object(P.ST, "strength_index", side_effect=lambda cat, lu: 3.0) as calc:
            P.bot_indexes()
        self.assertEqual(calc.call_count, pve.STAGE_COUNT)
