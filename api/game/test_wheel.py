"""Roleta no servidor (SPEC-DOTA86-047, B-002): interruptor, giros, repetição do pedido e pagamento de cada prêmio."""
import json
from datetime import date, timedelta
from unittest import mock

from django.core.exceptions import ValidationError
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from dota86 import economy as E
from dota86 import wheel as W

from . import services as S
from . import wheel as WH
from .models import Card, Ledger, WheelPool, WheelState
from .tests import make_player


def player(name="roda", **kw):
    kw.setdefault("starter_chests_left", 0)
    return make_player(name, **kw)


def window():
    return W.window_index(timezone.localtime())


def forced(**out):
    return mock.patch.object(W, "spin", return_value=out)


_next = [0]


def rid():
    _next[0] += 1
    return f"pedido-{_next[0]:08d}"


@override_settings(DOTA86_WHEEL_ON=False)
class WheelOffTest(TestCase):
    def test_routes_do_not_exist_and_menu_gets_nothing(self):
        p = player()
        c = Client()
        c.force_login(p.user)
        self.assertEqual(c.get("/api/wheel").status_code, 404)
        self.assertEqual(c.post("/api/wheel/spin", "{}", content_type="application/json").status_code, 404)
        self.assertIsNone(c.get("/api/me").json()["wheel"])


@override_settings(DOTA86_WHEEL_ON=True)
class WheelSpinTest(TestCase):
    def test_five_spins_then_none_until_the_next_window(self):
        p = player()
        self.assertEqual(WH.state(p)["spins"], 5)
        with forced(prize="fragments_10", fragments=10):
            for _ in range(5):
                WH.spin(p.pk, rid())
            with self.assertRaisesMessage(S.GameError, "Sem giros"):
                WH.spin(p.pk, rid())
        p.refresh_from_db()
        self.assertEqual((p.fragments, p.wheel.spins), (50, 0))
        WheelState.objects.filter(player=p).update(window=window() - 1)
        self.assertEqual(WH.summary(p), {"spins": 5, "locked": False})

    def test_keeps_at_most_one_window(self):
        p = player()
        WheelState.objects.create(player=p, spins=3, window=window() - 1)
        self.assertEqual(WH.state(p)["spins"], 8)
        WheelState.objects.filter(player=p).update(window=window() - 40)
        self.assertEqual(WH.state(p)["spins"], 10)

    def test_repeating_the_request_pays_once(self):
        p = player()
        with forced(prize="fragments_10", fragments=10):
            first = WH.spin(p.pk, "pedido-repetido")
            second = WH.spin(p.pk, "pedido-repetido")
        self.assertEqual(first, second)
        p.refresh_from_db()
        self.assertEqual((p.fragments, p.wheel.spins), (10, 4))
        self.assertEqual(Ledger.objects.filter(player=p, action="wheel_spin").count(), 1)

    def test_bad_request_id_changes_nothing(self):
        p = player()
        for bad in (None, "", "curto", "x" * 65, "com espaço aqui", 12345678):
            with self.assertRaisesMessage(S.GameError, "Pedido de giro inválido"):
                WH.spin(p.pk, bad)
        self.assertFalse(WheelState.objects.filter(player=p).exists())

    def test_locked_until_the_starter_pack_is_open(self):
        p = player(starter_chests_left=2)
        self.assertTrue(WH.state(p)["locked"])
        self.assertEqual(WH.state(p)["spins"], 0)
        with self.assertRaisesMessage(S.GameError, "pacote inicial"):
            WH.spin(p.pk, rid())

    def test_subscriber_gets_the_same_spins_and_fragments(self):
        p = player(subscriber=True)
        self.assertEqual(WH.state(p)["spins"], W.SPINS_PER_WINDOW)
        with forced(prize="fragments_10", fragments=10):
            WH.spin(p.pk, rid())
        p.refresh_from_db()
        self.assertEqual(p.fragments, 10)

    @mock.patch.object(E, "CHEST_BONUS_RATE", 0)
    def test_two_chests_open_without_using_limits_or_pity(self):
        p = player(pity_epic=39, pity_legendary=149)
        with forced(prize="chest_2", chests=2):
            detail = WH.spin(p.pk, rid())
        p.refresh_from_db()
        self.assertEqual([len(g) for g in detail["chests"]], [E.SHOP_CHEST_CARDS] * 2)
        self.assertEqual(p.cards.count(), E.SHOP_CHEST_CARDS * 2)
        self.assertEqual((p.chests_bought, p.free_chests_claimed, p.pity_epic, p.pity_legendary, p.points),
                         (0, 0, 39, 149, 0))
        self.assertEqual(S.chests_opened(p), 0)

    @mock.patch.object(E, "CHEST_BONUS_RATE", 1)
    def test_chest_keeps_the_extra_card_of_the_shop_chest(self):
        p = player()
        with forced(prize="chest_1", chests=1):
            detail = WH.spin(p.pk, rid())
        self.assertEqual(len(detail["chests"][0]), E.SHOP_CHEST_CARDS + 1)

    def test_pack_of_a_theme(self):
        p = player()
        with forced(prize="pack_position", theme="position", position=4):
            detail = WH.spin(p.pk, rid())
        self.assertEqual((detail["theme"], detail["position"], len(detail["cards"])),
                         ("position", 4, E.THEMED_CHEST_CARDS))
        cat = S.catalog()
        for c in Card.objects.filter(pk__in=detail["cards"]):
            self.assertIn(c.kind, ("pro", "hero"))
            self.assertIn(4, [cat.pros[c.card_id].position] if c.kind == "pro" else cat.heroes[c.card_id].positions)

    def test_weekly_card_comes_from_the_week_pool_and_the_admin_can_swap_it(self):
        p = player()
        today = timezone.localdate()
        self.assertEqual(WH.weekly_pool(today), W.weekly_pool(S.catalog(), today))
        hero = sorted(S.catalog().heroes)[0]
        WheelPool.objects.create(week=W.week_start(today), cards=[["hero", hero]])
        self.assertEqual(WH.state(p)["pool"]["cards"], [{"kind": "hero", "card_id": hero}])
        with mock.patch.dict(W.PRIZES, {k: 0 for k in W.PRIZES if k != "weekly"}):
            detail = WH.spin(p.pk, rid())
        card = Card.objects.get(pk=detail["cards"][0])
        self.assertEqual((card.kind, card.card_id), ("hero", hero))
        self.assertIn(card.rarity, W.WEEKLY_RARITY_ODDS)

    def test_pool_override_is_checked(self):
        hero = sorted(S.catalog().heroes)[0]
        swap = WheelPool(week=date(2026, 12, 10), cards=[["hero", hero]])
        swap.full_clean()
        self.assertEqual(swap.week, date(2026, 12, 7))
        for bad in ([], [["hero", "nao-existe"]], [["carta", hero]], [["hero"]], "hero"):
            with self.assertRaises(ValidationError):
                WheelPool(week=date(2026, 12, 14), cards=bad).full_clean()

    def test_vip_month_adds_to_the_time_left_and_then_waits_90_days(self):
        until = timezone.now() + timedelta(days=5)
        p = player(pve_cleared=WH.AMATEUR_STAGES, subscriber_until=until)
        self.assertIn("vip", [o["id"] for o in WH.state(p)["odds"]])
        with forced(prize="vip", days=30):
            WH.spin(p.pk, rid())
        p.refresh_from_db()
        self.assertEqual(p.subscriber_until, until + timedelta(days=30))
        state = WH.state(p)
        self.assertEqual((state["vip"]["eligible"], state["vip"]["reason"]), (False, "cooldown"))
        self.assertEqual(state["vip"]["again_on"], (timezone.localdate() + timedelta(days=90)).isoformat())
        self.assertNotIn("vip", [o["id"] for o in state["odds"]])
        with forced(prize="fragments_10", fragments=10) as spin:
            WH.spin(p.pk, rid())
        self.assertFalse(spin.call_args.args[1])                  # o sorteio sai sem o Dotinha+
        WheelState.objects.filter(player=p).update(vip_won_at=timezone.now() - timedelta(days=90))
        self.assertTrue(WH.state(p)["vip"]["eligible"])

    def test_no_vip_before_closing_the_amateur_circuit(self):
        p = player(pve_cleared=WH.AMATEUR_STAGES - 1)
        state = WH.state(p)
        self.assertEqual((state["vip"]["eligible"], state["vip"]["reason"]), (False, "amateur"))
        self.assertAlmostEqual(sum(o["chance"] for o in state["odds"]), 100)

    def test_http_spin_returns_result_and_new_state(self):
        p = player()
        c = Client()
        c.force_login(p.user)
        self.assertEqual(c.get("/api/me").json()["wheel"], {"spins": 5, "locked": False})
        with forced(prize="pack_heroes", theme="heroes", position=None):
            body = c.post("/api/wheel/spin", json.dumps({"request_id": "pedido-http-1"}),
                          content_type="application/json").json()
        self.assertEqual(body["result"]["prize"], "pack_heroes")
        self.assertEqual({card["kind"] for card in body["result"]["cards"]}, {"hero"})
        self.assertNotIn("request", body["result"])
        self.assertEqual(body["state"]["spins"], 4)
        self.assertEqual(body["state"]["last"]["prize"], "pack_heroes")
        self.assertNotIn("cards", body["state"]["last"])
        self.assertEqual(c.get("/api/wheel").json()["spins"], 4)

    def test_http_retry_after_reload_keeps_prize_and_cards(self):
        p = player()
        c = Client()
        c.force_login(p.user)
        payload = {"request_id": "giro-recarregado"}
        with forced(prize="pack_heroes", theme="heroes", position=None):
            first = c.post("/api/wheel/spin", payload, content_type="application/json").json()
        reloaded = Client()
        reloaded.force_login(p.user)
        self.assertEqual(reloaded.get("/api/wheel").json()["last"]["prize"], "pack_heroes")
        with mock.patch.object(W, "spin", side_effect=AssertionError("O giro já foi pago")):
            repeated = reloaded.post("/api/wheel/spin", payload, content_type="application/json").json()
        self.assertEqual(repeated["result"], first["result"])
        self.assertEqual(repeated["state"]["spins"], 4)
        self.assertEqual(p.cards.count(), E.THEMED_CHEST_CARDS)
        self.assertEqual(Ledger.objects.filter(player=p, action="wheel_spin").count(), 1)

    def test_every_real_draw_can_be_paid(self):
        p = player(pve_cleared=WH.AMATEUR_STAGES)
        for prize in W.PRIZES:
            WheelState.objects.update_or_create(player=p, defaults={"spins": 1, "window": window(), "vip_won_at": None})
            with mock.patch.dict(W.PRIZES, {k: (1 if k == prize else 0) for k in W.PRIZES}):
                self.assertEqual(WH.spin(p.pk, rid())["prize"], prize)


@override_settings(DOTA86_WHEEL_ON=True)
class WheelSpinAllTest(TestCase):
    def test_needs_the_perk(self):
        p = player()
        with self.assertRaisesMessage(S.GameError, "Motor da roleta"):
            WH.spin_all(p.pk, rid())
        self.assertEqual(Ledger.objects.filter(player=p, action="wheel_spin").count(), 0)

    def test_spends_every_spin_once_even_if_repeated(self):
        p = player(perks=["wheel_multi"])
        key = rid()
        with forced(prize="fragments_10", fragments=10):
            first = WH.spin_all(p.pk, key)
            again = WH.spin_all(p.pk, key)
        p.refresh_from_db()
        self.assertEqual((len(first), p.fragments, p.wheel.spins), (5, 50, 0))
        self.assertEqual(again, first)
        with self.assertRaisesMessage(S.GameError, "Sem giros"):
            WH.spin_all(p.pk, rid())

    def test_at_most_one_vip_in_a_batch(self):
        p = player(perks=["wheel_multi"], pve_cleared=WH.AMATEUR_STAGES)
        with mock.patch.object(W, "spin", side_effect=lambda rng, vip, pool: {"prize": "vip", "days": 30} if vip
                               else {"prize": "fragments_10", "fragments": 10}):
            results = WH.spin_all(p.pk, rid())
        self.assertEqual([r["prize"] for r in results], ["vip"] + ["fragments_10"] * 4)

    def test_hidden_and_not_for_sale_while_the_wheel_is_off(self):
        p = player(fragments=1000)
        self.assertIn("wheel_multi", [x["id"] for x in S.perks_state(p)])
        with override_settings(DOTA86_WHEEL_ON=False):
            self.assertNotIn("wheel_multi", [x["id"] for x in S.perks_state(p)])
            with self.assertRaisesMessage(S.GameError, "inexistente"):
                S.buy_perk(p.pk, "wheel_multi")
