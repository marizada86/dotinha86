"""A Forja exige a posse da carta (PLAN-DOTA86-022): descobrir não basta, e vender ou queimar a última cópia tira o direito."""
import json

from django.test import Client, TestCase

from . import services as S
from .models import Card
from .tests import give, make_player


def post(c, path, body):
    return c.post(f"/api/combat/{path}", data=json.dumps(body), content_type="application/json")


class ForgePossessionTests(TestCase):
    def setUp(self):
        self.p = make_player("posse", fragments=100, perks=["forge_repair"])
        cat = S.catalog()
        self.item, self.other = [i for i in sorted(cat.items) if S.forge_price(i) is not None][:2]
        self.real = give(self.p, "item", self.item)                   # a conta de teste começa sem cartas
        self.c = Client()
        self.c.force_login(self.p.user)

    def reset_day(self):
        self.p.refresh_from_db()
        self.p.forges_today = 0
        self.p.save(update_fields=["forges_today"])

    def test_owned_item_can_be_forged(self):
        self.assertIn(self.item, S.real_item_ids(self.p))
        self.assertTrue(S.forge(self.p.pk, self.item).forged)

    def test_discovery_alone_is_not_enough_after_selling_the_card(self):
        S.dismantle(self.p.pk, [self.real.pk])                         # "vender": vira Fragmentos
        self.assertTrue(self.p.discoveries.filter(item_id=self.item).exists())    # o álbum guarda a descoberta
        self.assertNotIn(self.item, S.real_item_ids(self.p))
        with self.assertRaises(S.GameError) as e:
            S.forge(self.p.pk, self.item)
        self.assertIn("coleção", str(e.exception))
        self.assertFalse(Card.objects.filter(owner=self.p, forged=True).exists())
        self.assertEqual(self.p.forges_today, 0)                       # nada foi gasto

    def test_a_forged_copy_does_not_count_as_possession(self):
        S.forge(self.p.pk, self.item)                                  # 1 cópia real + 1 forjada
        S.dismantle(self.p.pk, [self.real.pk])                         # só sobra a forjada
        self.reset_day()
        self.assertEqual(S.real_item_ids(self.p), set())
        with self.assertRaises(S.GameError):
            S.forge(self.p.pk, self.item)

    def test_burning_the_last_real_copy_removes_the_right(self):
        target = give(self.p, "item", self.other, durability=1)
        S.burn(self.p.pk, target.pk, self.real.pk)                     # a cópia real do primeiro item sai da coleção
        with self.assertRaises(S.GameError):
            S.forge(self.p.pk, self.item)
        self.assertTrue(S.forge(self.p.pk, self.other).forged)         # o outro item segue valendo

    def test_getting_the_card_again_restores_the_right(self):
        S.dismantle(self.p.pk, [self.real.pk])
        give(self.p, "item", self.item)
        self.assertTrue(S.forge(self.p.pk, self.item).forged)

    def test_forge_state_marks_owned(self):
        S.dismantle(self.p.pk, [self.real.pk])
        give(self.p, "item", self.other)
        rows = {x["item_id"]: x for x in self.c.get("/api/combat/forge").json()["items"]}
        self.assertEqual((rows[self.item]["discovered"], rows[self.item]["owned"]), (True, False))
        self.assertEqual((rows[self.other]["discovered"], rows[self.other]["owned"]), (True, True))
        r = post(self.c, "forge", {"item_id": self.item})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(post(self.c, "forge", {"item_id": self.other}).status_code, 200)

    def test_forge_repair_uses_a_held_forgeable_item_for_a_non_forgeable_target(self):
        cat = S.catalog()
        epic_item = next(i for i in sorted(cat.items) if S.forge_price(i) is None)
        target = give(self.p, "item", epic_item, "epic", durability=1)
        r = post(self.c, "forge-repair", {"target": target.pk})
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(r.json()["item"], self.item)                  # a única cópia real que a Forja aceita

    def test_forge_repair_with_no_held_forgeable_item_is_refused(self):
        cat = S.catalog()
        epic_item = next(i for i in sorted(cat.items) if S.forge_price(i) is None)
        target = give(self.p, "item", epic_item, "epic", durability=1)
        S.dismantle(self.p.pk, [self.real.pk])
        r = post(self.c, "forge-repair", {"target": target.pk})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(target.__class__.objects.get(pk=target.pk).durability, 1)

    def test_forge_repair_on_a_forged_target_without_real_items_is_refused(self):
        forged = S._new_card(self.p, "item", self.item, "common", forged=True)
        Card.objects.filter(pk=forged.pk).update(durability=1)
        Card.objects.filter(owner=self.p, forged=False).delete()      # nenhuma cópia real
        r = post(self.c, "forge-repair", {"target": forged.pk})
        self.assertEqual(r.status_code, 400)
        self.assertIn("coleção", r.json()["error"])
