"""PLAN-DOTA86-067: carta na defesa não luta em outro lugar nem é consumida; tirar a defesa libera na hora."""
from django.test import Client, TestCase, override_settings

from dota86 import pve
from . import diamond_pvp as DP
from . import pvp as P
from . import services as S
from .models import Card, Deck, DefenseDeck, Ledger, Match
from .test_diamond_pvp import SANDBOX, DuelFixture
from .tests import full_deck_cards, give, make_player

REFUSED = "Cartas na defesa não lutam"


def ranked_player(name, **kw):
    p = make_player(name, pve_cleared=len(pve.CIRCUITS[0].stages), **kw)
    team, slots = full_deck_cards(p)
    return p, S.save_deck(p.pk, "defesa", "balanced", team, slots)


class DefenseReservedTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        P.bot_indexes()

    def setUp(self):
        self.p, self.deck = ranked_player("reserva")
        P.set_defense(self.p.pk, self.deck.pk)

    def assert_refused(self, call):
        before = (Match.objects.count(), Ledger.objects.filter(player=self.p).count())
        with self.assertRaisesRegex(S.GameError, REFUSED):
            call()
        self.assertEqual((Match.objects.count(), Ledger.objects.filter(player=self.p).count()), before)

    def test_reserves_every_card_of_the_snapshot(self):
        self.assertEqual(S.defense_card_ids(self.p), {i for i in self.deck.card_ids() if i is not None})

    def test_circuit_career_and_ranked_refuse(self):
        self.assert_refused(lambda: S.battle_pve(self.p.pk, self.deck.pk, 1))
        S.set_career_region(self.p.pk, "SA")
        self.assert_refused(lambda: S.battle_pve(self.p.pk, self.deck.pk, 10001))
        offer = P.opponents(self.p.pk, self.deck.pk)
        o = offer["opponents"][0]
        self.assert_refused(lambda: P.battle(self.p.pk, self.deck.pk, o["kind"], o["id"]))

    def test_ranked_needs_an_active_defense_even_with_a_free_deck(self):
        o = P.opponents(self.p.pk, self.deck.pk)["opponents"][0]
        P.remove_defense(self.p.pk)
        before = Match.objects.count()
        with self.assertRaisesRegex(S.GameError, "Ative uma defesa"):
            P.battle(self.p.pk, self.deck.pk, o["kind"], o["id"])
        self.assertEqual(Match.objects.count(), before)

    def test_ranked_plays_with_a_defense_and_a_different_attack_deck(self):
        team, slots = full_deck_cards(self.p)                   # outras cartas, mesmas identidades
        DefenseDeck.objects.filter(player=self.p).update(deck=None)      # um espaço de deck: edita o mesmo
        attack = S.save_deck(self.p.pk, "ataque", "balanced", team, slots, deck_id=self.deck.pk)
        o = P.opponents(self.p.pk, attack.pk)["opponents"][0]
        self.assertTrue(P.battle(self.p.pk, attack.pk, o["kind"], o["id"]).pk)

    def test_deck_list_marks_the_defending_deck(self):
        c = Client()
        c.force_login(self.p.user)
        mine = lambda: {d["name"]: d["defending"] for d in c.get("/api/decks").json()}
        team, slots = full_deck_cards(self.p)
        Deck.objects.create(owner=self.p, name="ataque", tactic="balanced", team_card_id=team, slots=slots)
        mixed = [dict(s) for s in slots]
        mixed[0]["hero"] = self.deck.slots[0]["hero"]
        Deck.objects.create(owner=self.p, name="misto", tactic="balanced", team_card_id=team, slots=mixed)
        Deck.objects.create(owner=self.p, name="copia", tactic="balanced", team_card_id=self.deck.team_card_id, slots=self.deck.slots)
        self.assertEqual(mine(), {"defesa": True, "ataque": False, "misto": False, "copia": True})
        P.remove_defense(self.p.pk)
        self.assertEqual(set(mine().values()), {False})

    def test_edited_source_deck_with_other_cards_is_an_attack_deck_again(self):
        team, slots = full_deck_cards(self.p)
        edited = S.save_deck(self.p.pk, "defesa", "balanced", team, slots, deck_id=self.deck.pk)
        self.assertEqual(S.defending_decks(self.p, [edited]), set())

    def test_one_reserved_card_in_another_deck_is_enough(self):
        keep = self.deck.slots[0]["hero"]                       # só um herói do deck continua na defesa
        DefenseDeck.objects.filter(player=self.p).update(market_card_ids=[keep])
        self.assert_refused(lambda: S.battle_pve(self.p.pk, self.deck.pk, 1))

    def test_removing_the_defense_frees_the_cards_and_placing_again_reserves(self):
        P.remove_defense(self.p.pk)
        self.assertEqual(S.defense_card_ids(self.p), set())
        self.assertTrue(S.battle_pve(self.p.pk, self.deck.pk, 1).pk)
        self.assertTrue(Ledger.objects.filter(player=self.p, action="pvp_defense_removed").exists())
        P.set_defense(self.p.pk, self.deck.pk)
        self.assert_refused(lambda: S.battle_pve(self.p.pk, self.deck.pk, 1))

    def test_deleting_the_deck_keeps_the_cards_reserved_and_protected(self):
        ids = S.defense_card_ids(self.p)
        S.delete_deck(self.p.pk, self.deck.pk)
        self.assertEqual(S.defense_card_ids(self.p), ids)
        card = Card.objects.filter(pk__in=ids, kind="item").first()
        with self.assertRaisesRegex(S.GameError, "na defesa"):
            S.dismantle(self.p.pk, [card.pk])
        target = give(self.p, "item", card.card_id, durability=1)
        with self.assertRaisesRegex(S.GameError, "na defesa"):
            S.burn(self.p.pk, target.pk, card.pk)
        self.assertTrue(Card.objects.filter(pk=card.pk).exists())

    def test_repair_of_a_defending_item_stays_allowed(self):
        card = Card.objects.filter(pk__in=S.defense_card_ids(self.p), kind="item").first()
        Card.objects.filter(pk=card.pk).update(durability=1)
        self.p.fragments = 500
        self.p.save(update_fields=["fragments"])
        self.assertGreater(S.repair(self.p.pk, card.pk), 0)

    def test_old_defense_without_card_list_uses_the_unchanged_deck(self):
        ids = S.defense_card_ids(self.p)
        DefenseDeck.objects.filter(player=self.p).update(market_card_ids=None)
        self.assertEqual(S.defense_card_ids(self.p), ids)
        DefenseDeck.objects.filter(player=self.p).update(deck=None)
        self.assertEqual(S.defense_card_ids(self.p), set())

    def test_api_delete_and_collection_flag(self):
        c = Client()
        c.force_login(self.p.user)
        flagged = {x["id"] for x in c.get("/api/collection").json() if x["in_defense"]}
        self.assertEqual(flagged, S.defense_card_ids(self.p))
        self.assertEqual(c.delete("/api/pvp/defense").status_code, 200)
        self.assertIsNone(c.get("/api/pvp/defense").json()["defense"])
        self.assertEqual([x for x in c.get("/api/collection").json() if x["in_defense"]], [])
        self.assertEqual(c.delete("/api/pvp/defense").status_code, 200)        # tirar de novo não é erro


@override_settings(**SANDBOX)
class DefenseDuelTests(DuelFixture, TestCase):
    def defend(self, player):
        deck = player.decks.first()
        DefenseDeck.objects.create(player=player, deck=deck, snapshot={}, snapshot_hash="x", index=1.0,
                                   market_card_ids=sorted(i for i in deck.card_ids() if i is not None))

    def test_start_refuses_when_a_card_went_to_defense_after_accept(self):
        row = self.ready()
        self.defend(self.b)
        with self.assertRaisesRegex(S.GameError, REFUSED):
            DP.respond(self.a, row["id"], "start")

    def test_invite_refuses_a_defending_deck(self):
        self.defend(self.a)
        with self.assertRaisesRegex(S.GameError, REFUSED):
            self.ready()
