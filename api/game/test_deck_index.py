"""Cache do índice de força do deck (pvp.deck_index) e comando warm_index (PLAN-075)."""
import tempfile
from io import StringIO
from pathlib import Path
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from dota86.snapshot import lineup_from_json, lineup_to_json

from . import pvp as P
from . import services as S
from .tests import full_deck_cards, make_player


class DeckIndexCacheTests(TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patcher = mock.patch.object(P, "BOT_INDEX_DIR", Path(self.tmp.name))
        patcher.start()
        self.addCleanup(patcher.stop)
        P.deck_index_clear()
        self.addCleanup(P.deck_index_clear)
        p = make_player("deckidx", pve_cleared=5)
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        self.lu, _ = S._lineup(p, d.tactic, d.team_card_id, d.slots)

    def test_same_deck_is_measured_once_and_survives_a_new_process(self):
        with mock.patch.object(P.ST, "strength_index", return_value=7.25) as calc:
            self.assertEqual(P.deck_index(S.catalog(), self.lu), 7.25)
            self.assertEqual(P.deck_index(S.catalog(), self.lu), 7.25)
            self.assertEqual(calc.call_count, 1)
            P.deck_index_clear()                                       # processo novo: lê o arquivo
            self.assertEqual(P.deck_index(S.catalog(), lineup_from_json(lineup_to_json(self.lu))), 7.25)
            self.assertEqual(calc.call_count, 1)

    def test_a_different_deck_or_engine_is_measured_again(self):
        other = lineup_from_json({**lineup_to_json(self.lu), "tactic": "rush" if self.lu.tactic != "rush" else "balanced"})
        with mock.patch.object(P.ST, "strength_index", side_effect=[1.0, 2.0, 3.0]) as calc:
            self.assertEqual(P.deck_index(S.catalog(), self.lu), 1.0)
            self.assertEqual(P.deck_index(S.catalog(), other), 2.0)
            with mock.patch.object(P.fingerprint, "versions", return_value={"engine": "novo", "catalog": "x"}):
                self.assertEqual(P.deck_index(S.catalog(), self.lu), 3.0)
            self.assertEqual(calc.call_count, 3)

    def test_the_cache_is_bounded(self):
        with mock.patch.object(P, "DECK_INDEX_MAX", 2), mock.patch.object(P.ST, "strength_index", return_value=1.0):
            for tactic in ("balanced", "rush", "late"):
                P.deck_index(S.catalog(), lineup_from_json({**lineup_to_json(self.lu), "tactic": tactic}))
        self.assertLessEqual(len(P._deck_index), 2)

    def test_warm_index_command_fills_the_bot_cache(self):
        fake = {n: float(n) for n in range(1, 26)}
        P.bot_indexes.cache_clear()
        self.addCleanup(P.bot_indexes.cache_clear)
        out = StringIO()
        with mock.patch.object(P.ST, "strength_index", side_effect=lambda cat, lu: 1.5):
            call_command("warm_index", stdout=out)
        self.assertIn("25 etapas", out.getvalue())
