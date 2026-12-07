"""Validação da progressão nova da carreira (PLAN-DOTA86-056 B-003)."""

import copy
import json
from importlib import import_module
from types import SimpleNamespace
from unittest import mock

from django.apps import apps
from django.test import Client, TestCase

from . import services as S
from .models import Ledger, Player
from .tests import full_deck_cards, make_player


class ProNetOnboardingTests(TestCase):
    def setUp(self):
        self.player = make_player("pro-net-iniciante")
        self.client.force_login(self.player.user)

    def prepare(self, stage):
        response = self.client.get(f"/api/pve/pronet/{stage}")
        self.assertEqual(response.status_code, 200, response.content)
        return response.json()

    def post(self, path, payload):
        return self.client.post(f"/api/{path}", json.dumps(payload), content_type="application/json")

    def test_account_without_cards_can_edit_preview_and_battle(self):
        locks = self.client.get("/api/me").json()["locks"]
        self.assertIsNone(locks["pve"])
        self.assertIsNotNone(locks["pvp"])
        training = self.prepare(10001)
        draft = training["deck"]
        self.assertTrue(all(s["pro"] < 0 and s["hero"] < 0 for s in draft["slots"]))
        used_pros = {s["pro"] for s in draft["slots"]}
        draft["slots"][0]["pro"] = next(c["id"] for c in training["loans"]
                                        if c["kind"] == "pro" and c["id"] not in used_pros)
        preview = self.post("pve/pronet/10001", draft)
        self.assertEqual(preview.status_code, 200, preview.content)
        self.assertTrue(preview.json()["completo"])
        self.assertEqual(self.post("decks", draft).status_code, 400)
        self.assertEqual(self.post("pve/battle", {"stage": 10041, "draft": draft}).status_code, 400)
        response = self.post("pve/battle", {"stage": 10001, "draft": draft})
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()["mode"], "career")
        self.assertEqual(response.json()["rewards"]["pro_xp"], 0)
        self.assertFalse(self.player.cards.exists())
        self.assertFalse(self.player.decks.exists())
        self.assertIsNone(self.player.matches.get().deck_id)

    def test_mixed_deck_pays_owned_pro_and_graduation_is_once(self):
        self.player.career_progress["pro_net_cleared"] = 39
        self.player.save(update_fields=["career_progress"])
        pro = next(iter(S.catalog().bot_pros().values()))
        owned = S._new_card(self.player, "pro", pro.id, "rare")   # Comum não ganha XP (PLAN-066)
        draft = self.prepare(10040)["deck"]
        self.assertIn(owned.pk, [slot["pro"] for slot in draft["slots"]])
        result = SimpleNamespace(winner="A", reason="test_win", ended_phase="late", log=[], trace=[],
                                 replay=lambda: {}, bought={"A": {}}, throne_before_late=False)
        with mock.patch.object(S, "play_match", return_value=result):
            response = self.post("pve/battle", {"stage": 10040, "draft": draft})
        self.assertEqual(response.status_code, 200, response.content)
        deck = self.player.decks.get()
        self.assertEqual(response.json()["rewards"]["pronet_starter"], deck.pk)
        self.assertTrue(all(slot["pro"] > 0 and slot["hero"] > 0 and slot["starting"] for slot in deck.slots))
        self.assertEqual(self.player.starter_chests_left, S.E.STARTER_CHESTS)
        owned.refresh_from_db()
        self.assertGreater(owned.xp, 0)
        self.assertEqual(self.client.get("/api/pve/pronet/10040").status_code, 400)
        self.assertEqual(self.post("pve/battle", {"stage": 10040, "draft": draft}).status_code, 400)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="pronet_graduation").count(), 1)
        self.assertIsNotNone(self.client.get("/api/me").json()["locks"]["pvp"])


class CareerProgressionTests(TestCase):
    CIRCUITS = ["pro_net", "amateur", "WEU", "EEU", "CN", "SEA", "SA", "NA", "EU", "TI2026", "EWC2026"]

    def setUp(self):
        self.player = make_player("carreira")
        team_card, slots = full_deck_cards(self.player)
        self.deck = S.save_deck(self.player.pk, "carreira", "balanced", team_card, slots)

    def win(self, stage):
        result = SimpleNamespace(winner="A", reason="test_win", ended_phase="throne", log=[], trace=[],
                                 replay=lambda: {})
        with (mock.patch.object(S, "play_match", return_value=result),
              mock.patch.object(S, "_payout", return_value={"vip": False}),
              mock.patch.object(S, "_wear", return_value=[]),
              mock.patch.object(S, "_apply_payout", return_value={"points": 0, "fragments": 0,
                                                                    "pro_xp": 0, "worn_cards": []})):
            return S.battle_pve(self.player.pk, self.deck.pk, stage)

    def open_tracks(self):
        state = dict(self.player.career_progress or {})
        state.update({"pro_net_cleared": 40, "tracks_unlocked": True,
                      "tracks": {track["id"]: 0 for track in S.pve.career_manifest()["tracks"]}})
        self.player.career_progress = state
        self.player.save(update_fields=["career_progress"])

    def test_pronet_precedes_amateur_and_amateur_bots_have_team_cards(self):
        data = S.career_circuits(self.player)
        self.assertEqual([c["id"] for c in data["circuits"]], self.CIRCUITS)
        self.assertEqual(len(data["circuits"][0]["stages"]), 40)
        amateur = data["circuits"][1]
        self.assertTrue(amateur["locked"])
        self.assertTrue(amateur["team_card"])
        self.assertEqual(len(amateur["stages"]), 5)
        self.assertTrue(all(stage["team"] for stage in amateur["stages"]))
        client = Client()
        client.force_login(self.player.user)
        response = client.get("/api/pve/circuits")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([c["id"] for c in response.json()["circuits"]], self.CIRCUITS)

    def test_north_america_opens_both_international_events(self):
        self.open_tracks()
        with self.assertRaisesMessage(S.GameError, "Conclua uma das trilhas anteriores"):
            S.battle_pve(self.player.pk, self.deck.pk, 11701)
        circuits = {c["id"]: c for c in S.career_circuits(self.player)["circuits"]}
        self.assertEqual([s["team"] for s in circuits["NA"]["stages"]],
                         ["GamerLegion", "GG Boom", "The Bug", "4 Anchors and Ilmeria"])
        for number in range(11501, 11505):
            self.assertTrue(self.win(number).won)
        self.player.refresh_from_db()
        circuits = {c["id"]: c for c in S.career_circuits(self.player)["circuits"]}
        self.assertTrue(circuits["NA"]["cleared"])
        self.assertTrue(circuits["EU"]["locked"])
        self.assertEqual(len(circuits["TI2026"]["stages"]), 16)
        self.assertEqual(len(circuits["EWC2026"]["stages"]), 24)
        self.assertEqual(circuits["TI2026"]["stages"][0]["status"], "next")
        self.assertEqual(circuits["EWC2026"]["stages"][0]["status"], "next")
        self.assertTrue(self.win(11701).won)
        self.player.refresh_from_db()
        self.assertEqual(self.player.career_progress["tracks"]["TI2026"], 1)
        self.assertEqual(self.player.career_progress["tracks"].get("EWC2026", 0), 0)

    def test_month_specific_rosters_keep_alias_and_replacement(self):
        qualifier = S._career_stage(11401)
        final = next(S._career_stage(n) for n in range(11701, 11717)
                     if S._career_stage(n)["team_id"] == "lgd_2026")
        self.assertEqual((qualifier["team_id"], final["team_id"]), ("lgd_2026", "lgd_2026"))
        qualifier_bot, _ = S._career_bot_info(qualifier)
        final_bot, _ = S._career_bot_info(final)
        self.assertEqual(S.catalog().pro(qualifier_bot.slots[1].pro_id).name, "TaiLung")
        self.assertEqual(S.catalog().pro(final_bot.slots[1].pro_id).name, "Topson")
        self.assertEqual(S._career_bot_info(S._career_stage(11701))[1]["team"], "HULIGANI")

    def test_europe_qualifier_is_shared_without_merging_weu_and_eeu_cursors(self):
        self.open_tracks()
        routes = {track["id"]: track for track in S._career_routes()}
        state = self.player.career_progress
        state["tracks"]["EEU"] = len(routes["EEU"]["teams"])
        self.assertTrue(S._career_route_unlocked(routes["EU"], state))
        self.assertFalse(S._career_route_unlocked(routes["TI2026"], state))
        self.assertEqual(state["tracks"]["WEU"], 0)
        self.assertEqual(len(routes["EU"]["teams"]), 16)

    def test_winning_against_shared_roster_card_in_any_phase_unlocks_it(self):
        state = self.player.career_progress
        bot, _ = S._career_bot_info(S._career_stage(11701))
        pro_id = bot.slots[0].pro_id
        self.assertIn(pro_id, S.career_single_locks(self.player))
        self.assertTrue(any(11601 <= stage < 11700 for stage in S._career_pro_stages()[pro_id]))
        state["tracks"]["TI2026"] = 1
        self.assertNotIn(pro_id, S.career_single_locks(self.player))

    def test_new_season_keeps_old_stage_ids_decks_and_single_awards(self):
        self.open_tracks()
        self.win(11401)
        self.win(11001)
        self.win(11402)
        card_ids = set(self.player.cards.values_list("pk", flat=True))
        deck_slots = self.deck.slots
        old = S._career_stage(11401)
        manifest = copy.deepcopy(S.pve.career_manifest())
        manifest["tracks"].reverse()
        manifest["finals"].insert(0, {"id": "TEST_2027", "season": 2027, "stage_group": 9,
                                      "name": "Temporada de ensaio", "competition": "Ensaio anual",
                                      "source": "fixture", "teams": ["gamerlegion_2026"]})
        with mock.patch.object(S.pve, "career_manifest", return_value=manifest):
            self.assertEqual(S._career_stage(11401)["stage_key"], old["stage_key"])
            self.assertEqual(S._career_stage(11401)["snapshot_id"], old["snapshot_id"])
            self.assertNotIn("first_clear", self.win(11401).rewards)
            self.assertIn("first_clear", self.win(11901).rewards)
            self.assertNotIn("first_clear", self.win(11901).rewards)
            self.player.refresh_from_db()
            circuits = {c["id"]: c for c in S.career_circuits(self.player)["circuits"]}
            self.assertEqual(circuits["TEST_2027"]["season"], 2027)
            self.assertEqual(circuits["TEST_2027"]["stages"][0]["status"], "cleared")
        self.player.refresh_from_db()
        self.deck.refresh_from_db()
        self.assertEqual(self.player.career_progress["tracks"]["SA"], 2)
        self.assertEqual(self.player.career_progress["tracks"]["WEU"], 1)
        self.assertEqual(self.deck.slots, deck_slots)
        self.assertTrue(card_ids <= set(self.player.cards.values_list("pk", flat=True)))
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_first_clear",
                                              detail__stage="TEST_2027:1").count(), 1)

    def test_long_event_roster_card_id_fits_card_field(self):
        cat = S.catalog()
        pro_id = max(cat.pros, key=len)
        self.assertGreater(len(pro_id), 64)
        card = S._new_card(self.player, "pro", pro_id, cat.pros[pro_id].required_rarity)
        self.assertEqual(card.card_id, pro_id)

    def test_amateur_competition_clear_grants_roster_card_once(self):
        self.open_tracks()
        self.player.career_progress["amateur_cleared"] = 4
        self.player.save(update_fields=["career_progress"])
        stage = S._career_stage(10045)
        bot, _ = S._career_bot_info(stage)
        owned = set(self.player.cards.filter(kind="pro").values_list("card_id", flat=True))
        eligible = list(dict.fromkeys(slot.pro_id for slot in bot.slots
                                      if slot.pro_id in S.catalog().pros and slot.pro_id not in owned))
        self.assertTrue(eligible)

        first = self.win(10045)
        self.assertEqual(first.rewards["career_reward_card"]["card_id"], eligible[0])
        self.assertIn("circuit_clear", first.rewards)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_reward_card").count(), 1)

        repeated = self.win(10045)
        self.assertNotIn("career_reward_card", repeated.rewards)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_reward_card").count(), 1)

    def test_pronet_phase_clear_grants_roster_card_once(self):
        cat = S.catalog()
        stage_number = None
        eligible = []
        for candidate_stage in (10010, 10020, 10030, 10040):
            candidate_bot, _ = S._career_bot_info(S._career_stage(candidate_stage))
            owned = set(self.player.cards.filter(kind="pro").values_list("card_id", flat=True))
            candidate_eligible = list(dict.fromkeys(slot.pro_id for slot in candidate_bot.slots
                                                    if slot.pro_id in cat.pros and slot.pro_id not in owned))
            if candidate_eligible:
                stage_number, eligible = candidate_stage, candidate_eligible
                break
        self.assertIsNotNone(stage_number)
        state = dict(self.player.career_progress or {})
        state.update({"pro_net_cleared": stage_number - 10001, "tracks_unlocked": False,
                      "tracks": {track["id"]: 0 for track in S.pve.career_manifest()["tracks"]}})
        self.player.career_progress = state
        self.player.save(update_fields=["career_progress"])

        first = self.win(stage_number)
        self.assertEqual(first.rewards["career_reward_card"]["card_id"], eligible[0])
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_reward_card").count(), 1)
        repeated = self.win(stage_number)
        self.assertNotIn("career_reward_card", repeated.rewards)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_reward_card").count(), 1)

    def test_amateur_requires_pronet_and_keeps_legacy_cursor_separate(self):
        with self.assertRaisesMessage(S.GameError, "Conclua o Pro Net"):
            S.battle_pve(self.player.pk, self.deck.pk, 10041)

        self.open_tracks()
        match = self.win(10041)
        self.assertEqual((match.mode, match.stage), ("career", 10041))
        self.player.refresh_from_db()
        self.assertEqual(self.player.career_progress["amateur_cleared"], 1)
        self.assertEqual(self.player.pve_cleared, 0)

        repeated = self.win(10041)
        self.assertTrue(repeated.rewards["repeat"])
        self.assertNotIn("first_clear", repeated.rewards)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_first_clear").count(), 1)

    def test_api_blocks_then_maps_amateur_alias_for_new_accounts(self):
        client = Client()
        client.force_login(self.player.user)
        body = json.dumps({"deck": self.deck.pk, "stage": 1})
        response = client.post("/api/pve/battle", body, content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Conclua o Pro Net", response.json()["error"])

        self.open_tracks()
        result = SimpleNamespace(winner="A", reason="test_win", ended_phase="throne", log=[], trace=[],
                                 replay=lambda: {})
        with (mock.patch.object(S, "play_match", return_value=result),
              mock.patch.object(S, "_payout", return_value={"vip": False}),
              mock.patch.object(S, "_wear", return_value=[]),
              mock.patch.object(S, "_apply_payout", return_value={"points": 0, "fragments": 0,
                                                                    "pro_xp": 0, "worn_cards": []})):
            response = client.post("/api/pve/battle", body, content_type="application/json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.json()["mode"], response.json()["stage"]), ("career", 10041))

    def test_switching_tracks_keeps_independent_cursors(self):
        self.open_tracks()
        manifest = S.pve.career_manifest()
        completed = []
        for ti, track in enumerate(manifest["tracks"]):
            for local in range(1, len(track["teams"]) + 1):
                completed.append(S._career_stage(11000 + ti * 100 + local)["competition_id"])
        self.player.career_progress["competition_clears"] = list(dict.fromkeys(completed))
        self.player.save(update_fields=["career_progress"])

        self.win(11001)  # WEU
        self.win(11101)  # EEU, sem reiniciar WEU
        self.player.refresh_from_db()
        self.assertEqual(self.player.career_progress["tracks"]["WEU"], 1)
        self.assertEqual(self.player.career_progress["tracks"]["EEU"], 1)
        self.assertEqual(self.player.career_progress.get("amateur_cleared", 0), 0)

    def test_legacy_migration_preserves_zero_partial_and_completed_cursors(self):
        players = [make_player(f"legado{cursor}", pve_cleared=cursor) for cursor in (0, 3, 25)]
        for player in players:
            Player.objects.filter(pk=player.pk).update(career_progress={})

        migration = import_module("game.migrations.0042_player_career_progress")
        migration.preserve_legacy_progress(apps, None)
        migration.preserve_legacy_progress(apps, None)  # execução repetida não reaplica estado

        for player, old_cursor in zip(players, (0, 3, 25)):
            player.refresh_from_db()
            self.assertEqual(player.pve_cleared, old_cursor)
            self.assertTrue(player.career_progress["legacy_migrated"])
            self.assertEqual(player.career_progress["pro_net_cleared"], 40)
            self.assertTrue(player.career_progress["tracks_unlocked"])
            self.assertEqual(player.career_progress["tracks"],
                             {track["id"]: 0 for track in S.pve.career_manifest()["tracks"]})
            self.assertEqual(S._career_amateur_cursor(player, player.career_progress), min(old_cursor, 5))

