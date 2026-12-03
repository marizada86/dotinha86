"""Recálculo do índice das defesas quando o motor muda a escala (SPEC-DOTA86-031)."""
from django.test import TestCase
from django.utils import timezone

from dota86 import strength as ST
from dota86.snapshot import lineup_from_json

from . import pvp as P
from . import services as S
from .models import DefenseDeck, Rating
from .tests import full_deck_cards, make_player


class ReindexDefensesTests(TestCase):
    def test_recomputes_index_and_drops_old_offers(self):
        p = make_player("reidx", pve_cleared=5)
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        lu, _ = S._lineup(p, d.tactic, d.team_card_id, d.slots)
        from dota86.snapshot import lineup_to_json
        old = timezone.now()
        DefenseDeck.objects.create(player=p, deck=d, snapshot=lineup_to_json(lu), snapshot_hash="x", index=99.0)
        updated = DefenseDeck.objects.get(player=p).updated
        Rating.objects.create(player=p, offer={"opponents": []}, offer_at=old)
        self.assertEqual(P.reindex_defenses(), 1)
        row = DefenseDeck.objects.get(player=p)
        self.assertEqual(row.index, ST.strength_index(S.catalog(), lineup_from_json(row.snapshot)))
        self.assertEqual(row.updated, updated)                     # não rejuvenesce defesa inativa
        r = Rating.objects.get(player=p)
        self.assertEqual((r.offer, r.offer_at), ({}, None))
