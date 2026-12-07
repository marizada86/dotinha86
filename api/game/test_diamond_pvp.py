from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from django.db import close_old_connections
from django.test import TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature
from django.utils import timezone

from . import diamond_pvp as P
from . import diamonds as D
from . import services as S
from dota86.replay_view import swap_sides
from .models import ChatMember, DiamondDuel, Match, PlayerBlock, Rating
from .tests import full_deck_cards, make_player

SANDBOX = dict(PVP_DIAMONDS_SANDBOX=True, VIP_SHOP_SANDBOX=True, LOCAL=True,
               FEDERATION_ENABLED=False, WALLET_ENABLED=False)


def contender(nick, balance=20):
    player = make_player(nick.lower(), nick=nick)
    ChatMember.objects.create(player=player)
    team, slots = full_deck_cards(player)
    deck = S.save_deck(player.pk, f"Deck {nick}", "balanced", team, slots)
    if balance:
        D.record(player, D.Kind.CREDIT, balance, source="test", reference=uuid4(), sandbox=True)
    return player, deck.pk


class DuelFixture:
    def setUp(self):
        self.a, self.a_deck = contender("Atena")
        self.b, self.b_deck = contender("Bruna")

    def invite(self, nonce=None, stake=5):
        return P.invite(self.a, self.b.nick, self.a_deck, stake, nonce or uuid4(), confirmed=True)

    def ready(self):
        duel = self.invite()
        return P.respond(self.b, duel["id"], "accept", deck=self.b_deck, stake=5, confirmed=True)

    def started(self, winner="A", reason="bar"):
        """Inicia o duelo com o motor simulado: o resultado sai no `start` (PLAN-DOTA86-062 Lote B)."""
        row = self.ready()
        with patch.object(P, "play_match", return_value=SimpleNamespace(winner=winner, reason=reason)):
            return P.respond(self.a, row["id"], "start")

    def balances(self, a, b):
        self.assertEqual([(D.summary(p, sandbox=True)["available"], D.summary(p, sandbox=True)["reserved"])
                          for p in (self.a, self.b)], [a, b])


@override_settings(**SANDBOX)
class DiamondDuelTests(DuelFixture, TestCase):
    def test_server_result_and_retries_do_not_change_real_or_ranked_balances(self):
        key = uuid4()
        row = self.invite(key)
        self.assertEqual(self.invite(key)["id"], row["id"])
        self.assertEqual((row["total"], row["fee"], row["prize"]), (10, 1, 9))
        self.balances((20, 0), (20, 0))
        with self.assertRaises(S.GameError):
            P.respond(self.b, row["id"], "accept", deck=self.b_deck, stake=5)
        for _ in range(2):
            self.assertEqual(P.respond(self.b, row["id"], "accept", deck=self.b_deck, stake=5, confirmed=True)["status"],
                             "ready")
        self.balances((15, 5), (15, 5))
        with patch.object(P, "play_match", return_value=SimpleNamespace(winner="B", reason="throne")) as engine:
            for player in (self.a, self.b):                      # repetir o início devolve o mesmo resultado
                final = P.respond(player, row["id"], "start")
                self.assertEqual((final["status"], final["winner"]), ("settled", "B"))
            for player in (self.a, self.b):                      # `resolve` de uma tela antiga só lê o que já foi liquidado
                final = P.respond(player, row["id"], "resolve")
                self.assertEqual((final["status"], final["winner"]), ("settled", "B"))
        engine.assert_called_once()
        self.balances((15, 0), (24, 0))
        self.assertEqual([D.summary(p)["available"] for p in (self.a, self.b)], [0, 0])
        self.assertFalse(Rating.objects.exists())
        self.assertFalse(Match.objects.exists())

    def test_real_engine_resolves_with_server_frozen_decks(self):
        row = self.ready()
        self.a.decks.all().delete()
        result = P.respond(self.b, row["id"], "start")
        self.assertIsNotNone(DiamondDuel.objects.get(pk=row["id"]).seed)
        if result["status"] == "settled":
            self.assertIn(result["reason"], ("throne", "bar", "pw"))
        else:
            self.assertEqual((result["status"], result["reason"]), ("returned", "draw"))

    def test_cancel_refuses_and_expires_without_capture(self):
        row = self.invite()
        P.respond(self.b, row["id"], "decline")
        self.balances((20, 0), (20, 0))
        row = self.ready()
        P.respond(self.b, row["id"], "cancel")
        self.balances((20, 0), (20, 0))
        row = self.ready()
        DiamondDuel.objects.filter(pk=row["id"]).update(expires=timezone.now() - timedelta(seconds=1))
        self.assertEqual(P.settle_due(self.b), 1)
        self.assertEqual(P.settle_due(), 0)
        self.balances((20, 0), (20, 0))
        self.assertEqual(P.state(self.a)["duels"][0]["reason"], "expired")

    def test_started_duel_cannot_be_forfeited_or_returned(self):
        row = self.started(winner="B")
        self.balances((15, 0), (24, 0))
        with patch.object(P, "play_match") as engine:
            for player in (self.a, self.b):
                for action in ("forfeit", "cancel", "resolve", "sync"):
                    self.assertEqual(P.respond(player, row["id"], action)["reason"], "bar")
        engine.assert_not_called()
        self.balances((15, 0), (24, 0))
        ready = self.ready()
        with self.assertRaises(S.GameError):
            P.respond(self.a, ready["id"], "forfeit")             # antes do início não há o que desistir

    def test_abandoned_started_duel_keeps_its_result_after_the_old_deadline(self):
        row = self.started(winner="A")
        DiamondDuel.objects.filter(pk=row["id"]).update(expires=timezone.now() - timedelta(hours=1))
        self.assertEqual(P.settle_due(), 0)
        self.assertEqual(P.state(self.a)["duels"][0]["winner"], "A")
        self.balances((24, 0), (15, 0))

    def test_legacy_running_duel_is_settled_by_the_stored_seed_without_refund(self):
        """Duelo `RUNNING` herdado de antes do Lote B: `settle_due` o joga com a semente guardada, sem devolver reservas."""
        row = self.ready()
        DiamondDuel.objects.filter(pk=row["id"]).update(status="running", seed=123, started_at=timezone.now(),
                                                       expires=timezone.now() - timedelta(minutes=1))
        with patch.object(P, "play_match", return_value=SimpleNamespace(winner="B", reason="bar")) as engine:
            self.assertEqual(P.settle_due(), 1)
        engine.assert_called_once()
        self.assertEqual(DiamondDuel.objects.get(pk=row["id"]).reason, "bar")
        self.balances((15, 0), (24, 0))

    def test_engine_failure_is_the_only_no_result_and_returns_both_reservations(self):
        row = self.ready()
        with patch.object(P, "play_match", side_effect=RuntimeError("motor")):
            final = P.respond(self.a, row["id"], "start")
        self.assertEqual((final["status"], final["reason"]), ("returned", "no_result"))
        self.balances((20, 0), (20, 0))

    def test_tie_and_unknown_result_return_both_reservations(self):
        for reason in ("tie_default", "unknown"):
            final = self.started(winner="A", reason=reason)
            self.assertEqual(final["status"], "returned")
            self.balances((20, 0), (20, 0))

    def test_insufficient_funds_roll_back_and_blocked_user_cannot_accept(self):
        row = self.invite(stake=25)
        with self.assertRaises(S.GameError):
            P.respond(self.b, row["id"], "accept", deck=self.b_deck, stake=25, confirmed=True)
        self.balances((20, 0), (20, 0))
        self.assertEqual(DiamondDuel.objects.get(pk=row["id"]).status, "invited")
        PlayerBlock.objects.create(blocker=self.b, blocked=self.a)
        self.assertEqual(P.respond(self.b, row["id"], "accept", deck=self.b_deck, stake=25, confirmed=True)["reason"],
                         "restricted")
        with self.assertRaises(S.GameError):
            self.invite()

    def test_shortage_on_second_reservation_rolls_back_first(self):
        D.record(self.b, D.Kind.SPEND, 19, source="test", reference=uuid4(), sandbox=True)
        row = self.invite()
        with self.assertRaises(S.GameError):
            P.respond(self.b, row["id"], "accept", deck=self.b_deck, stake=5, confirmed=True)
        self.balances((20, 0), (1, 0))

    def test_invites_are_limited_and_only_one_open_per_pair(self):
        first = self.invite()
        with self.assertRaises(S.GameError):
            P.invite(self.b, self.a.nick, self.b_deck, 5, uuid4(), confirmed=True)
        P.respond(self.a, first["id"], "cancel")
        for _ in range(2):
            row = self.invite()
            P.respond(self.a, row["id"], "cancel")
        with self.assertRaisesMessage(S.GameError, "Limite de 3 convites"):
            self.invite()

    def test_api_rejects_nonparticipants_client_winner_and_production_flags(self):
        outsider, _ = contender("Clara")
        self.client.force_login(outsider.user)
        row = self.ready()
        path = f"/api/pvp-diamonds/{row['id']}"
        sent = {"action": "start", "winner": "A"}
        self.assertEqual(self.client.post(path, sent, content_type="application/json").status_code, 400)
        self.client.force_login(self.b.user)
        with patch.object(P, "play_match", return_value=SimpleNamespace(winner="B", reason="bar")):
            self.assertEqual(self.client.post(path, sent, content_type="application/json").json()["winner"], "B")
        for settings in ({"LOCAL": False}, {"FEDERATION_ENABLED": True}, {"WALLET_ENABLED": True},
                         {"PVP_DIAMONDS_SANDBOX": False}, {"VIP_SHOP_SANDBOX": False}):
            with override_settings(**settings):
                self.assertFalse(self.client.get("/api/pvp-diamonds").json()["enabled"])
                self.assertEqual(self.client.post(path, sent, content_type="application/json").status_code, 400)

    def test_moderation_and_removal_release_remaining_sandbox_reserves(self):
        first = self.ready()
        ChatMember.objects.filter(player=self.b).update(suspended=True)
        self.assertEqual(P.respond(self.a, first["id"], "start")["reason"], "restricted")
        self.balances((20, 0), (20, 0))
        ChatMember.objects.filter(player=self.b).update(suspended=False)
        second = self.ready()
        self.b.delete()
        self.assertEqual(P.settle_due(), 1)
        self.assertEqual(DiamondDuel.objects.get(pk=second["id"]).reason, "account_removed")
        self.assertEqual(D.summary(self.a, sandbox=True)["available"], 20)


@override_settings(**SANDBOX)
class DuelBattleTests(DuelFixture, TestCase):
    """Batalha do duelo (PLAN-062 Lote C): o replay é gravado no início e cada jogador o vê como "você"."""

    def real_start(self):
        row = self.ready()
        return P.respond(self.a, row["id"], "start")

    def test_both_players_get_the_battle_from_their_own_side(self):
        row = self.real_start()
        duel = DiamondDuel.objects.get(pk=row["id"])
        if duel.status != "settled":
            self.skipTest("empate do motor: sem vencedor para conferir")
        mine, theirs = P.battle(self.a, duel.pk), P.battle(self.b, duel.pk)
        self.assertEqual(mine["replay"], duel.replay)                         # o convidante vê o replay original
        self.assertEqual(theirs["replay"], swap_sides(duel.replay))           # o convidado, com os lados trocados
        self.assertNotEqual(mine["won"], theirs["won"])
        self.assertEqual(mine["replay"]["winner"] == "A", mine["won"])
        self.assertEqual(theirs["replay"]["winner"] == "A", theirs["won"])    # em ambos, "A" = você
        self.assertEqual((mine["opponent"], theirs["opponent"]), ("Bruna", "Atena"))
        self.assertEqual(mine["id"], f"duel:{duel.pk}")
        winner = mine if mine["won"] else theirs
        loser = theirs if mine["won"] else mine
        self.assertEqual((winner["rewards"]["duel"]["delta"], loser["rewards"]["duel"]["delta"]), (4, -5))
        self.assertEqual(mine["rewards"]["duel"]["prize"], 9)
        self.assertTrue(P.state(self.a)["duels"][0]["battle"])

    def test_battle_is_closed_before_the_result_and_to_outsiders(self):
        row = self.ready()
        with self.assertRaisesMessage(S.GameError, "Batalha indisponível"):
            P.battle(self.a, row["id"])
        P.respond(self.a, row["id"], "start")
        outsider, _ = contender("Clara")
        with self.assertRaisesMessage(S.GameError, "Batalha indisponível"):
            P.battle(outsider, row["id"])

    def test_returned_without_replay_has_no_battle(self):
        row = self.ready()
        with patch.object(P, "play_match", side_effect=RuntimeError("motor")):
            final = P.respond(self.a, row["id"], "start")
        self.assertFalse(final["battle"])
        with self.assertRaises(S.GameError):
            P.battle(self.a, row["id"])

    def test_mocked_engine_without_replay_leaves_no_battle(self):
        final = self.started(winner="A")
        self.assertFalse(final["battle"])

    def test_api_route_is_get_only_and_for_participants(self):
        row = self.real_start()
        path = f"/api/pvp-diamonds/{row['id']}/battle"
        self.client.force_login(self.b.user)
        data = self.client.get(path).json()
        self.assertEqual(data["mode"], "duel")
        self.assertEqual(data["opponent"], "Atena")
        self.client.force_login(contender("Clara")[0].user)
        self.assertEqual(self.client.get(path).status_code, 400)


@override_settings(**SANDBOX)
class DiamondDuelConcurrencyTests(DuelFixture, TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_two_simultaneous_starts_settle_once(self):
        row = self.ready()
        ready = Barrier(2)

        def resolve(player):
            close_old_connections()
            try:
                ready.wait(timeout=5)
                return P.respond(player, row["id"], "start")["winner"]
            finally:
                close_old_connections()

        with patch.object(P, "play_match", return_value=SimpleNamespace(winner="A", reason="bar")) as engine:
            with ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(list(pool.map(resolve, (self.a, self.b))), ["A", "A"])
        engine.assert_called_once()
        self.balances((24, 0), (15, 0))
