import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest.mock import patch

from django.db import close_old_connections
from django.test import RequestFactory, TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature
from django.utils import timezone

from dota86 import economy as E
from dota86 import perks as P

from . import diamonds as D
from . import vip_shop as V
from . import wallet as W
from .models import Card, VipPurchase, VipSkin, WalletIntent
from . import services as S
from .services import GameError
from .test_account import CENTRAL, FakeCentral, make_player


@override_settings(VIP_SHOP_ENABLED=True, VIP_SHOP_SANDBOX=True, LOCAL=True)
class VipShopTests(TestCase):
    def setUp(self):
        self.player = make_player()
        self.client.force_login(self.player.user)
        D.record(self.player, D.Kind.CREDIT, 25, source="seed", reference=uuid.uuid4(), sandbox=True)

    def post(self, path, data):
        return self.client.post(f"/api/vip-shop/{path}", data, content_type="application/json")

    def buy(self, sku, price, key=None):
        return self.post("checkout", {"sku": sku, "price": price, "key": str(key or uuid.uuid4())})

    def test_subscription_retries_keep_old_entitlement_and_bill_once(self):
        end = timezone.now() + timedelta(days=9)
        self.player.subscriber_until = end
        self.player.save(update_fields=["subscriber_until"])
        data = self.client.get("/api/vip-shop").json()
        self.assertTrue(data["sandbox"])
        self.assertEqual([(x["days"], x["price"]) for x in data["offers"] if "days" in x],
                         [(30, 3), (90, 9), (180, 18)])
        key = uuid.uuid4()
        self.assertEqual(self.buy("dota86_vip", 3, key).status_code, 200)
        self.assertEqual(self.buy("dota86_vip", 3, key).status_code, 200)
        self.assertEqual(self.buy("dota86_vip_3m", 9, key).status_code, 400)
        self.player.refresh_from_db()
        self.assertEqual(self.player.subscriber_until, end + timedelta(days=30))
        self.assertEqual(D.summary(self.player, sandbox=True)["balance"], 22)
        self.assertEqual(D.summary(self.player)["balance"], 0)

    def test_cosmetic_lives_on_account_and_leaves_the_card_unchanged(self):
        card = Card.objects.create(owner=self.player, kind="hero", card_id="axe", rarity="rare")
        original = self.client.get("/api/collection").json()
        self.assertEqual(self.post("skin", {"sku": "axe_ember", "equipped": True}).status_code, 400)
        self.assertEqual(self.buy("axe_ember", 1).status_code, 200)
        self.assertEqual(self.buy("axe_ember", 1).status_code, 400)
        self.assertEqual(self.post("skin", {"sku": "axe_ember", "equipped": True}).json()["skins"],
                         {"hero:axe": "axe_ember"})
        self.assertEqual(self.client.get("/api/collection").json(), original)
        self.assertEqual(self.post("skin", {"sku": "axe_ember", "equipped": False}).json()["skins"], {})
        card.delete()
        self.assertTrue(VipSkin.objects.filter(player=self.player, sku="axe_ember").exists())
        self.assertEqual(D.summary(self.player, sandbox=True)["balance"], 24)

    def test_perk_preserves_fragment_route_and_rejects_duplicate(self):
        before = self.player.fragments
        sku = P.product_id("repair_all")
        self.assertEqual(self.buy(sku, 1).status_code, 200)
        self.assertEqual(self.buy(sku, 1).status_code, 400)
        self.assertEqual(self.buy(P.product_id("open_all"), 1).status_code, 400)
        self.player.refresh_from_db()
        self.assertEqual(self.player.perks, ["repair_all"])
        self.assertEqual(self.player.fragments, before)

    def test_chest_kit_unlocks_every_chest_button_once_and_keeps_what_the_account_has(self):
        kit = P.pack_product(P.CHEST_KIT)
        row = next(x for x in self.client.get("/api/vip-shop").json()["offers"] if x["sku"] == kit)
        self.assertEqual((row["price"], row["owned"], row["pack"]), (1, False, "chest_kit"))
        self.assertEqual(row["benefits"], ["Mãos extras", "Pular abertura", "Quick abrir", "Virar todas"])
        self.player.perks = ["skip_open", "dashboard"]
        self.player.save(update_fields=["perks"])
        fragments, key = self.player.fragments, uuid.uuid4()
        self.assertEqual(self.buy(kit, 1, key).status_code, 200)
        self.assertEqual(self.buy(kit, 1, key).status_code, 200)         # a mesma referência não cobra de novo
        self.assertEqual(self.buy(kit, 1).status_code, 400)               # outra referência: já tem tudo
        self.player.refresh_from_db()
        self.assertEqual(sorted(self.player.perks), ["dashboard", "flip_all", "open_all", "quick_open", "skip_open"])
        self.assertEqual(len(self.player.perks), len(set(self.player.perks)))
        self.assertEqual(self.player.fragments, fragments)
        self.assertEqual(D.summary(self.player, sandbox=True)["balance"], 24)
        self.assertTrue(set(P.PACKS[P.CHEST_KIT]) <= set(self.client.get("/api/me").json()["perks"]))
        self.assertTrue(next(x for x in self.client.get("/api/vip-shop").json()["offers"] if x["sku"] == kit)["owned"])

    def test_chest_kit_completes_a_partial_set_and_leaves_loose_perks_out_of_the_shop(self):
        kit = P.pack_product(P.CHEST_KIT)
        self.assertEqual(self.buy(P.product_id("flip_all"), 1).status_code, 400)
        self.player.perks = ["open_all", "skip_open", "quick_open"]      # tudo menos Virar todas
        self.player.save(update_fields=["perks"])
        self.assertFalse(S.pack_taken(self.player, P.CHEST_KIT))
        self.assertEqual(self.buy(kit, 1).status_code, 200)
        self.player.refresh_from_db()
        self.assertTrue(S.pack_taken(self.player, P.CHEST_KIT))
        self.assertNotIn("flip_all", [x["id"] for x in self.client.get("/api/perks").json()])
        with self.assertRaises(GameError):
            S.buy_perk(self.player.pk, "flip_all")
        with self.assertRaises(W.WalletError):
            W.check_perk(self.player, "flip_all")

    def test_chest_kit_without_balance_or_with_an_open_marizete_quote_grants_nothing(self):
        kit = P.pack_product(P.CHEST_KIT)
        hold = uuid.uuid4()
        D.record(self.player, D.Kind.RESERVE, 25, source="seed", reference=hold, sandbox=True)
        self.assertEqual(self.buy(kit, 1).status_code, 400)
        self.assertEqual(self.buy(kit, 2).status_code, 400)
        D.record(self.player, D.Kind.RELEASE, 25, source="seed", reference=hold, sandbox=True)
        WalletIntent.objects.create(player=self.player, subject="s", product=P.product_id("open_all"),
                                    state="pending_delivery", expires_at=timezone.now() + timedelta(hours=1))
        self.assertTrue(next(x for x in self.client.get("/api/vip-shop").json()["offers"]
                             if x["sku"] == kit)["legacy_pending"])
        self.assertEqual(self.buy(kit, 1).status_code, 400)
        self.player.refresh_from_db()
        self.assertEqual(self.player.perks, [])
        self.assertFalse(VipPurchase.objects.exists())
        self.assertEqual(D.summary(self.player, sandbox=True)["balance"], 25)

    def test_chest_kit_failure_rolls_back_the_diamond_charge(self):
        with patch.object(V.S, "grant_pack", side_effect=GameError("Falha de entrega.")):
            self.assertEqual(self.buy(P.pack_product(P.CHEST_KIT), 1).status_code, 400)
        self.assertEqual(D.summary(self.player, sandbox=True)["balance"], 25)
        self.assertFalse(VipPurchase.objects.exists())

    def test_checkout_rejects_changed_price_insufficient_funds_and_disabled_sandbox(self):
        self.assertEqual(self.buy("dota86_vip", 1).status_code, 400)
        D.record(self.player, D.Kind.RESERVE, 23, source="seed", reference=uuid.uuid4(), sandbox=True)
        self.assertEqual(self.buy("dota86_vip", 3).status_code, 400)
        self.assertFalse(VipPurchase.objects.exists())
        with override_settings(LOCAL=False):
            self.assertFalse(self.client.get("/api/vip-shop").json()["enabled"])
            self.assertEqual(self.buy("axe_ember", 1).status_code, 400)

    @override_settings(**{**CENTRAL, "LOCAL": True})
    def test_legacy_quote_blocks_new_checkout_until_delivered_at_original_terms(self):
        sku = "dota86_vip"
        central = FakeCentral(price=E.MARIZETE_PRODUCTS[sku]["price"])
        request = RequestFactory().post("/api/wallet/intents")
        with (
            patch.object(W, "delegated", return_value=("conta-1", "token")),
            patch.object(W, "configured_wallet", return_value=central),
        ):
            with override_settings(VIP_SHOP_ENABLED=False):
                quote = W.prepare(request, self.player, sku)["intent"]
            with self.assertRaises(W.WalletError) as caught:
                W.prepare(request, self.player, sku)
            self.assertEqual(caught.exception.code, "wallet_product_migrated")
            self.assertEqual(self.buy("dota86_vip_3m", 9).status_code, 400)
            with patch.object(W, "reconcile", return_value={}):
                self.assertEqual(W.confirm(request, self.player, quote["id"], str(uuid.uuid4()))[1], 202)
            self.assertEqual(self.buy(sku, 3).status_code, 400)
            W.reconcile(central)
        self.assertEqual(central.balance, 100 - quote["price"])
        self.player.refresh_from_db()
        initial = self.player.subscriber_until
        self.assertEqual(self.buy(sku, 3).status_code, 200)
        self.player.refresh_from_db()
        self.assertEqual(self.player.subscriber_until, initial + timedelta(days=30))

    def test_entitlement_failure_rolls_back_the_diamond_charge(self):
        sku = P.product_id("repair_all")
        with patch.object(V.S, "grant_bought_perk", side_effect=GameError("Falha de entrega.")):
            self.assertEqual(self.buy(sku, 1).status_code, 400)
        self.assertEqual(D.summary(self.player, sandbox=True)["balance"], 25)
        self.assertFalse(VipPurchase.objects.exists())


@override_settings(VIP_SHOP_ENABLED=True, VIP_SHOP_SANDBOX=True, LOCAL=True)
class VipShopConcurrencyTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_concurrent_skin_purchases_charge_only_once(self):
        player = make_player()
        D.record(player, D.Kind.CREDIT, 5, source="seed", reference=uuid.uuid4(), sandbox=True)
        ready = Barrier(2)

        def buy():
            close_old_connections()
            try:
                ready.wait(timeout=5)
                V.checkout(player, "axe_ember", uuid.uuid4(), 1)
                return True
            except GameError:
                return False
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as workers:
            self.assertEqual(sorted(workers.map(lambda _: buy(), range(2))), [False, True])
        self.assertEqual(VipPurchase.objects.filter(player=player).count(), 1)
        self.assertEqual(D.summary(player, sandbox=True)["available"], 4)
