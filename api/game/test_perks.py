"""Melhorias (PLAN-DOTA86-028 B-003): pré-requisito, compra, posse."""
import json

from django.core.management import call_command
from django.test import Client, TestCase

from dota86 import perks as P

from . import services as S
from .models import Card, Ledger
from .tests import make_player, open_pack

NEED, COST = P.PERKS["open_all"]["need"]["count"], P.PERKS["open_all"]["fragments"]


def opened(p, n):
    for _ in range(n):
        Ledger.objects.create(player=p, action="chest_free", points_after=0, fragments_after=0)


class PerksTest(TestCase):
    def test_new_account_has_none_and_cannot_buy_without_use(self):
        p = make_player(fragments=COST)
        self.assertEqual(S.owned_perks(p), [])
        opened(p, NEED - 1)
        with self.assertRaisesMessage(S.GameError, "Faltam 1 baús"):
            S.buy_perk(p.pk, "open_all")
        p.refresh_from_db()
        self.assertEqual((p.fragments, S.owned_perks(p)), (COST, []))

    def test_buy_charges_once(self):
        p = make_player(fragments=COST + 5)
        opened(p, NEED - 2)
        Ledger.objects.create(player=p, action="pve_circuit_clear", points_after=0, fragments_after=0, detail={"chests": 2})
        S.buy_perk(p.pk, "open_all")
        with self.assertRaisesMessage(S.GameError, "já tem"):
            S.buy_perk(p.pk, "open_all")
        p.refresh_from_db()
        self.assertEqual((p.fragments, p.perks), (5, ["open_all"]))
        self.assertEqual(Ledger.objects.filter(player=p, action="perk_buy").count(), 1)

    def test_short_of_fragments_and_unknown(self):
        p = make_player(fragments=COST - 1)
        opened(p, NEED)
        for perk in ("open_all", "nada", None, ["open_all"]):
            with self.assertRaises(S.GameError):
                S.buy_perk(p.pk, perk)
        p.refresh_from_db()
        self.assertEqual((p.fragments, p.perks), (COST - 1, []))

    def test_playtester_and_grant_command(self):
        self.assertEqual(S.owned_perks(make_player("pt", playtester=True)), sorted(P.PERKS))
        p = make_player("dev")
        call_command("grant_perk", "open_all", "dev", stdout=open("/dev/null", "w"))
        p.refresh_from_db()
        self.assertEqual(S.owned_perks(p), ["open_all"])

    def test_endpoints(self):
        p = make_player(fragments=COST)
        opened(p, NEED)
        c = Client()
        c.force_login(p.user)
        self.assertEqual(c.get("/api/me").json()["perks"], [])
        self.assertFalse(c.get("/api/perks").json()[0]["owned"])
        r = c.post("/api/perks/buy", json.dumps({"id": "open_all"}), content_type="application/json")
        self.assertTrue(r.json()[0]["owned"])
        self.assertEqual(c.get("/api/me").json()["perks"], ["open_all"])


LOCKED = {
    "/api/combat/quick-repair": ("quick_repair", {"card": 0}),
    "/api/combat/quick-fuse": ("quick_fuse", {"a": 0, "b": 0}),
    "/api/combat/quick-sell": ("quick_sell", {"card": 0}),
    "/api/decks/0/auto-repair": ("repair_all", {"expected_cost": 0}),
    "/api/combat/repair-batch": ("repair_all", {"cards": [], "expected_cost": 0}),
    "/api/combat/fuse-batch": ("fuse_batch", {"pairs": []}),
    "/api/combat/burn-batch": ("triage", {"pairs": []}),
    "/api/combat/forge-repair": ("forge_repair", {"target": 0}),
    "/api/combat/train-batch": ("train_all", {"deck": 0, "fragments": 10, "expected_cost": 10}),
}


class BatchLocksTest(TestCase):
    def test_each_endpoint_needs_its_perk(self):
        p = make_player()
        c = Client()
        c.force_login(p.user)
        for url, (perk, body) in LOCKED.items():
            send = lambda: c.post(url, json.dumps(body), content_type="application/json")
            p.perks = []
            p.save(update_fields=["perks"])
            r = send()
            self.assertEqual(r.status_code, 400, url)
            self.assertIn(P.PERKS[perk]["name"], r.content.decode("unicode_escape"), url)
            p.perks = [perk]
            p.save(update_fields=["perks"])
            self.assertNotIn("Libere a Melhoria", send().content.decode("unicode_escape"), url)

    def test_progress_counts_past_use(self):
        p = make_player()
        for action, detail in (("repair", {"card_id": "a"}), ("repair", {"cards": [1, 2]}), ("fuse", {}),
                               ("fuse_batch", {"pairs": ["a", "b"]}), ("dismantle", {"cards": ["a", "b", "c"]}),
                               ("forge", {}), ("train", {})):
            Ledger.objects.create(player=p, action=action, points_after=0, fragments_after=0, detail=detail)
        self.assertEqual(S.perk_progress(p), {"chests_opened": 0, "has_repair_all": 0, "pairs_by_hand": 1, "confirmed_actions": 3,
                                              "items_repaired": 3, "pairs_fused": 3,
                                              "cards_dismantled": 3, "forges": 1, "trainings": 1})


class TrainBatchTest(TestCase):
    def test_trains_every_pro_of_the_deck_once_and_checks_the_quote(self):
        p = open_pack(make_player("tg", fragments=500))
        d = S.autofill_deck(p, "balanced")
        deck = S.save_deck(p.pk, "um", "balanced", d.get("team_card"), d["slots"], None)
        pros = Card.objects.filter(owner=p, kind="pro", pk__in=deck.card_ids())
        n = pros.count()
        with self.assertRaisesMessage(S.GameError, "custo mudou"):
            S.train_batch(p.pk, deck.pk, 10, 1)
        self.assertEqual(S.train_batch(p.pk, deck.pk, 10, 10 * n), {"trained": n, "cost": 10 * n})
        p.refresh_from_db()
        self.assertEqual(p.fragments, 500 - 10 * n)
        self.assertEqual(Ledger.objects.filter(player=p, action="train").count(), n)
        with self.assertRaisesMessage(S.GameError, "Deck inexistente"):
            S.train_batch(make_player("outro").pk, deck.pk, 10, 10 * n)


class QuickSellTest(TestCase):
    def test_only_a_free_duplicate_is_sold(self):
        p = make_player()
        card = lambda **kw: Card.objects.create(owner=p, kind="hero", card_id="lion", rarity="common", **kw)
        only = card()
        with self.assertRaisesMessage(S.GameError, "última cópia"):
            S.quick_sell(p.pk, only.pk)
        forged = card(forged=True)
        with self.assertRaisesMessage(S.GameError, "última cópia"):
            S.quick_sell(p.pk, only.pk)
        with self.assertRaises(S.GameError):
            S.quick_sell(p.pk, forged.pk)
        second = card(locked=True)
        with self.assertRaises(S.GameError):
            S.quick_sell(p.pk, second.pk)
        self.assertGreater(S.quick_sell(p.pk, only.pk), 0)
        self.assertEqual(Card.objects.filter(owner=p).count(), 2)
