"""PLAN-DOTA86-062 Lote A: iniciar uma partida e abandonar (fechar a janela, recarregar, perder a resposta) tem de contar.

Cada teste faz só o POST que o botão faz, descarta a resposta e não chama mais nada (nem `watched`). Depois confere no
servidor o que ficou: `Match`, Ledger, etapa, ranking, pagamento e desgaste. O duelo com Diamantes de teste era o caminho
que escapava (só contava se o cliente chamasse `resolve`); o Lote B do PLAN-062 o fez liquidar no `start`."""
import json
from datetime import timedelta
from uuid import uuid4

from django.test import Client, TestCase, override_settings
from django.utils import timezone

from . import diamond_pvp as DP
from . import diamonds as D
from dota86 import pve
from . import services as S
from .models import Card, DiamondDuel, Ledger, Match, Player, Rating
from .test_diamond_pvp import SANDBOX, DuelFixture
from .tests import arm_defense, full_deck_cards, make_player


def post(client, path, body):
    return client.post(f"/api/{path}", data=json.dumps(body), content_type="application/json")


def deck_wear(deck):
    return {c.pk: c.durability for c in Card.objects.filter(owner=deck.owner, kind="item", pk__in=deck.card_ids())}


class AbandonBase:
    def snapshot(self, player, deck=None):
        player.refresh_from_db()
        return {"points": player.points, "pve_cleared": player.pve_cleared,
                "career": json.dumps(player.career_progress, sort_keys=True),
                "matches": Match.objects.filter(owner=player).count(),
                "ledger": Ledger.objects.filter(player=player).count(),
                "wear": deck_wear(deck) if deck else None}

    def assert_counted_once(self, before, after, action, *, wear=True):
        self.assertEqual(after["matches"], before["matches"] + 1, "a partida não foi gravada")
        match = Match.objects.filter(owner=self.player).order_by("-pk").first()
        self.assertFalse(match.watched, "o abandono não pode marcar como vista")
        self.assertEqual(Ledger.objects.filter(player=self.player, action=action).count(), 1,
                         "o pagamento tem de existir uma única vez")
        self.assertGreater(after["points"], before["points"], "a partida não pagou")
        if wear:
            self.assertNotEqual(after["wear"], before["wear"], "a partida não desgastou os itens")
        return match

    def reload_and_check_idempotent(self, state):
        """Recarregar a página e listar as partidas não muda nada: nenhuma segunda cobrança."""
        listing = self.client.get("/api/matches")
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(self.snapshot(self.player, self.deck)["matches"], state["matches"])


class PveAbandonTests(AbandonBase, TestCase):
    def setUp(self):
        self.player = make_player("abandono_pve", pve_cleared=6)           # Regional aberto: gasta durabilidade
        team, slots = full_deck_cards(self.player)
        self.deck = S.save_deck(self.player.pk, "principal", "balanced", team, slots)
        self.client = Client()
        self.client.force_login(self.player.user)

    def test_circuit_match_counts_when_the_response_is_dropped(self):
        before = self.snapshot(self.player, self.deck)
        post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 6})      # resposta descartada
        after = self.snapshot(self.player, self.deck)
        match = self.assert_counted_once(before, after, "match_reward")
        self.assertEqual(match.mode, "pve")
        if match.won:
            self.assertEqual(after["pve_cleared"], before["pve_cleared"] + 1 if before["pve_cleared"] < 6 else 6)
        self.reload_and_check_idempotent(after)


class CareerAbandonTests(AbandonBase, TestCase):
    def setUp(self):
        self.player = make_player("abandono_carreira")
        team, slots = full_deck_cards(self.player)
        self.deck = S.save_deck(self.player.pk, "principal", "balanced", team, slots)
        S.set_career_region(self.player.pk, "SA")
        self.player.refresh_from_db()
        self.client = Client()
        self.client.force_login(self.player.user)

    def test_pro_net_match_counts_and_advances_when_the_response_is_dropped(self):
        before = self.snapshot(self.player, self.deck)
        response = post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 10001})
        self.assertEqual(response.status_code, 200)
        after = self.snapshot(self.player, self.deck)
        match = self.assert_counted_once(before, after, "match_reward")
        self.assertEqual(match.mode, "career")
        if match.won:
            self.assertNotEqual(after["career"], before["career"], "a etapa não avançou")
        self.reload_and_check_idempotent(after)

    def test_a_second_abandoned_attempt_is_a_second_match_not_a_refund(self):
        post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 10001})
        mid = self.snapshot(self.player, self.deck)
        post(self.client, "pve/battle", {"deck": self.deck.pk, "stage": 10001})
        end = self.snapshot(self.player, self.deck)
        self.assertEqual(end["matches"], mid["matches"] + 1)


class RankedAbandonTests(AbandonBase, TestCase):
    def setUp(self):
        from . import pvp as P
        P.bot_indexes()
        self.P = P
        self.player = make_player("abandono_ranked", pve_cleared=len(pve.CIRCUITS[0].stages))
        team, slots = full_deck_cards(self.player)
        self.deck = S.save_deck(self.player.pk, "pvp", "balanced", team, slots)
        arm_defense(self.player)                                   # a Ranked exige defesa ativa (PLAN-067)
        defender = make_player("abandono_defensor", pve_cleared=len(pve.CIRCUITS[0].stages))
        d_team, d_slots = full_deck_cards(defender, "og_ti8")
        self.defender_deck = S.save_deck(defender.pk, "pvp", "balanced", d_team, d_slots)
        P.set_defense(defender.pk, self.defender_deck.pk)
        self.defender = defender
        self.client = Client()
        self.client.force_login(self.player.user)

    def test_ranked_match_counts_and_moves_the_rating_when_the_response_is_dropped(self):
        offer = self.P.opponents(self.player.pk, self.deck.pk)
        human = next(o for o in offer["opponents"] if o["kind"] == "human")
        before = self.snapshot(self.player, self.deck)
        rating_before = Rating.objects.filter(player=self.player).values_list("rating", flat=True).first() or 1000.0
        post(self.client, "pvp/battle", {"deck": self.deck.pk, "opponent": {"kind": "human", "id": human["id"]}})
        after = self.snapshot(self.player, self.deck)
        match = self.assert_counted_once(before, after, "pvp_reward")
        self.assertEqual(match.mode, "pvp")
        rating_after = Rating.objects.get(player=self.player).rating
        self.assertTrue(match.rewards.get("ranked"), "a partida contra humano devia valer ranking")
        self.assertNotEqual(rating_after, rating_before, "o ranking não se moveu")
        self.reload_and_check_idempotent(after)


@override_settings(**SANDBOX)
class DuelAbandonTests(DuelFixture, TestCase):
    """Duelo com Diamantes de teste: o resultado sai no `start` (PLAN-062 Lote B). Abandonar não devolve as reservas."""

    def balances_now(self):
        return [(D.summary(p, sandbox=True)["available"], D.summary(p, sandbox=True)["reserved"]) for p in (self.a, self.b)]

    def test_started_duel_abandoned_still_has_a_winner(self):
        row = self.ready()
        started = DP.respond(self.a, row["id"], "start")                       # a resposta é descartada: ninguém chama mais nada
        self.assertIn(started["status"], ("settled", "returned"))
        DiamondDuel.objects.filter(pk=row["id"]).update(expires=timezone.now() - timedelta(hours=1))
        DP.settle_due()
        duel = DiamondDuel.objects.get(pk=row["id"])
        if duel.reason == "draw":                                          # empate de verdade do motor devolve (regra antiga)
            self.assertEqual(self.balances_now(), [(20, 0), (20, 0)])
            return
        self.assertEqual(duel.status, "settled")
        self.assertNotEqual(duel.reason, "no_result")
        a, b = self.balances_now()
        self.assertEqual(sorted([a[0], b[0]]), [15, 24])                   # um perde 5 e o outro leva o prêmio de 9
        self.assertEqual((a[1], b[1]), (0, 0))
