"""Valores das métricas agregadas (Lote B): cada grupo do catálogo contra dados montados à mão."""
import json
import uuid
from datetime import date, datetime, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone

from . import guide as G
from . import metrics as M
from . import services as S
from .models import (Achievement, Card, CharacterRequest, DailyActivity, Deck, DefenseDeck, Ledger, Match, Player,
                     PlaytestBatch, Rating, RequestVote, StateSnapshot, WalletIntent)

D = date(2026, 11, 20)
TZ = timezone.get_current_timezone()
_n = 0


def at(h=12, m=0, day=D):
    return timezone.make_aware(datetime(day.year, day.month, day.day, h, m), TZ)


def player(created=None, **fields) -> Player:
    global _n
    _n += 1
    p = S.ensure_player(get_user_model().objects.create(username=f"u{_n}"))
    for k, v in fields.items():
        setattr(p, k, v)
    if fields:
        p.save()
    if created:
        Player.objects.filter(pk=p.pk).update(created=created)
    return p


def match(p, when, mode="pve", won=True, casual=False, stage=1, reason="throne", phase="late") -> Match:
    m = Match.objects.create(owner=p, mode=mode, stage=stage if mode == "pve" else None, opponent="bot", seed=1,
                             won=won, reason=reason, ended_phase=phase, casual=casual)
    Match.objects.filter(pk=m.pk).update(created=when)
    return m


def ledger(p, when, action, points=0, fragments=0, **detail) -> Ledger:
    row = Ledger.objects.create(player=p, action=action, points_delta=points, fragments_delta=fragments,
                                points_after=0, fragments_after=0, detail=detail)
    Ledger.objects.filter(pk=row.pk).update(created=when)
    return row


def activity(p, day, actions=1, sessions=1, active=0, first=None, last=None) -> DailyActivity:
    return DailyActivity.objects.create(player=p, day=day, actions=actions, sessions=sessions, active_seconds=active,
                                        first_at=first or at(10, day=day), last_at=last or at(11, day=day))


class SuppressTests(TestCase):
    def test_one_to_four_becomes_null_and_is_listed(self):
        self.assertEqual(M.suppress({"a": 0, "b": 1, "c": 4, "d": 5, "e": 30}),
                         {"a": 0, "b": None, "c": None, "d": 5, "e": 30, "_suppressed": ["b", "c"]})

    def test_nothing_to_hide_adds_no_marker(self):
        self.assertEqual(M.suppress({"a": 0, "b": 9}), {"a": 0, "b": 9})


class Layer0Tests(TestCase):
    def test_dau_without_daily_activity_uses_matches_and_ledger(self):
        a, b, c, e, f, g = (player() for _ in range(6))
        tester = player(playtester=True)
        match(a, at(10))
        ledger(b, at(11), "chest_free")
        ledger(c, at(9), "starter_pack")                    # conta nova não é ação de jogador
        ledger(c, at(9), "vip_trial")
        match(e, at(10), casual=True)                        # partida de teste
        match(f, at(10, day=D - timedelta(days=1)))          # só no dia anterior
        ledger(g, at(10), "marizetes_delivery")
        match(tester, at(10), casual=True)
        match(tester, at(10))
        out = M.layer0(D, None)
        self.assertEqual((out["dau"], out["wau"], out["mau"]), (2, 3, 3))
        self.assertIsNone(out["sessions"])
        self.assertIsNone(out["session_minutes_p50"])
        self.assertIsNone(out["errors"])

    def test_new_accounts_skip_playtesters(self):
        player(created=at(9))
        player(created=at(23, 59))
        player(created=at(0, 0, day=D + timedelta(days=1)))
        player(created=at(8), playtester=True)
        self.assertEqual(M.layer0(D, None)["new_accounts"], 2)

    def test_daily_activity_drives_dau_sessions_and_minutes(self):
        p1, p2, p3, old = player(), player(), player(playtester=True), player()
        activity(p1, D, actions=3, sessions=2, active=600)
        activity(p2, D, actions=0, sessions=1, active=120)     # só olhou: não é DAU, mas é sessão
        activity(p3, D, actions=5)
        match(old, at(10, day=D - timedelta(days=2)))           # antes da DailyActivity: cai na definição antiga
        first = M.first_activity_day()
        self.assertEqual(first, D)
        out = M.layer0(D, first)
        self.assertEqual(out["dau"], 1)
        self.assertEqual(out["wau"], 2)                         # p1 + o jogador anterior à DailyActivity
        self.assertEqual(out["sessions"], 3)
        self.assertEqual(out["session_minutes_p50"], 3.5)       # medianas de 5,0 e 2,0 minutos
        before = M.layer0(D - timedelta(days=1), first)
        self.assertIsNone(before["sessions"])

    def test_day_with_activity_support_but_no_rows_is_zero_not_null(self):
        p = player()
        activity(p, D)
        out = M.layer0(D + timedelta(days=1), M.first_activity_day())
        self.assertEqual((out["dau"], out["sessions"]), (0, 0))
        self.assertIsNone(out["session_minutes_p50"])


class FunnelTests(TestCase):
    def test_cohort_steps_and_times(self):
        u1, u2, u3 = (player(created=at(10)) for _ in range(3))
        tester = player(created=at(10), playtester=True)
        player(created=at(10, day=D - timedelta(days=1)))
        for u in (u1, u2):
            ledger(u, at(10, 5), "chest_starter")
        ledger(tester, at(10, 5), "chest_starter")
        Deck.objects.create(owner=u1, name="d")
        match(u1, at(10, 30))                                   # 1ª vitória 30 min depois de criar a conta
        match(u1, at(10, 40), mode="pvp")
        ledger(u1, at(10, 50), "vip_trial")
        match(u2, at(10, 20), won=False)                        # jogou mas não venceu
        match(u2, at(10, 25), casual=True)                      # partida de teste não conta
        activity(u1, D, first=at(10), last=at(11), active=1200)
        out = M.funnel(D, M.first_activity_day())
        self.assertEqual(out["funnel"], {"cohort": 3, "starter_opened": 2, "deck_saved": 1, "first_battle": 2,
                                         "first_pve_win": 1, "amateur_closed": 1, "arena_first_match": 1})
        self.assertEqual(out["time_to_first_pve_win_p50"], 30.0)
        self.assertEqual(out["time_to_first_pve_win_active_p50"], 10.0)    # metade das 20 min ativas do dia
        self.assertIsNotNone(u3)

    def test_empty_cohort_is_zero_with_null_times(self):
        out = M.funnel(D, None)
        self.assertEqual(set(out["funnel"].values()), {0})
        self.assertIsNone(out["time_to_first_pve_win_p50"])
        self.assertIsNone(out["time_to_first_pve_win_active_p50"])

    def test_active_time_needs_daily_activity_since_the_account_was_created(self):
        u = player(created=at(10, day=D - timedelta(days=3)))
        match(u, at(10, 30, day=D - timedelta(days=3)))
        activity(player(), D)                                   # a DailyActivity só começa em D
        out = M.funnel(D - timedelta(days=3), M.first_activity_day())
        self.assertEqual(out["funnel"]["first_pve_win"], 1)
        self.assertIsNone(out["time_to_first_pve_win_active_p50"])


class CombatTests(TestCase):
    def test_matches_rates_stages_reasons_and_phases(self):
        p, tester = player(), player(playtester=True)
        for _ in range(5):
            match(p, at(10), stage=1)
        match(p, at(10), stage=1, won=False)
        match(p, at(10), stage=2)
        match(p, at(10), stage=2, reason="pw")
        match(p, at(10), stage=2, reason="weird")                # fora do enum → other
        for _ in range(2):
            match(p, at(10), mode="pvp", reason="bar", phase="mid")
        match(p, at(10), casual=True, stage=3)                   # teste fica de fora
        match(tester, at(10), stage=3)
        match(p, at(10, day=D + timedelta(days=1)), stage=3)     # outro dia
        out = M.combat(D)
        self.assertEqual(out["matches"], {"pve": 9, "pvp": 2})
        self.assertEqual(out["pve_win_rate"], round(8 / 9, 4))
        self.assertEqual(out["pve_stage_matches"]["1"], 6)
        self.assertIsNone(out["pve_stage_matches"]["2"])         # 3 partidas → suprimido
        self.assertEqual(out["pve_stage_matches"]["3"], 0)       # zero continua zero
        self.assertEqual(out["pve_stage_matches"]["_suppressed"], ["2"])
        self.assertEqual(out["pve_stage_wins"]["1"], 5)
        self.assertEqual(len([k for k in out["pve_stage_matches"] if k != "_suppressed"]), 25)   # uma chave por etapa da Carreira
        self.assertEqual(out["matches_reason"], {"throne": 7, "bar": None, "pw": None, "tie_default": 0, "other": None,
                                                 "_suppressed": ["bar", "pw", "other"]})
        self.assertEqual(out["matches_ended_phase"], {"early": 0, "mid": None, "late": 9, "_suppressed": ["mid"]})

    def test_no_matches_means_null_rate(self):
        out = M.combat(D)
        self.assertEqual(out["matches"], {"pve": 0, "pvp": 0})
        self.assertIsNone(out["pve_win_rate"])


@override_settings(WALLET_ENABLED=False)
class EconomyTests(TestCase):
    def setUp(self):
        self.p, self.tester = player(), player(playtester=True)

    def test_ledger_sums_counts_and_exclusions(self):
        p = self.p
        for _ in range(5):
            ledger(p, at(9), "chest_starter")
        ledger(p, at(9), "chest_paid", points=-100)
        ledger(p, at(9), "match_reward", points=30, fragments=4)
        ledger(p, at(9), "repair", fragments=-20)
        ledger(p, at(9), "auto_repair", fragments=-5)
        ledger(p, at(9), "fuse", fragments=-10)
        ledger(p, at(9), "fuse_batch", fragments=-30, pairs=["a:common>rare", "b:common>rare", "c:common>rare"])
        ledger(p, at(9), "forge")
        ledger(p, at(9), "playtest_match", points=99)
        ledger(p, at(9), "marizetes_delivery", points=500)
        ledger(self.tester, at(9), "chest_paid", points=-100)
        ledger(p, at(9, day=D + timedelta(days=1)), "chest_paid", points=-100)
        out = M.economy(D)
        self.assertEqual((out["points_created"], out["points_spent"]), (30, 100))
        self.assertEqual((out["fragments_created"], out["fragments_spent"]), (4, 65))
        self.assertEqual(out["economy_by_action_points"], {"chest_paid": -100, "match_reward": 30})
        self.assertEqual(out["economy_by_action_fragments"],
                         {"match_reward": 4, "repair": -20, "auto_repair": -5, "fuse": -10, "fuse_batch": -30})
        self.assertEqual(out["chests_opened"], {"starter": 5, "paid": 1})
        self.assertEqual((out["forges"], out["fusions"], out["repairs"]), (1, 4, 2))
        self.assertEqual(out["ledger_actions"]["chest_starter"], 5)
        self.assertIsNone(out["ledger_actions"]["forge"])        # 1 ação → suprimido
        self.assertNotIn("playtest_match", out["ledger_actions"])
        self.assertNotIn("marizetes_delivery", out["ledger_actions"])

    def test_wallet_is_null_while_disabled_and_counted_when_enabled(self):
        for state in ("delivered", "void", "registered"):
            wi = WalletIntent.objects.create(player=self.p, subject="s", product="dota86_vip", fingerprint=uuid.uuid4().hex,
                                             expires_at=at(23), state=state)
            WalletIntent.objects.filter(pk=wi.pk).update(created=at(10))
        for state, quantity in (("delivered", 7), ("delivered", 2), ("compensated", 5), ("registered", 4)):
            wi = WalletIntent.objects.create(player=self.p, subject="s", product="dota86_diamonds", quantity=quantity,
                                             fingerprint=uuid.uuid4().hex, expires_at=at(23), state=state)
            WalletIntent.objects.filter(pk=wi.pk).update(created=at(10))
        self.assertEqual(M.economy(D)["wallet"], dict.fromkeys(M.WALLET_KEYS))
        with override_settings(WALLET_ENABLED=True):
            self.assertEqual(M.economy(D)["wallet"], {
                "intents": 3, "delivered": 1, "void": 1, "conversion_intents": 4, "conversion_delivered": 2,
                "conversion_void": 1, "conversion_diamonds": 9})


class CommunityTests(TestCase):
    def test_requests_votes_achievements_and_playtest(self):
        p, tester = player(), player(playtester=True)
        r1 = CharacterRequest.objects.create(kind="pro", name="A", norm_key="a", requester=p, status="approved",
                                             decided_at=at(6))
        r2 = CharacterRequest.objects.create(kind="hero", name="B", norm_key="b", requester=p, status="approved",
                                             decided_at=at(2))
        CharacterRequest.objects.create(kind="item", name="C", norm_key="c", requester=tester)
        CharacterRequest.objects.filter(pk=r1.pk).update(created=at(12, day=D - timedelta(days=1)))
        CharacterRequest.objects.filter(pk=r2.pk).update(created=at(0))
        for pl in (p, tester):
            v = RequestVote.objects.create(request=r1, player=pl)
            RequestVote.objects.filter(pk=v.pk).update(created=at(8))
        a = Achievement.objects.create(player=p, achievement_id="x")
        Achievement.objects.create(player=tester, achievement_id="y")
        Achievement.objects.filter(player=p).update(unlocked_at=at(9))
        Achievement.objects.filter(player=tester).update(unlocked_at=at(9))
        b = PlaytestBatch.objects.create(owner=tester, a={}, b={}, a_name="a", b_name="b", n=1, seed0=1)
        PlaytestBatch.objects.filter(pk=b.pk).update(created=at(9))
        match(tester, at(9), casual=True)
        match(tester, at(9), casual=True)
        out = M.community(D)
        self.assertEqual(out["char_requests_new"], 1)            # r2 nasceu em D; r1 em D-1; a do playtester fora
        self.assertEqual(out["char_request_votes"], 1)
        self.assertEqual(out["char_requests_decided"], 2)
        self.assertEqual(out["char_request_decision_hours_p50"], 10.0)    # 18 h e 2 h
        self.assertEqual(out["achievements_unlocked"], 1)
        self.assertEqual(M.playtest(D), {"playtest_batches": 1, "playtest_matches": 2})
        self.assertIsNotNone(a)


class StateTests(TestCase):
    def test_collection_deck_rating_and_vip_state(self):
        p, tester = player(), player(playtester=True)
        heroes, items = S._pool("hero"), S._pool("item_complete")
        for rarity, n in (("common", 6), ("rare", 5), ("epic", 1), ("legendary", 0)):
            for i in range(n):
                Card.objects.create(owner=p, kind="hero", card_id=heroes[i], rarity=rarity)
        Card.objects.create(owner=p, kind="item", card_id=items[0], rarity="rare", durability=2, durability_max=4)
        Card.objects.create(owner=p, kind="item", card_id=items[1], rarity="rare", durability=4, durability_max=4)
        Card.objects.create(owner=tester, kind="item", card_id=items[2], rarity="epic", durability=1, durability_max=9)
        q = player()
        Deck.objects.create(owner=p, name="a", tactic="balanced")
        Deck.objects.create(owner=p, name="b", tactic="balanced")
        Deck.objects.create(owner=q, name="c", tactic="inventada")
        Deck.objects.create(owner=tester, name="t", tactic="gank_mid")
        DefenseDeck.objects.create(player=p, snapshot={}, snapshot_hash="x", index=1.0)
        for rating in (899.99, 900, 1099.5, 1100, 1200):
            for _ in range(5):
                Rating.objects.create(player=player(), rating=rating, defense_wins=2, defense_losses=1)
        Rating.objects.create(player=tester, rating=2000, defense_wins=100)
        now = at(15)
        admin = player(subscriber=True)
        paid = player(subscriber_until=now + timedelta(days=3))
        trial = player(subscriber_until=now + timedelta(days=1))
        player(subscriber_until=now - timedelta(days=1))            # vencido
        player(playtester=True, subscriber=True)
        WalletIntent.objects.create(player=paid, subject="s", product="dota86_vip", fingerprint="f", expires_at=at(23),
                                    state="delivered")
        st = M.compute_state(now)
        self.assertEqual(st["cards_by_rarity"], {"common": 6, "rare": 5 + 2, "epic": None, "legendary": 0,
                                                 "_suppressed": ["epic"]})
        self.assertEqual(st["durability_ratio_avg"], 0.75)
        self.assertEqual(st["players_with_deck"], 2)
        self.assertEqual(st["decks_by_tactic"], {"balanced": None, "early_push": 0, "farm_late": 0, "gank_mid": 0,
                                                 "other": None, "_suppressed": ["balanced", "other"]})
        self.assertEqual(st["defense_decks"], 1)
        self.assertEqual(st["rating_buckets"], {"lt900": 5, "900_999": 5, "1000_1099": 5, "1100_1199": 5, "gte1200": 5})
        self.assertEqual((st["pvp_defense_wins"], st["pvp_defense_losses"]), (50, 25))
        self.assertEqual(st["vip_active"], {"paid": 1, "trial": 1, "admin": 1})
        self.assertEqual(st["playtester_players"], 2)
        self.assertEqual(set(st), set(M.STATE_KEYS))
        self.assertIsNotNone((admin, trial))


class SnapshotTests(TestCase):
    NOW = at(10, day=date(2026, 12, 2))

    def test_closed_day_is_frozen_on_first_request(self):
        p = player()
        Deck.objects.create(owner=p, name="a")
        day = date(2026, 12, 1)
        first = M.state_for(day, self.NOW)
        self.assertEqual(first["players_with_deck"], 1)
        self.assertEqual(StateSnapshot.objects.filter(day=day).count(), 1)
        Deck.objects.create(owner=player(), name="b")                  # o estado mudou depois
        later = M.state_for(day, self.NOW + timedelta(hours=5))
        self.assertEqual(later["players_with_deck"], 1)
        self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(later, sort_keys=True))
        self.assertEqual(StateSnapshot.objects.filter(day=day).count(), 1)

    def test_today_is_live_and_never_stored(self):
        Deck.objects.create(owner=player(), name="a")
        self.assertEqual(M.state_for(date(2026, 12, 2), self.NOW)["players_with_deck"], 1)
        Deck.objects.create(owner=player(), name="b")
        self.assertEqual(M.state_for(date(2026, 12, 2), self.NOW)["players_with_deck"], 2)
        self.assertFalse(StateSnapshot.objects.exists())

    def test_day_past_the_window_without_snapshot_is_null(self):
        st = M.state_for(date(2026, 11, 29), self.NOW)
        self.assertEqual(set(st), set(M.STATE_KEYS))
        self.assertEqual(set(st.values()), {None})
        self.assertFalse(StateSnapshot.objects.exists())

    def test_existing_snapshot_is_used_even_after_the_window(self):
        StateSnapshot.objects.create(day=date(2026, 11, 29), data={"players_with_deck": 7})
        st = M.state_for(date(2026, 11, 29), self.NOW)
        self.assertEqual(st["players_with_deck"], 7)
        self.assertIsNone(st["defense_decks"])


class GuideBatchTests(TestCase):
    def test_card_outside_the_catalog_does_not_break_the_batch(self):
        p = player()
        Card.objects.create(owner=p, kind="hero", card_id="heroi-que-saiu-do-catalogo", rarity="common")
        with self.assertLogs("game.guide", level="WARNING"):
            self.assertEqual(set(G.done_batch([p, player()])), set(G.CORE_TASK_IDS))

    def test_batch_matches_progress_and_never_writes(self):
        players = [player() for _ in range(4)]
        p = players[1]
        Card.objects.create(owner=p, kind="hero", card_id=S._pool("hero")[0], rarity="common")
        p.starter_chests_left = 0
        p.guide = {"seen": ["know-cards", "economy"]}
        p.save()
        Deck.objects.create(owner=p, name="d")
        ledger(p, at(9), "forge")
        ledger(p, at(9), "chest_free")
        ledger(players[2], at(9), "repair")
        before = Achievement.objects.count()
        batch = G.done_batch(players)
        self.assertEqual(Achievement.objects.count(), before)        # só leitura
        for q in players:                                            # progress avalia e grava; depois bate com o lote
            G.progress(q)
        expected = dict.fromkeys(G.CORE_TASK_IDS, 0)
        for q in players:
            for t, v in G.progress(q)["done"].items():
                if t in expected:
                    expected[t] += bool(v)
        self.assertEqual(G.done_batch(players), expected)
        self.assertEqual(set(batch), set(G.CORE_TASK_IDS))
        self.assertEqual(len(G.CORE_TASK_IDS), 17)
        self.assertEqual(batch["forge"], 1)
        self.assertEqual(batch["know-cards"], 1)
