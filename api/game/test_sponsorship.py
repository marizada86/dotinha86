"""Patrocínio no servidor (PLAN-DOTA86-064, B-002): interruptor, resgate por janela, repetição do pedido e a regra do mínimo."""
import json
from datetime import datetime
from unittest import mock

from django.test import Client, TestCase, override_settings
from django.utils import timezone

from dota86 import sponsorship as SP

from . import market
from . import services as S
from . import sponsorship as SPN
from .models import Card, Ledger, SponsorshipState
from .tests import make_player

_next = [0]


def rid():
    _next[0] += 1
    return f"resgate-{_next[0]:08d}"


def at(day, hour):
    return datetime(2026, 12, day, hour, 30)


def clock(day, hour):
    return mock.patch.object(timezone, "localtime", return_value=at(day, hour))


def give(p, kind, rarity, n=1, **kw):
    return [Card.objects.create(owner=p, kind=kind, card_id=f"{kind}-{rarity}-{i}", rarity=rarity, **kw) for i in range(n)]


def player(name="patro", **kw):
    kw.setdefault("starter_chests_left", 0)
    return make_player(name, **kw)


@override_settings(DOTA86_SPONSORSHIP_ON=False)
class SponsorshipOffTest(TestCase):
    def test_routes_do_not_exist_and_summary_is_empty(self):
        p = player()
        c = Client()
        c.force_login(p.user)
        self.assertEqual(c.get("/api/sponsorship").status_code, 404)
        self.assertEqual(c.post("/api/sponsorship/claim", "{}", content_type="application/json").status_code, 404)
        self.assertIsNone(SPN.summary(p))
        self.assertFalse(SponsorshipState.objects.exists())


@override_settings(DOTA86_SPONSORSHIP_ON=True)
class SponsorshipStateTest(TestCase):
    def test_only_teams_and_pros_count_and_each_copy_adds(self):
        p = player()
        give(p, "pro", "common", 3)
        give(p, "team", "rare")
        give(p, "hero", "legendary", 2)
        give(p, "item", "epic")
        with clock(7, 9):
            st = SPN.state(p)
        self.assertEqual(st["rate_cp"], 3 * 16 + 100)
        self.assertEqual(st["daily_cp"], SP.daily_income(148))
        self.assertEqual({(c["kind"], c["rarity"]): c["count"] for c in st["cards"]}, {("pro", "common"): 3, ("team", "rare"): 1})
        self.assertEqual(st["window_hours"], [0, 8, 14, 20])
        self.assertEqual(st["max_pending"], 2)

    def test_state_does_not_write_anything(self):
        p = player()
        give(p, "pro", "rare")
        with clock(7, 9):
            SPN.state(p)
        self.assertFalse(SponsorshipState.objects.exists())
        self.assertFalse(Ledger.objects.filter(action="sponsorship").exists())

    def test_next_window_is_the_next_start_hour(self):
        with mock.patch.object(timezone, "make_aware", side_effect=lambda d: d):
            self.assertEqual(SPN._next_window_at(at(7, 9)), "2026-12-07T14:00:00")
            self.assertEqual(SPN._next_window_at(at(7, 0)), "2026-12-07T08:00:00")
            self.assertEqual(SPN._next_window_at(at(7, 23)), "2026-12-08T00:00:00")

    def test_route_returns_the_state_for_a_logged_player(self):
        p = player()
        give(p, "team", "epic")
        c = Client()
        c.force_login(p.user)
        body = c.get("/api/sponsorship").json()
        self.assertEqual(body["rate_cp"], 280)
        self.assertEqual(c.get("/api/sponsorship").status_code, 200)

    def test_route_needs_login(self):
        self.assertIn(Client().get("/api/sponsorship").status_code, (401, 403))

    def test_playtester_sees_the_screen_but_summary_is_empty(self):
        p = player("teste", playtester=True)
        self.assertTrue(SPN.state(p)["locked"])
        self.assertIsNone(SPN.summary(p))


@override_settings(DOTA86_SPONSORSHIP_ON=True)
class SponsorshipClaimTest(TestCase):
    def test_first_claim_pays_one_window_in_points_only(self):
        p = player()
        give(p, "pro", "legendary", 10)                     # 4.300 cP/dia brutos
        with clock(7, 9):
            out = SPN.claim(p.pk, rid())
        p.refresh_from_db()
        daily = SP.daily_income(4300)
        self.assertEqual((out["windows"], out["points"]), (1, daily // 400))
        self.assertEqual(p.points, out["points"])
        self.assertEqual(p.fragments, 0)
        entry = Ledger.objects.get(player=p, action="sponsorship")
        self.assertEqual((entry.points_delta, entry.fragments_delta), (out["points"], 0))
        self.assertEqual(SponsorshipState.objects.get(player=p).rate, 4300)

    def test_same_request_returns_the_same_claim_without_paying_twice(self):
        p = player()
        give(p, "pro", "legendary", 10)
        key = rid()
        with clock(7, 9):
            first = SPN.claim(p.pk, key)
            again = SPN.claim(p.pk, key)
        p.refresh_from_db()
        self.assertEqual(first, again)
        self.assertEqual(p.points, first["points"])
        self.assertEqual(Ledger.objects.filter(player=p, action="sponsorship").count(), 1)

    def test_second_claim_in_the_same_window_is_refused(self):
        p = player()
        give(p, "pro", "legendary", 10)
        with clock(7, 9):
            SPN.claim(p.pk, rid())
            with self.assertRaisesMessage(S.GameError, "Nenhuma janela"):
                SPN.claim(p.pk, rid())
        p.refresh_from_db()
        self.assertEqual(Ledger.objects.filter(player=p, action="sponsorship").count(), 1)

    def test_a_missed_window_is_kept_but_only_one(self):
        p = player()
        give(p, "pro", "legendary", 10)
        with clock(7, 9):
            SPN.claim(p.pk, rid())
        with clock(7, 20):                                   # as janelas das 14 e das 20 caíram
            two = SPN.claim(p.pk, rid())
        self.assertEqual(two["windows"], 2)
        with clock(10, 9):                                   # dias sem entrar
            late = SPN.claim(p.pk, rid())
        self.assertEqual(late["windows"], 2)

    def test_invalid_request_id_is_refused(self):
        p = player()
        for bad in (None, "", "curto", "x" * 65, 123, "com espaço aqui!"):
            with self.assertRaisesMessage(S.GameError, "Pedido de resgate inválido"):
                SPN.claim(p.pk, bad)

    def test_playtester_does_not_claim(self):
        p = player("teste", playtester=True)
        give(p, "pro", "legendary", 10)
        with clock(7, 9), self.assertRaisesMessage(S.GameError, "não resgata"):
            SPN.claim(p.pk, rid())
        self.assertFalse(Ledger.objects.filter(action="sponsorship").exists())

    def test_account_without_team_or_pro_has_nothing_to_claim_but_the_window_is_spent(self):
        p = player()
        give(p, "hero", "legendary", 5)
        with clock(7, 9):
            out = SPN.claim(p.pk, rid())
        self.assertEqual((out["points"], out["windows"]), (0, 1))
        with clock(7, 9), self.assertRaisesMessage(S.GameError, "Nenhuma janela"):
            SPN.claim(p.pk, rid())

    def test_buying_before_the_claim_pays_nothing_extra(self):
        p = player()
        give(p, "pro", "common")
        with clock(7, 9):
            SPN.claim(p.pk, rid())                           # grava a taxa de 16 cP
        give(p, "pro", "legendary", 50)                      # compra pesada antes do resgate seguinte
        with clock(7, 15):
            st = SPN.state(p)
            out = SPN.claim(p.pk, rid())
        self.assertEqual(st["pending"]["rate_cp"], 16)       # a tela já mostra a taxa que vale
        self.assertEqual(out["rate_cp"], 16)
        with clock(7, 21):                                   # no seguinte a coleção nova já vale
            nxt = SPN.claim(p.pk, rid())
        self.assertEqual(nxt["rate_cp"], 16 + 50 * 430)

    def test_selling_or_trading_away_before_the_claim_lowers_the_pay(self):
        p = player()
        other = player("outra")
        cards = give(p, "pro", "legendary", 10)
        with clock(7, 9):
            SPN.claim(p.pk, rid())
        for card in cards[:9]:
            market.transfer(card, other)                     # a mesma linha muda de dono
        with clock(7, 15):
            out = SPN.claim(p.pk, rid())
        self.assertEqual(out["rate_cp"], 430)
        with clock(7, 15):
            self.assertEqual(SPN.state(other)["rate_cp"], 9 * 430)

    def test_listed_or_reserved_cards_still_pay_until_they_leave(self):
        p = player()
        give(p, "pro", "rare", 2, trade_listed=True, market_reserved=True)
        with clock(7, 9):
            self.assertEqual(SPN.state(p)["rate_cp"], 100)

    def test_rounding_loses_nothing_over_many_windows(self):
        p = player()
        give(p, "pro", "common", 10)                         # 160 cP/dia
        paid = 0
        for day in range(7, 7 + 20):
            for hour in SP.WINDOW_STARTS:
                with clock(day, hour):
                    paid += SPN.claim(p.pk, rid())["points"]
        p.refresh_from_db()
        self.assertEqual(paid, 20 * 160 // 100)
        self.assertEqual(p.points, paid)

    def test_claim_route_pays_and_repeats_with_the_same_key(self):
        p = player()
        give(p, "team", "legendary", 5)
        c = Client()
        c.force_login(p.user)
        key = rid()
        body = json.dumps({"request_id": key})
        first = c.post("/api/sponsorship/claim", body, content_type="application/json")
        again = c.post("/api/sponsorship/claim", body, content_type="application/json")
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.json()["result"], again.json()["result"])
        self.assertEqual(Ledger.objects.filter(player=p, action="sponsorship").count(), 1)
        refused = c.post("/api/sponsorship/claim", json.dumps({"request_id": rid()}), content_type="application/json")
        self.assertEqual(refused.status_code, 400)

    def test_summary_for_the_menu(self):
        p = player()
        give(p, "team", "legendary", 5)
        with clock(7, 9):
            before = SPN.summary(p)
            SPN.claim(p.pk, rid())
            after = SPN.summary(p)
        self.assertEqual(before["windows"], 1)
        self.assertEqual((after["windows"], after["points"]), (0, 0))


@override_settings(DOTA86_SPONSORSHIP_ON=True)
class SponsorshipMenuTest(TestCase):
    def test_me_carries_the_summary_and_the_rates_for_the_card_badge(self):
        p = player()
        give(p, "team", "legendary", 5)
        c = Client()
        c.force_login(p.user)
        body = c.get("/api/me").json()["sponsorship"]
        self.assertEqual(set(body), {"windows", "points", "daily_cp", "rates"})
        self.assertEqual(body["rates"]["pro"]["common"], 16)
        self.assertEqual(body["rates"]["team"]["legendary"], 860)

    @override_settings(DOTA86_SPONSORSHIP_ON=False)
    def test_me_has_nothing_when_off(self):
        p = player("desligado")
        c = Client()
        c.force_login(p.user)
        self.assertIsNone(c.get("/api/me").json()["sponsorship"])


# PLAN-DOTA86-064 B-005: tarefa do Guia e nota de patch só existem com o Patrocínio ligado.
class SponsorshipGuideAndPatchTest(TestCase):
    def setUp(self):                                  # a tarefa do combate novo é de outra chave: aqui ela fica sempre à vista
        from unittest import mock

        from dota86 import rules as R
        patcher = mock.patch.object(R, "COMBAT_V2", True)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _guide(self, p):
        from . import guide as G
        return G.progress(p)

    @override_settings(DOTA86_SPONSORSHIP_ON=False)
    def test_off_hides_the_task_and_keeps_the_old_count(self):
        from . import guide as G
        p = player("guia_off")
        g = self._guide(p)
        self.assertEqual(g["hidden"], ["sponsorship"])
        self.assertEqual(g["count"]["total"], len(G.TASK_IDS) - 1)
        self.assertEqual(sum(c["total"] for c in g["chapters"]), len(G.TASK_IDS) - 1)
        self.assertNotEqual(g["next"], "sponsorship")

    @override_settings(DOTA86_SPONSORSHIP_ON=True)
    def test_on_shows_the_task_and_it_is_done_by_claiming(self):
        from . import guide as G
        p = player("guia_on")
        give(p, "team", "legendary", 2)
        g = self._guide(p)
        self.assertEqual(g["hidden"], [])
        self.assertEqual(g["count"]["total"], len(G.TASK_IDS))
        self.assertFalse(g["done"]["sponsorship"])
        with clock(7, 9):
            SPN.claim(p.id, "guia-claim-0001")
        self.assertTrue(self._guide(p)["done"]["sponsorship"])

    @override_settings(DOTA86_SPONSORSHIP_ON=True)
    def test_playtester_never_sees_the_task(self):
        p = player("guia_pt")
        p.playtester = True
        p.save(update_fields=["playtester"])
        self.assertEqual(self._guide(p)["hidden"], ["sponsorship"])

    def test_metrics_map_keeps_the_17_tasks(self):
        from . import guide as G
        self.assertNotIn("sponsorship", G.done_batch([player("guia_m")]))

    def _notes(self, p):
        c = Client()
        c.force_login(p.user)
        return c.get("/api/patch-notes").json()

    @override_settings(DOTA86_SPONSORSHIP_ON=False)
    def test_patch_note_hidden_when_off(self):
        st = self._notes(player("nota_off"))
        self.assertNotIn("Patrocínio", [x["title"] for x in st["patches"]])
        self.assertNotEqual(st["latest"], "2026-12-07.1")

    @override_settings(DOTA86_SPONSORSHIP_ON=True)
    def test_patch_note_shown_when_on(self):
        st = self._notes(player("nota_on"))
        self.assertIn(("2026-12-07.1", "Patrocínio"), [(x["version"], x["title"]) for x in st["patches"]])
        self.assertTrue(st["unseen"])

