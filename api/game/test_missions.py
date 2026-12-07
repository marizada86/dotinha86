from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, date, datetime, time, timedelta
from threading import Barrier
from types import SimpleNamespace
from unittest import mock
from uuid import uuid4
from zoneinfo import ZoneInfo

from django.db import close_old_connections
from django.test import TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature

from . import missions as M
from . import diamonds as D
from . import services as S
from .models import FederatedIdentity, Ledger
from .tests import full_deck_cards, make_player

BRASILIA = ZoneInfo("America/Sao_Paulo")


class MissionFixtures(TestCase):
    def setUp(self):
        self.p = make_player("missoes")
        self.client.force_login(self.p.user)

    def action(self, day, *actions):
        with mock.patch("django.utils.timezone.now", return_value=datetime.combine(day, time(21), tzinfo=BRASILIA)):
            for action in actions:
                Ledger.objects.create(player=self.p, action=action, points_after=0, fragments_after=0)


@override_settings(DOTA86_MISSIONS_START="2028-01-05")
class MissionTests(MissionFixtures):
    def test_week_uses_distinct_days_and_resgates_points_once(self):
        first_day = date(2028, 1, 10)
        for offset in range(5):
            self.action(first_day + timedelta(days=offset), "chest_free", "forge", "mission_deck_edit")
        self.action(first_day, "match_reward", "match_reward", "match_reward", "pvp_reward", "playtest_match")
        # 02:00 UTC no sábado ainda é sexta em Brasília.
        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 1, 15, 2, tzinfo=UTC)):
            self.client.force_login(self.p.user)
            state = self.client.get("/api/missions").json()
            self.assertEqual(state["day"], "2028-01-14")
            self.assertEqual(state["week"][0]["done"], 5)
            self.assertTrue(all(task["done"] for task in state["tasks"]))
            body = {"kind": "week", "period": first_day.isoformat()}
            for _ in range(2):
                response = self.client.post("/api/missions", body, content_type="application/json")
                self.assertEqual(response.status_code, 200)
                self.assertEqual(response.json()["week"][0]["status"], "claimed")
        self.p.refresh_from_db()
        self.assertEqual(self.p.points, S.E.CHEST_PRICE)
        self.assertEqual(Ledger.objects.filter(player=self.p, action=M.WEEKLY_ACTION).count(), 1)

    def test_leap_month_missing_day_transition_and_pending_credit(self):
        FederatedIdentity.objects.create(user=self.p.user, issuer="https://central.example", subject="test-month")
        for n in range(28):
            self.action(date(2028, 2, 1) + timedelta(days=n), *("match_reward",) * 3)
        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 2, 29, 20, tzinfo=BRASILIA)):
            state = M.state(self.p)
            self.assertEqual(state["month"][0]["target"], 29)
            self.assertEqual(state["month"][0]["done"], 28)
            self.assertEqual(state["month"][1]["status"], "transition")
            with self.assertRaises(S.GameError):
                M.claim(self.p.pk, "month", "2028-02-01")
        self.action(date(2028, 2, 29), *("match_reward",) * 3)
        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 3, 1, 12, tzinfo=BRASILIA)):
            for _ in range(2):
                self.assertEqual(M.claim(self.p.pk, "month", "2028-02-01")["month"][1]["status"], "pending_wallet")
        entry = Ledger.objects.get(player=self.p, action=M.MONTHLY_ACTION)
        self.assertEqual(entry.detail, {"period": "2028-02-01", "marizetes": 3})
        self.assertEqual(entry.points_delta, 0)

    def test_ranked_and_casual_matches_do_not_count_and_rename_is_not_a_build(self):
        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 4, 2, 12, tzinfo=BRASILIA)):
            self.action(date(2028, 4, 2), "pvp_reward", "playtest_match", "chest_free")
            before = M.state(self.p)
            self.assertEqual(before["matches"], 0)
            self.assertEqual([t["done"] for t in before["tasks"]], [True, False, False])
            self.assertEqual(before["month"][0]["target"], 30)
            team, slots = full_deck_cards(self.p)
            deck = S.save_deck(self.p.pk, "original", "balanced", team, slots)
            S.save_deck(self.p.pk, "renomeado", "balanced", team, slots, deck.pk)
        self.assertEqual(Ledger.objects.filter(player=self.p, action="mission_deck_edit").count(), 1)

    def test_career_repeat_keeps_reduced_reward_without_repair_after_cap(self):
        team, slots = full_deck_cards(self.p)
        deck = S.save_deck(self.p.pk, "meu deck", "balanced", team, slots)
        self.p.career_progress.update({"region": "SA", "pro_net": {"SA": 1}, "pro_net_cleared": 1})
        self.p.full_reward_matches = S.E.limits(False)["full_reward_matches"]
        self.p.day = S.timezone.localdate()
        self.p.save(update_fields=["career_progress", "full_reward_matches", "day"])
        result = SimpleNamespace(winner="A", reason="test", ended_phase="late", trace=[], log=[],
                                 replay=lambda: {}, bought={"A": {}}, throne_before_late=False)
        with (mock.patch.object(S, "play_match", return_value=result),
              mock.patch.object(S, "run_auto_repair", return_value=0) as repair,
              mock.patch.object(S, "_wear", return_value=[]) as wear):
            first = S.battle_career(self.p.pk, deck.pk, 10001)
            repair.assert_not_called()
            wear.assert_not_called()
            new_stage = S.battle_career(self.p.pk, deck.pk, 10002)
            repair.assert_called_once()
            wear.assert_called_once()
        self.assertFalse(first.rewards["full_reward"])
        self.assertTrue(first.rewards["wear_waived"])
        self.assertEqual(first.rewards["fragments"], 1)
        self.assertGreater(first.rewards["points"], 0)
        self.assertNotIn("wear_waived", new_stage.rewards)


@override_settings(DOTA86_MISSIONS_START="2028-01-01", DOTA86_MISSIONS_CYCLE_START="2028-02-07",
                   VIP_SHOP_ENABLED=True, VIP_SHOP_SANDBOX=True, LOCAL=True)
class MissionCycleTests(MissionFixtures):
    def play_week(self, start, days):
        for offset in range(days):
            self.action(start + timedelta(days=offset), "chest_paid", "forge", "mission_deck_edit")

    def test_daily_pays_each_task_once_and_resets_at_brasilia_midnight(self):
        from django.db import transaction

        open_time = datetime(2028, 2, 8, 2, tzinfo=UTC)
        with mock.patch("django.utils.timezone.now", return_value=open_time):
            S.open_chest(self.p.pk, "free")
            self.p.refresh_from_db()
            self.assertEqual(self.p.fragments, 55)
            with transaction.atomic():
                player = S._locked(self.p.pk)
                S._move(player, "forge")
                self.assertEqual(player.fragments, 110)
                S._move(player, "mission_deck_edit")
                S._move(player, "mission_deck_edit")
                self.assertEqual(player.fragments, 165)
            state = M.state(self.p)
            self.assertEqual(state["day"], "2028-02-07")
            self.assertTrue(all(task["rewarded"] for task in state["tasks"]))
        with mock.patch("django.utils.timezone.now", return_value=open_time + timedelta(hours=1)):
            S.open_chest(self.p.pk, "free")
            self.p.refresh_from_db()
            self.assertEqual(self.p.fragments, 220)
        self.assertEqual(self.p.ledger.filter(action=M.DAILY_ACTION).count(), 4)

    def test_five_six_and_seven_days_and_lost_week(self):
        first = date(2028, 2, 7)
        for offset, days in enumerate((5, 6, 7, 6)):
            self.play_week(first + timedelta(days=7 * offset), days)
        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 3, 5, 22, tzinfo=BRASILIA)):
            cycle = M.state(self.p)["cycles"][0]
            self.assertEqual([week["done"] for week in cycle["weeks"]], [5, 6, 7, 6])
            self.assertTrue(cycle["diamond_lost"])
            self.assertEqual([reward["status"] for reward in cycle["rewards"]],
                             ["claimable", "claimable", "claimable", "locked"])
            with self.assertRaises(S.GameError):
                M.claim(self.p.pk, "cycle", first.isoformat(), 4)
            self.assertEqual(D.summary(self.p, sandbox=True)["available"], 0)

    def test_complete_cycle_retries_and_spends_diamonds_and_opens_chests(self):
        first = date(2028, 2, 7)
        for offset in range(4):
            self.play_week(first + timedelta(days=7 * offset), 6)
        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 3, 6, 9, tzinfo=BRASILIA)):
            self.client.force_login(self.p.user)
            for tier in (1, 2, 3, 4, 4):
                response = self.client.post("/api/missions", {"kind": "cycle", "period": first.isoformat(),
                                                              "tier": tier}, content_type="application/json")
                self.assertEqual(response.status_code, 200, response.json())
            self.p.refresh_from_db()
            self.assertEqual((self.p.mission_chests, self.p.fragments), (6, 666))
            self.assertEqual(D.summary(self.p, sandbox=True)["available"], 3)
            purchase = self.client.post("/api/vip-shop/checkout", {"sku": "dota86_vip", "price": 3, "key": str(uuid4())},
                                        content_type="application/json")
            self.assertEqual(purchase.status_code, 200, purchase.json())
            self.assertEqual(D.summary(self.p, sandbox=True)["available"], 0)
            for count in (5, 1):
                batches = S.open_chests(self.p.pk, "mission", count)
                self.assertEqual(len(batches), count)
                self.assertTrue(all(len(cards) in (6, 7) for cards in batches))
            self.p.refresh_from_db()
            self.assertTrue(self.p.is_subscriber)
            self.assertEqual((self.p.mission_chests, self.p.chests_bought, self.p.free_chests_claimed), (0, 0, 0))
            with self.assertRaises(S.GameError):
                S.open_chest(self.p.pk, "mission")

    def test_cut_keeps_eligible_legacy_and_does_not_add_past_daily_fragments(self):
        self.play_week(date(2028, 1, 31), 5)
        for offset in range(31):
            self.action(date(2028, 1, 1) + timedelta(days=offset), "chest_paid", "forge", "mission_deck_edit")
        FederatedIdentity.objects.create(user=self.p.user, issuer="https://central.example", subject="cycle-legacy")
        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 2, 7, 0, 1, tzinfo=BRASILIA)):
            state = M.claim(self.p.pk, "week", "2028-01-31")
            self.assertEqual(state["week"][0]["status"], "claimed")
            # com a Loja VIP ligada, o prêmio mensal entra como Diamantes na hora
            self.assertEqual(M.claim(self.p.pk, "month", "2028-01-01")["month"][0]["status"], "claimed")
            self.assertEqual(D.summary(self.p, sandbox=True)["available"], 3)
            with self.assertRaises(S.GameError):
                M.claim(self.p.pk, "month", "2028-02-01")
            self.p.refresh_from_db()
            self.assertEqual((self.p.points, self.p.fragments), (60, 0))

    def test_failed_daily_credit_rolls_back_original_chest_and_retries(self):
        create = Ledger.objects.create

        def fail_daily(**fields):
            if fields.get("action") == M.DAILY_ACTION:
                raise S.GameError("Crédito indisponível")
            return create(**fields)

        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 2, 7, 12, tzinfo=BRASILIA)):
            with mock.patch.object(Ledger.objects, "create", side_effect=fail_daily):
                with self.assertRaises(S.GameError):
                    S.open_chest(self.p.pk, "free")
            self.p.refresh_from_db()
            self.assertEqual((self.p.free_chests_claimed, self.p.fragments), (0, 0))
            S.open_chest(self.p.pk, "free")
            self.p.refresh_from_db()
            self.assertEqual((self.p.free_chests_claimed, self.p.fragments), (1, 55))


@override_settings(DOTA86_MISSIONS_START="2028-01-01", DOTA86_MISSIONS_CYCLE_START="2028-02-07")
class MissionClaimConcurrencyTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_two_claims_grant_the_same_tier_once(self):
        player = make_player("concorrencia-missoes")
        first = date(2028, 2, 7)
        for offset in range(6):
            at = datetime.combine(first + timedelta(days=offset), time(12), tzinfo=BRASILIA)
            with mock.patch("django.utils.timezone.now", return_value=at):
                for action in ("chest_paid", "forge", "mission_deck_edit"):
                    Ledger.objects.create(player=player, action=action, points_after=0, fragments_after=0)
        ready = Barrier(2)

        def claim():
            close_old_connections()
            try:
                ready.wait(timeout=5)
                return M.claim(player.pk, "cycle", first.isoformat(), 1)["cycles"][0]["rewards"][0]["status"]
            finally:
                close_old_connections()

        with mock.patch("django.utils.timezone.now", return_value=datetime(2028, 2, 13, 12, tzinfo=BRASILIA)):
            with ThreadPoolExecutor(max_workers=2) as workers:
                outcomes = [workers.submit(claim) for _ in range(2)]
                self.assertEqual([result.result(timeout=10) for result in outcomes], ["claimed", "claimed"])
        player.refresh_from_db()
        self.assertEqual((player.mission_chests, player.fragments), (1, 111))
        self.assertEqual(player.ledger.filter(action=M.CYCLE_ACTION).count(), 1)
