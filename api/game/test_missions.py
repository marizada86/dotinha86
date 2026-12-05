from datetime import UTC, date, datetime, time, timedelta
from types import SimpleNamespace
from unittest import mock
from zoneinfo import ZoneInfo

from django.test import TestCase, override_settings

from . import missions as M
from . import services as S
from .models import FederatedIdentity, Ledger
from .tests import full_deck_cards, make_player

BRASILIA = ZoneInfo("America/Sao_Paulo")


@override_settings(DOTA86_MISSIONS_START="2028-01-05")
class MissionTests(TestCase):
    def setUp(self):
        self.p = make_player("missoes")
        self.client.force_login(self.p.user)

    def action(self, day, *actions):
        with mock.patch("django.utils.timezone.now", return_value=datetime.combine(day, time(21), tzinfo=BRASILIA)):
            for action in actions:
                Ledger.objects.create(player=self.p, action=action, points_after=0, fragments_after=0)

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
        self.p.career_progress["pro_net_cleared"] = 1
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
