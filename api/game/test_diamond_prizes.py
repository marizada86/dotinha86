"""Prêmios em Diamantes (PLAN-DOTA86-073 L2): Roleta, prêmio mensal, métricas, exclusão de conta e notas."""
from datetime import date, datetime, timedelta
from unittest import mock
from uuid import uuid4

from django.test import override_settings
from django.utils import timezone

from dota86 import economy as E
from dota86 import wheel as W

from . import account_delete as AD
from . import diamond_gate as G
from . import diamonds as D
from . import metrics
from . import missions as M
from . import patch_notes as PN
from . import wheel as WH
from .models import DiamondEntry, FederatedIdentity, Ledger, VipPurchase, WheelState
from .test_missions import BRASILIA, MissionFixtures
from .test_wheel import forced, player

SHOP = {"VIP_SHOP_ENABLED": True, "VIP_SHOP_SANDBOX": False}


def vip_prize():
    return forced(prize="vip", days=W.VIP_DAYS)


@override_settings(DOTA86_WHEEL_ON=True, WHEEL_DIAMONDS=True, **SHOP)
class WheelDiamondTests(MissionFixtures):
    def test_prize_pays_diamonds_once_and_keeps_the_wait(self):
        p = player()
        with vip_prize():
            first = WH.spin(p.pk, "pedido-diamante")
            second = WH.spin(p.pk, "pedido-diamante")
        self.assertEqual(first, second)
        self.assertEqual(first["diamonds"], 3)
        p.refresh_from_db()
        self.assertIsNone(p.subscriber_until)
        self.assertEqual(D.summary(p)["balance"], 3)
        self.assertEqual(DiamondEntry.objects.get().source, "wheel")
        self.assertIsNotNone(WheelState.objects.get(player=p).vip_won_at)
        self.assertEqual(WH.state(p)["vip"]["diamonds"], 3)

    def test_odds_do_not_change(self):
        p = player()
        on = WH.state(p)["odds"]
        with self.settings(WHEEL_DIAMONDS=False):
            self.assertEqual(WH.state(p)["odds"], on)

    def test_switch_off_or_shop_off_keeps_the_month(self):
        for number, off in enumerate(({"WHEEL_DIAMONDS": False}, {"VIP_SHOP_ENABLED": False})):
            p = player(f"mes{number}")
            with self.settings(**off), vip_prize():
                detail = WH.spin(p.pk, f"pedido-mes-{number:04d}")
                self.assertIsNone(WH.state(p)["vip"]["diamonds"])
            p.refresh_from_db()
            self.assertNotIn("diamonds", detail)
            self.assertIsNotNone(p.subscriber_until)
        self.assertFalse(DiamondEntry.objects.exists())

    def test_notes_follow_the_switches(self):
        versions = lambda: {patch["version"] for patch in PN._visible(PN.load())}
        self.assertLessEqual({"2026-12-07.8", "2026-12-07.9"}, versions())
        with self.settings(WHEEL_DIAMONDS=False):
            self.assertIn("2026-12-07.8", versions())
            self.assertNotIn("2026-12-07.9", versions())
        with self.settings(VIP_SHOP_ENABLED=False):
            self.assertFalse({"2026-12-07.8", "2026-12-07.9"} & versions())


@override_settings(DOTA86_MISSIONS_START="2028-01-05")
class MonthlyDiamondTests(MissionFixtures):
    def full_february(self):
        for n in range(29):
            self.action(date(2028, 2, 1) + timedelta(days=n), "chest_free", "forge", "mission_deck_edit")

    def march(self):
        return mock.patch("django.utils.timezone.now", return_value=datetime(2028, 3, 1, 12, tzinfo=BRASILIA))

    @override_settings(**SHOP)
    def test_pays_three_diamonds_once_without_central_account(self):
        self.full_february()
        with self.march():
            before = M.state(self.p)["month"][1]
            self.assertEqual((before["status"], before["reward"], before["currency"]), ("claimable", 3, "Diamantes"))
            for _ in range(2):
                self.assertEqual(M.claim(self.p.pk, "month", "2028-02-01")["month"][1]["status"], "claimed")
        self.assertEqual(D.summary(self.p)["balance"], 3)
        self.assertEqual(Ledger.objects.get(player=self.p, action=M.MONTHLY_ACTION).detail,
                         {"period": "2028-02-01", "diamonds": 3})

    def test_old_pending_record_is_paid_once_when_the_shop_opens(self):
        FederatedIdentity.objects.create(user=self.p.user, issuer="https://central.example", subject="mensal-antigo")
        self.full_february()
        with self.march():
            self.assertEqual(M.claim(self.p.pk, "month", "2028-02-01")["month"][1]["status"], "pending_wallet")
            self.assertEqual(D.summary(self.p)["balance"], 0)
            with self.settings(**SHOP):
                self.assertEqual(M.state(self.p)["month"][1]["status"], "claimable")
                for _ in range(2):
                    self.assertEqual(M.claim(self.p.pk, "month", "2028-02-01")["month"][1]["status"], "claimed")
        self.assertEqual(D.summary(self.p)["balance"], 3)
        self.assertEqual(Ledger.objects.filter(player=self.p, action=M.MONTHLY_ACTION).count(), 1)


class MoneyRecordTests(MissionFixtures):
    def credit(self, source, sandbox=False):
        D.record(self.p, D.Kind.CREDIT, 3, source=source, reference=uuid4(), sandbox=sandbox)

    def test_only_bought_real_diamonds_keep_financial_records(self):
        self.credit("wheel")
        self.credit(M.MONTHLY_SOURCE)
        self.credit(G.GATES["marizetes"]["entry"], sandbox=True)
        self.assertFalse(AD.has_money(self.p))
        self.credit(G.GATES["marizetes"]["entry"])
        self.assertTrue(AD.has_money(self.p))
        AD.delete(self.p.pk)
        self.assertEqual(DiamondEntry.objects.filter(account__player=self.p).count(), 4)

    def test_vip_bought_with_diamonds_counts_as_paid(self):
        sku = next(iter(E.MARIZETE_PRODUCTS))
        self.p.subscriber_until = timezone.now() + timedelta(days=30)
        self.p.save(update_fields=["subscriber_until"])
        self.assertEqual(metrics.compute_state(timezone.now())["vip_active"]["paid"], 0)
        VipPurchase.objects.create(player=self.p, key=uuid4(), sku=sku, price=3, sandbox=True)
        self.assertEqual(metrics.compute_state(timezone.now())["vip_active"]["paid"], 0)
        VipPurchase.objects.create(player=self.p, key=uuid4(), sku=sku, price=3)
        self.assertEqual(metrics.compute_state(timezone.now())["vip_active"]["paid"], 1)
