"""PLAN-DOTA86-062 Lote D: resposta perdida. O mesmo `nonce` devolve a mesma partida sem cobrar de novo, e a batalha
que o jogador não viu até o fim aparece em `GET /api/matches/unseen` (sem o resultado, para não dar spoiler)."""
import json
from datetime import timedelta

from django.test import Client, TestCase
from django.utils import timezone

from dota86 import pve
from . import services as S
from .models import Ledger, Match
from .tests import full_deck_cards, make_player


def post(client, path, body):
    return client.post(f"/api/{path}", data=json.dumps(body), content_type="application/json")


class NonceTests(TestCase):
    def setUp(self):
        self.player = make_player("nonce_pve", pve_cleared=6)
        team, slots = full_deck_cards(self.player)
        self.deck = S.save_deck(self.player.pk, "principal", "balanced", team, slots)
        self.client = Client()
        self.client.force_login(self.player.user)

    def state(self):
        self.player.refresh_from_db()
        return (Match.objects.filter(owner=self.player).count(), Ledger.objects.filter(player=self.player).count(), self.player.points)

    def test_same_nonce_returns_the_same_match_without_charging_again(self):
        body = {"deck": self.deck.pk, "stage": 6, "nonce": "abc12345-def"}
        first = post(self.client, "pve/battle", body)
        self.assertEqual(first.status_code, 200)
        after_first = self.state()
        second = post(self.client, "pve/battle", body)
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.json()["id"], first.json()["id"])
        self.assertEqual(second.json()["seed"], first.json()["seed"])
        self.assertEqual(self.state(), after_first, "repetir o POST não pode gravar, pagar nem desgastar de novo")

    def test_a_new_nonce_plays_a_new_match(self):
        post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6, "nonce": "nonce-um-1"})
        before = self.state()[0]
        post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6, "nonce": "nonce-dois-2"})
        self.assertEqual(self.state()[0], before + 1)

    def test_without_nonce_behaves_as_before(self):
        post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6})
        before = self.state()[0]
        post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6})
        self.assertEqual(self.state()[0], before + 1)

    def test_invalid_nonce_is_refused_and_nothing_is_played(self):
        before = self.state()
        for bad in ("curto", "x" * 41, "tem espaço aqui", 12345678):
            r = post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6, "nonce": bad})
            self.assertEqual(r.status_code, 400, bad)
        self.assertEqual(self.state(), before)

    def test_nonce_is_per_player(self):
        other = make_player("nonce_outro", pve_cleared=6)
        team, slots = full_deck_cards(other)
        deck = S.save_deck(other.pk, "principal", "balanced", team, slots)
        c = Client()
        c.force_login(other.user)
        a = post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6, "nonce": "mesma-chave-1"}).json()
        b = post(c, "pve/battle", {"deck": deck.pk, "stage": 6, "nonce": "mesma-chave-1"}).json()
        self.assertNotEqual(a["id"], b["id"])

    def test_failed_match_does_not_burn_the_nonce(self):
        r = post(self.client, "pve/battle", {"deck": 999999, "stage": 6, "nonce": "falha-antes-1"})
        self.assertNotEqual(r.status_code, 200)
        ok = post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6, "nonce": "falha-antes-1"})
        self.assertEqual(ok.status_code, 200)

    def test_career_match_nonce(self):
        S.set_career_region(self.player.pk, "SA")
        body = {"deck": self.deck.pk, "stage": 10001, "nonce": "carreira-nonce-1"}
        first = post(self.client, "pve/battle", body).json()
        count = self.state()[0]
        self.assertEqual(post(self.client, "pve/battle", body).json()["id"], first["id"])
        self.assertEqual(self.state()[0], count)


class UnseenTests(TestCase):
    def setUp(self):
        self.player = make_player("nao_vista", pve_cleared=6)
        team, slots = full_deck_cards(self.player)
        self.deck = S.save_deck(self.player.pk, "principal", "balanced", team, slots)
        self.client = Client()
        self.client.force_login(self.player.user)

    def play(self):
        return post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6}).json()

    def unseen(self):
        r = self.client.get("/api/matches/unseen")
        self.assertEqual(r.status_code, 200)
        return r.json()["matches"]

    def test_empty_at_first(self):
        self.assertEqual(self.unseen(), [])

    def test_played_but_not_watched_is_listed_without_the_result(self):
        m = self.play()
        listed = self.unseen()
        self.assertEqual([x["id"] for x in listed], [m["id"]])
        self.assertNotIn("won", listed[0])
        self.assertNotIn("reason", listed[0])

    def test_watched_to_the_end_leaves_the_list(self):
        m = self.play()
        self.assertEqual(post(self.client, f"matches/{m['id']}/watched", {}).status_code, 200)
        self.assertEqual(self.unseen(), [])

    def test_old_and_casual_and_other_players_matches_are_not_listed(self):
        old = self.play()
        Match.objects.filter(pk=old["id"]).update(created=timezone.now() - timedelta(hours=25))
        casual = self.play()
        Match.objects.filter(pk=casual["id"]).update(casual=True)
        other = make_player("nao_vista_outro", pve_cleared=6)
        team, slots = full_deck_cards(other)
        deck = S.save_deck(other.pk, "p", "balanced", team, slots)
        c = Client()
        c.force_login(other.user)
        post(c, "pve/battle", {"deck": deck.pk, "stage": 6})
        self.assertEqual(self.unseen(), [])

    def test_lists_at_most_three_newest_first(self):
        ids = [self.play()["id"] for _ in range(4)]
        self.assertEqual([x["id"] for x in self.unseen()], ids[::-1][:3])

    def test_seen_result_clears_this_and_older_but_does_not_count_as_watched(self):
        """Ajuste do playtest (PLAN-DOTA86-074): quem pula ou abre o resultado não acumula pilha de batalhas."""
        ids = [self.play()["id"] for _ in range(3)]
        self.assertEqual(post(self.client, f"matches/{ids[1]}/seen", {}).status_code, 200)
        self.assertEqual([x["id"] for x in self.unseen()], [ids[2]])
        self.assertFalse(Match.objects.filter(owner=self.player, watched=True).exists())

    def test_seen_refuses_another_players_match(self):
        mine = self.play()["id"]
        other = make_player("nao_vista_intruso")
        c = Client()
        c.force_login(other.user)
        self.assertEqual(post(c, f"matches/{mine}/seen", {}).status_code, 400)
        self.assertEqual([x["id"] for x in self.unseen()], [mine])

    def test_needs_login(self):
        self.assertIn(Client().get("/api/matches/unseen").status_code, (401, 403))
