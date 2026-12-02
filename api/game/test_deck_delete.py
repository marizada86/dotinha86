"""Excluir deck salvo (PLAN-DOTA86-022 N2)."""
from django.test import Client, TestCase

from . import achievements as AC
from . import guide as G
from . import pvp as P
from . import services as S
from .models import Card, Deck, DefenseDeck, Match, Player
from .tests import make_player, open_pack


def delete(c, deck_id):
    return c.delete(f"/api/decks/{deck_id}", data="{}", content_type="application/json")


class DeckDeleteTests(TestCase):
    def setUp(self):
        self.p = open_pack(make_player("dono_deck"))
        fill = S.autofill_deck(self.p)
        self.deck = S.save_deck(self.p.pk, "Principal", fill["tactic"], fill["team_card"], fill["slots"])
        self.c = Client()
        self.c.force_login(self.p.user)

    def test_delete_frees_the_cards_and_keeps_the_collection(self):
        before = Card.objects.filter(owner=self.p).count()
        self.assertTrue(S._in_decks(self.p))
        r = delete(self.c, self.deck.pk)
        self.assertEqual((r.status_code, r.json()["name"], r.json()["left"]), (200, "Principal", 0))
        self.assertFalse(Deck.objects.filter(pk=self.deck.pk).exists())
        self.assertEqual(Card.objects.filter(owner=self.p).count(), before)
        self.assertFalse(S._in_decks(self.p))
        self.assertTrue(all(not c["in_deck"] for c in self.c.get("/api/collection").json()))

    def test_only_the_owner_can_delete(self):
        other = make_player("outro_deck")
        c = Client()
        c.force_login(other.user)
        r = delete(c, self.deck.pk)
        self.assertEqual(r.status_code, 400)
        self.assertTrue(Deck.objects.filter(pk=self.deck.pk).exists())
        self.assertEqual(delete(self.c, 999999).status_code, 400)

    def test_requires_login_and_delete_method(self):
        self.assertEqual(delete(Client(), self.deck.pk).status_code, 401)
        r = self.c.post(f"/api/decks/{self.deck.pk}", data="{}", content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertTrue(Deck.objects.filter(pk=self.deck.pk).exists())

    def test_progress_is_kept_after_deleting_the_only_deck(self):
        delete(self.c, self.deck.pk)
        self.p.refresh_from_db()
        got = AC.unlocked_ids(self.p)
        self.assertIn(AC.A.PVE, got)                                # "Primeiro deck": conquistas não se perdem
        self.assertIn("deck-completo", got)
        self.assertTrue(G.progress(self.p)["done"]["draft-deck"])   # a tarefa "montar deck" não volta atrás
        self.assertIsNone(AC.locks(self.p).get("pve"))              # o PvE segue destravado

    def test_history_and_pvp_defense_survive(self):
        match = S.battle_pve(self.p.pk, self.deck.pk, 1)
        Player.objects.filter(pk=self.p.pk).update(pve_cleared=len(S.pve.CIRCUITS[0].stages))   # Arena destrancada
        P.set_defense(self.p.pk, self.deck.pk)
        d = DefenseDeck.objects.get(player=self.p)
        snapshot = d.snapshot
        r = delete(self.c, self.deck.pk)
        self.assertTrue(r.json()["was_defense"])
        d.refresh_from_db()
        self.assertIsNone(d.deck_id)
        self.assertEqual(d.snapshot, snapshot)                      # a defesa é um retrato congelado
        match.refresh_from_db()
        self.assertIsNone(match.deck_id)                            # a partida continua no histórico
        self.assertTrue(Match.objects.filter(pk=match.pk).exists())
        defense = self.c.get("/api/pvp/defense").json()["defense"]
        self.assertIsNone(defense["deck"])
        self.assertIsNotNone(defense["index"])

    def test_other_decks_stay(self):
        fill = S.autofill_deck(self.p)
        second = S.save_deck(self.p.pk, "Segundo", fill["tactic"], fill["team_card"], fill["slots"])
        r = delete(self.c, self.deck.pk)
        self.assertEqual(r.json()["left"], 1)
        self.assertEqual([d["id"] for d in self.c.get("/api/decks").json()], [second.pk])
