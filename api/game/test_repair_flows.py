"""Reparo em lote, "forjar e queimar" e queima em lote (PLAN-DOTA86-022 U3)."""
from django.test import Client, TestCase

from dota86 import economy as E

from . import services as S
from .models import Card, Ledger, Player
from .tests import give, make_player, open_pack


def post(c, path, body):
    import json
    return c.post(f"/api/combat/{path}", data=json.dumps(body), content_type="application/json")


class RepairFlowsBase(TestCase):
    def setUp(self):
        self.p = open_pack(make_player("reparo", fragments=500))
        Player.objects.filter(pk=self.p.pk).update(perks=["repair_all", "forge_repair", "triage"])
        self.c = Client()
        self.c.force_login(self.p.user)
        self.items = list(Card.objects.filter(owner=self.p, kind="item").order_by("pk"))
        self.assertGreaterEqual(len(self.items), 4)

    def wear(self, card, to=1):
        Card.objects.filter(pk=card.pk).update(durability=min(to, card.durability_max))
        card.refresh_from_db()
        return card

    def fragments(self):
        return Player.objects.get(pk=self.p.pk).fragments


class RepairBatchTests(RepairFlowsBase):
    def test_repairs_favorites_without_workbench_perk(self):
        favorite = give(self.p, "item", "magic_wand", durability=1)
        other = give(self.p, "item", "black_king_bar", durability=1)
        Player.objects.filter(pk=self.p.pk).update(perks=[], favorite_items=[favorite.card_id])
        cost = (favorite.durability_max - favorite.durability) * E.REPAIR_FRAGMENTS_PER_POINT
        body = {"cards": [favorite.pk], "expected_cost": cost}

        self.assertEqual(post(self.c, "repair-batch", body).status_code, 400)
        rejected = post(self.c, "repair-favorites", {"cards": [other.pk], "expected_cost": cost})
        self.assertEqual(rejected.status_code, 400)
        self.assertIn("favoritos", rejected.json()["error"])
        self.assertEqual(self.fragments(), 500)

        result = post(self.c, "repair-favorites", body)
        self.assertEqual((result.status_code, result.json()["cost"]), (200, cost))
        favorite.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual((favorite.durability, other.durability), (favorite.durability_max, 1))
        self.assertEqual(self.fragments(), 500 - cost)

    def test_repairs_several_items_with_one_charge(self):
        a, b = self.wear(self.items[0]), self.wear(self.items[1])
        cost = sum((x.durability_max - x.durability) * E.REPAIR_FRAGMENTS_PER_POINT for x in (a, b))
        before = Ledger.objects.filter(player=self.p, action="repair").count()
        r = post(self.c, "repair-batch", {"cards": [a.pk, b.pk, a.pk], "expected_cost": cost})
        self.assertEqual((r.status_code, r.json()["cost"]), (200, cost))
        self.assertEqual(self.fragments(), 500 - cost)
        for x in (a, b):
            x.refresh_from_db()
            self.assertEqual(x.durability, x.durability_max)
        self.assertEqual(Ledger.objects.filter(player=self.p, action="repair").count(), before + 1)

    def test_changed_cost_charges_nothing(self):
        a = self.wear(self.items[0])
        r = post(self.c, "repair-batch", {"cards": [a.pk], "expected_cost": 1})
        self.assertEqual(r.status_code, 400)
        self.assertIn("custo mudou", r.json()["error"])
        a.refresh_from_db()
        self.assertEqual((a.durability, self.fragments()), (1, 500))

    def test_rejects_other_players_cards_and_non_items(self):
        other = open_pack(make_player("outro_reparo"))
        theirs = Card.objects.filter(owner=other, kind="item").first()
        self.assertEqual(post(self.c, "repair-batch", {"cards": [theirs.pk], "expected_cost": 0}).status_code, 400)
        hero = Card.objects.filter(owner=self.p, kind="hero").first()
        r = post(self.c, "repair-batch", {"cards": [hero.pk], "expected_cost": 0})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(post(self.c, "repair-batch", {"cards": [], "expected_cost": 0}).status_code, 400)

    def test_not_enough_fragments_rolls_back(self):
        Player.objects.filter(pk=self.p.pk).update(fragments=1)
        a = self.wear(self.items[0])
        cost = (a.durability_max - a.durability) * E.REPAIR_FRAGMENTS_PER_POINT
        r = post(self.c, "repair-batch", {"cards": [a.pk], "expected_cost": cost})
        self.assertEqual(r.status_code, 400)
        a.refresh_from_db()
        self.assertEqual(a.durability, 1)


class ForgeRepairTests(RepairFlowsBase):
    def worn_forgeable(self):
        item = next(i for i in S.catalog().items if S.forge_price(i) == 0)
        return give(self.p, "item", item, durability=1)

    def test_forges_and_burns_in_one_step_for_free(self):
        t = self.worn_forgeable()
        count = Card.objects.filter(owner=self.p).count()
        r = post(self.c, "forge-repair", {"target": t.pk})
        self.assertEqual(r.status_code, 200, r.content)
        gain = r.json()["repaired"]
        self.assertGreater(gain, 0)
        t.refresh_from_db()
        self.assertEqual(t.durability, min(t.durability_max, 1 + gain))
        self.assertEqual(Card.objects.filter(owner=self.p).count(), count)       # a cópia forjada foi queimada
        self.assertEqual(self.fragments(), 500)                                   # Forja grátis
        self.assertEqual(Player.objects.get(pk=self.p.pk).forges_today, 1)

    def test_daily_forge_limit_rolls_back_everything(self):
        t = self.worn_forgeable()
        Player.objects.filter(pk=self.p.pk).update(forges_today=E.limits(False)["forges"])
        r = post(self.c, "forge-repair", {"target": t.pk})
        self.assertEqual(r.status_code, 400)
        self.assertIn("Forja", r.json()["error"])
        t.refresh_from_db()
        self.assertEqual(t.durability, 1)
        self.assertFalse(Card.objects.filter(owner=self.p, forged=True).exists())

    def test_whole_item_and_non_item_are_refused(self):
        whole = self.items[0]
        Card.objects.filter(pk=whole.pk).update(durability=whole.durability_max)
        self.assertEqual(post(self.c, "forge-repair", {"target": whole.pk}).status_code, 400)
        hero = Card.objects.filter(owner=self.p, kind="hero").first()
        self.assertEqual(post(self.c, "forge-repair", {"target": hero.pk}).status_code, 400)


class BurnBatchTests(RepairFlowsBase):
    def test_burns_several_and_is_all_or_nothing(self):
        t = self.wear(self.items[0], 1)
        spare = [c for c in self.items[1:] if not c.locked][:2]
        ids = S._in_decks(self.p)
        spare = [c for c in spare if c.pk not in ids]
        if len(spare) < 2:
            self.skipTest("sem duas cartas livres")
        # a 2ª queima é inválida (carta inexistente): nada acontece
        r = post(self.c, "burn-batch", {"pairs": [[t.pk, spare[0].pk], [t.pk, 99999999]]})
        self.assertEqual(r.status_code, 400)
        t.refresh_from_db()
        self.assertEqual(t.durability, 1)
        self.assertTrue(Card.objects.filter(pk=spare[0].pk).exists())
        r = post(self.c, "burn-batch", {"pairs": [[t.pk, spare[0].pk], [t.pk, spare[1].pk]]})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(Card.objects.filter(pk__in=[spare[0].pk, spare[1].pk]).exists())
        self.assertEqual(post(self.c, "burn-batch", {"pairs": []}).status_code, 400)
