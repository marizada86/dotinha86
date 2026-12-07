"""Item quebrado: não se equipa, sai do deck ao quebrar e some em 24 h sem conserto (PLAN-DOTA86-063, Lote A)."""
import json
from datetime import timedelta

from django.test import Client, TestCase
from django.utils import timezone

from . import market
from . import services as S
from .models import Card, Deck, Ledger, Match
from .tests import full_deck_cards, give, make_player


class BrokenItemTests(TestCase):
    def setUp(self):
        self.p = make_player("quebra", pve_cleared=6, fragments=500)
        team, slots = full_deck_cards(self.p)
        self.deck = S.save_deck(self.p.pk, "principal", "balanced", team, slots)

    def bought_item(self):
        """Um item do deck que a partida compra (a loja inicial sempre compra)."""
        return Card.objects.get(pk=self.deck.slots[0]["starting"][0])

    def test_server_refuses_to_equip_a_broken_item(self):
        item = self.bought_item()
        spare = give(self.p, "item", item.card_id, item.rarity, durability_max=3, durability=0)
        slots = json.loads(json.dumps(self.deck.slots))
        slots[0]["starting"] = [spare.pk]
        with self.assertRaisesMessage(S.GameError, "Item quebrado"):
            S.save_deck(self.p.pk, "principal", "balanced", self.deck.team_card_id, slots, self.deck.pk)
        with self.assertRaisesMessage(S.GameError, "Item quebrado"):
            S.deck_draft_preview(self.p, "balanced", self.deck.team_card_id, slots)
        spare.refresh_from_db()
        self.assertEqual(spare.durability, 0)

    def test_working_item_is_still_accepted(self):
        item = self.bought_item()
        spare = give(self.p, "item", item.card_id, item.rarity, durability_max=3, durability=1)
        slots = json.loads(json.dumps(self.deck.slots))
        slots[0]["starting"] = [spare.pk]
        deck = S.save_deck(self.p.pk, "principal", "balanced", self.deck.team_card_id, slots, self.deck.pk)
        self.assertEqual(deck.slots[0]["starting"], [spare.pk])

    def test_item_leaves_every_deck_when_it_breaks_in_a_match(self):
        item = self.bought_item()
        Card.objects.filter(pk=item.pk).update(durability=1)
        other = S.save_deck(self.p.pk, "reserva", "balanced", self.deck.team_card_id,
                            json.loads(json.dumps(self.deck.slots)))
        match = S.battle_pve(self.p.pk, self.deck.pk, 6)
        item.refresh_from_db()
        self.assertEqual(item.durability, 0)
        self.assertIsNotNone(item.broken_at)
        for deck in (Deck.objects.get(pk=self.deck.pk), Deck.objects.get(pk=other.pk)):
            self.assertNotIn(item.pk, deck.card_ids())
        broken = {b["card"]: b for b in match.rewards["broken"]}
        self.assertIn(item.pk, broken)
        self.assertEqual(broken[item.pk]["until"], (item.broken_at + S.BROKEN_TTL).isoformat())
        self.assertIsNotNone(Card.objects.get(pk=item.pk).broken_at)

    def test_slot_without_items_still_saves_and_plays(self):
        """D7: a posição que perde todos os itens continua válida para salvar e jogar (a compra só não tem o que comprar)."""
        slots = json.loads(json.dumps(self.deck.slots))
        for slot in slots:
            slot["starting"], slot["mid_items"], slot["items"] = [], [], []
        deck = S.save_deck(self.p.pk, "sem itens", "balanced", self.deck.team_card_id, slots)
        match = S.battle_pve(self.p.pk, deck.pk, 6)
        self.assertTrue(Match.objects.filter(pk=match.pk).exists())

    def test_working_items_are_not_marked(self):
        item = self.bought_item()
        Card.objects.filter(pk=item.pk).update(durability=3, durability_max=3)
        match = S.battle_pve(self.p.pk, self.deck.pk, 6)
        item.refresh_from_db()
        self.assertEqual(item.durability, 2)
        self.assertIsNone(item.broken_at)
        self.assertNotIn(item.pk, [b["card"] for b in match.rewards.get("broken", [])])
        self.assertIn(item.pk, Deck.objects.get(pk=self.deck.pk).card_ids())

    def broken(self, hours):
        card = give(self.p, "item", "magic_wand", "common", durability_max=4, durability=0)
        Card.objects.filter(pk=card.pk).update(broken_at=timezone.now() - timedelta(hours=hours))
        return card

    def test_item_disappears_after_24_hours_once_with_ledger(self):
        late, fresh = self.broken(24.1), self.broken(23)
        self.assertEqual(S.expire_broken(), 1)
        self.assertFalse(Card.objects.filter(pk=late.pk).exists())
        self.assertTrue(Card.objects.filter(pk=fresh.pk).exists())
        self.assertEqual(S.expire_broken(), 0)
        entries = Ledger.objects.filter(player=self.p, action="broken_expired")
        self.assertEqual(entries.count(), 1)
        self.assertEqual(entries[0].detail["cards"], ["magic_wand:common"])

    def test_expired_item_cannot_be_repaired(self):
        late = self.broken(25)
        with self.assertRaises(S.GameError):
            S.repair(self.p.pk, late.pk)      # a recusa desfaz a transação; a próxima leitura apaga o item
        self.assertEqual(S.expire_broken(), 1)
        self.assertFalse(Card.objects.filter(pk=late.pk).exists())

    def test_repair_within_the_window_clears_the_clock(self):
        card = self.broken(10)
        cost = S.repair(self.p.pk, card.pk)
        self.assertEqual(cost, 4 * 4)
        card.refresh_from_db()
        self.assertEqual((card.durability, card.broken_at), (4, None))
        self.assertEqual(S.expire_broken(), 0)

    def test_batch_repair_and_burn_clear_the_clock(self):
        a, b = self.broken(2), self.broken(3)
        cost = sum(S._repair_cost(c) for c in (a, b))
        S.repair_batch(self.p.pk, [a.pk], S._repair_cost(a))
        a.refresh_from_db()
        self.assertIsNone(a.broken_at)
        fodder = give(self.p, "item", "daedalus", "epic", durability_max=6)
        S.burn(self.p.pk, b.pk, fodder.pk)
        b.refresh_from_db()
        self.assertEqual((b.durability, b.broken_at), (6 if b.durability_max >= 6 else b.durability_max, None))
        self.assertGreater(cost, 0)

    def test_burning_a_broken_donor_does_not_repair(self):
        target, donor = self.broken(2), self.broken(2)
        self.assertEqual(S.burn(self.p.pk, target.pk, donor.pk), 0)
        target.refresh_from_db()
        self.assertIsNotNone(target.broken_at)

    def test_broken_item_is_not_market_eligible_and_can_be_dismantled(self):
        card = self.broken(1)
        Card.objects.filter(pk=card.pk).update(market_origin="chest")
        card.refresh_from_db()
        self.assertFalse(market.eligible(card, market.availability(self.p)))
        self.assertEqual(S.dismantle(self.p.pk, [card.pk]) > 0, True)

    def test_collection_shows_deadline_and_expires_lazily(self):
        c = Client()
        c.force_login(self.p.user)
        live = self.broken(5)
        gone = self.broken(30)
        rows = {r["id"]: r for r in c.get("/api/collection").json()}
        self.assertNotIn(gone.pk, rows)
        until = rows[live.pk]["broken_until"]
        self.assertEqual(until, (Card.objects.get(pk=live.pk).broken_at + S.BROKEN_TTL).isoformat().replace("+00:00", "Z")
                         if until.endswith("Z") else (Card.objects.get(pk=live.pk).broken_at + S.BROKEN_TTL).isoformat())
        working = next(r for r in rows.values() if r["kind"] == "item" and r["durability"])
        self.assertIsNone(working["broken_until"])

    def test_decks_endpoint_expires_too(self):
        c = Client()
        c.force_login(self.p.user)
        gone = self.broken(48)
        self.assertEqual(c.get("/api/decks").status_code, 200)
        self.assertFalse(Card.objects.filter(pk=gone.pk).exists())
