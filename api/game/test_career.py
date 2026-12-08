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
        Player.objects.filter(pk=self.player.pk).update(decks_saved=1)      # Carreira já aberta (CareerGateTests)
        S.set_career_region(self.player.pk, "SA")
        self.player.refresh_from_db()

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
        self.assertEqual(self.post("pve/battle", {"stage": 12401, "draft": draft}).status_code, 400)
        response = self.post("pve/battle", {"stage": 10001, "draft": draft})
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()["mode"], "career")
        self.assertEqual(response.json()["rewards"]["pro_xp"], 0)
        self.assertFalse(self.player.cards.exists())
        self.assertFalse(self.player.decks.exists())
        self.assertIsNone(self.player.matches.get().deck_id)

    def test_mixed_deck_pays_owned_pro_and_graduation_is_once(self):
        self.player.career_progress.update({"pro_net": {"SA": 39}, "pro_net_cleared": 39})
        self.player.save(update_fields=["career_progress"])
        pro = S.pve.career_region_pros(S.catalog(), "SA")[0]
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


class CareerGateTests(TestCase):
    """PLAN-DOTA86-073 §9-B: a Carreira da conta nova abre só com o primeiro deck salvo."""

    def setUp(self):
        self.player = make_player("carreira-trancada")
        self.client.force_login(self.player.user)
        S.set_career_region(self.player.pk, "SA")
        self.player.refresh_from_db()

    def lock(self):
        return self.client.get("/api/me").json()["locks"]["pve"]

    def battle(self):
        return self.client.post("/api/pve/battle", json.dumps({"stage": 10001, "draft": {}}), content_type="application/json")

    def test_new_account_is_refused_on_the_server(self):
        self.assertEqual(self.lock()["achievement"], "primeiro-deck")
        for response in (self.client.get("/api/pve/pronet/10001"), self.battle(),
                         self.client.post("/api/pve/pronet/10001", "{}", content_type="application/json")):
            self.assertEqual(response.status_code, 400)
            self.assertIn("trancado", response.content.decode())
        self.assertFalse(self.player.matches.exists())

    def test_steps_count_the_cards_of_the_starter_pack(self):
        for _ in range(S.E.STARTER_CHESTS):
            S.open_chest(self.player.pk, "starter")
        steps = self.lock()["steps"]
        self.assertEqual([(s["done"], s.get("value")) for s in steps], [(True, 5), (True, 5), (False, None)])

    def test_progress_from_before_the_lock_stays_open(self):
        self.player.career_progress.update({"pro_net": {"SA": 1}, "pro_net_cleared": 1})
        self.player.save(update_fields=["career_progress"])
        self.assertIsNone(self.lock())
        self.assertEqual(self.client.get("/api/pve/pronet/10002").status_code, 200)

    def test_saved_deck_opens_it_for_good(self):
        Player.objects.filter(pk=self.player.pk).update(decks_saved=1)
        self.assertIsNone(self.lock())
        self.assertEqual(self.client.get("/api/pve/pronet/10001").status_code, 200)


class CareerProgressionTests(TestCase):
    CIRCUITS = ["pro_net", "REG_SA", "OPEN_SA", "CLOSED_SA", "ROAD", "TI"]

    def setUp(self):
        self.player = make_player("carreira")
        team_card, slots = full_deck_cards(self.player)
        self.deck = S.save_deck(self.player.pk, "carreira", "balanced", team_card, slots)
        S.set_career_region(self.player.pk, "SA")
        self.player.refresh_from_db()

    def win(self, stage):
        result = SimpleNamespace(winner="A", reason="test_win", ended_phase="throne", log=[], trace=[],
                                 replay=lambda: {})
        with (mock.patch.object(S, "play_match", return_value=result),
              mock.patch.object(S, "_payout", return_value={"vip": False}),
              mock.patch.object(S, "_wear", return_value=[]),
              mock.patch.object(S, "_apply_payout", return_value={"points": 0, "fragments": 0,
                                                                    "pro_xp": 0, "worn_cards": []})):
            return S.battle_pve(self.player.pk, self.deck.pk, stage)

    def advance(self, **done):
        """Pro Net da região concluído e as fases citadas já com esse tanto de desafios vencidos."""
        state = dict(self.player.career_progress or {})
        state.update({"pro_net": {"SA": 40}, "pro_net_cleared": 40, "tracks": {**state.get("tracks", {}), **done}})
        self.player.career_progress = state
        self.player.save(update_fields=["career_progress"])

    @staticmethod
    def number(route_id, local):
        route = next(r for r in S._career_routes() if r["id"] == route_id)
        return S.pve.career_stage_number(route["stage_group"], local)

    def circuits(self):
        self.player.refresh_from_db()
        return {c["id"]: c for c in S.career_circuits(self.player)["circuits"]}

    def test_path_goes_from_pronet_to_ti_with_whole_teams(self):
        data = S.career_circuits(self.player)
        self.assertEqual(data["region"], "SA")
        self.assertEqual([c["id"] for c in data["circuits"]], self.CIRCUITS)
        self.assertEqual(len(data["circuits"][0]["stages"]), 40)
        for circuit in data["circuits"][1:]:
            self.assertTrue(circuit["locked"], circuit["id"])
            self.assertTrue(circuit["team_card"], circuit["id"])
            self.assertTrue(all(stage["team"] for stage in circuit["stages"]), circuit["id"])
        self.assertEqual(len(data["circuits"][1]["stages"]), 5)
        self.assertEqual(data["total"], 40 + sum(len(c["stages"]) for c in data["circuits"][1:]))
        client = Client()
        client.force_login(self.player.user)
        response = client.get("/api/pve/circuits")
        self.assertEqual(response.status_code, 200)
        self.assertEqual([c["id"] for c in response.json()["circuits"]], self.CIRCUITS)

    def test_each_phase_opens_only_after_the_one_before(self):
        self.advance()
        self.assertFalse(self.circuits()["REG_SA"]["locked"])
        for before, after in zip(self.CIRCUITS[1:], self.CIRCUITS[2:]):
            with self.assertRaisesMessage(S.GameError, "Conclua a fase anterior"):
                S.battle_pve(self.player.pk, self.deck.pk, self.number(after, 1))
            total = len(self.circuits()[before]["stages"])
            self.advance(**{before: total - 1})
            self.assertTrue(self.circuits()[after]["locked"], after)
            self.assertTrue(self.win(self.number(before, total)).won)
            circuits = self.circuits()
            self.assertTrue(circuits[before]["cleared"], before)
            self.assertFalse(circuits[after]["locked"], after)
            self.assertEqual(circuits[after]["stages"][0]["status"], "next")
        self.assertEqual(S._career_stage(self.number("TI", 8))["team_id"], "spirit_2026")

    def test_month_specific_rosters_keep_alias_and_replacement(self):
        qualifier = S._career_stage(self.number("CLOSED_SA", 5))
        road = S._career_stage(self.number("ROAD", 3))
        self.assertEqual((qualifier["team_id"], road["team_id"]), ("lgd_2026", "lgd_2026"))
        qualifier_bot, _ = S._career_bot_info(qualifier)
        road_bot, _ = S._career_bot_info(road)
        self.assertEqual(S.catalog().pro(qualifier_bot.slots[1].pro_id).name, "TaiLung")
        self.assertEqual(S.catalog().pro(road_bot.slots[1].pro_id).name, "Topson")
        self.assertEqual(S._career_bot_info(S._career_stage(self.number("TI", 1)))[1]["team"], "Iron Wing")

    def test_europe_qualifiers_are_shared_by_weu_and_eeu(self):
        weu, eeu = S._career_path("WEU"), S._career_path("EEU")
        self.assertEqual([r["id"] for r in weu[1:]], [r["id"] for r in eeu[1:]])
        self.assertEqual((weu[0]["id"], eeu[0]["id"]), ("REG_WEU", "REG_EEU"))
        opened, closed = weu[1], weu[2]
        state = {"tracks": {"REG_EEU": len(eeu[0]["teams"])}}
        self.assertTrue(S._career_route_unlocked(opened, state))
        self.assertFalse(S._career_route_unlocked(closed, state))
        self.assertFalse(S._career_route_unlocked(weu[0], state))            # o Regional pede o Pro Net da região

    def test_winning_against_shared_roster_card_in_any_phase_unlocks_it(self):
        final = self.number("TI", 8)
        bot, _ = S._career_bot_info(S._career_stage(final))
        pro_id = bot.slots[0].pro_id
        self.assertIn(pro_id, S.career_single_locks(self.player))
        stages = S._career_pro_stages()[pro_id]
        self.assertTrue(any(self.number("CLOSED_EU", 1) <= stage < self.number("CLOSED_CN", 1) for stage in stages))
        self.player.career_progress["tracks"] = {"TI": 8}
        self.assertNotIn(pro_id, S.career_single_locks(self.player))

    def test_manifest_changes_keep_stage_ids_decks_and_single_awards(self):
        opened, other = self.number("OPEN_SA", 1), self.number("OPEN_EU", 1)
        self.advance(REG_SA=5, REG_WEU=5)
        self.win(opened)
        self.win(other)
        self.win(opened + 1)
        card_ids = set(self.player.cards.values_list("pk", flat=True))
        deck_slots = self.deck.slots
        old = S._career_stage(opened)
        manifest = copy.deepcopy(S.pve.career_manifest())
        manifest["routes"].reverse()
        manifest["routes"].insert(0, {"id": "TEST_2027", "phase": "ti", "region": None, "stage_group": 90,
                                      "name": "Temporada de ensaio", "requires_any": ["REG_SA"],
                                      "teams": [{"team_id": "spirit_2026", "snapshot_id": None}]})
        extra = S.pve.career_stage_number(90, 1)
        manifest["routes"][0]["teams"][0]["snapshot_id"] = S._career_stage(self.number("TI", 8))["snapshot_id"]
        with mock.patch.object(S.pve, "career_manifest", return_value=manifest):
            self.assertEqual(S._career_stage(opened)["stage_key"], old["stage_key"])
            self.assertEqual(S._career_stage(opened)["snapshot_id"], old["snapshot_id"])
            self.assertNotIn("first_clear", self.win(opened).rewards)
            self.assertIn("first_clear", self.win(extra).rewards)
            self.assertNotIn("first_clear", self.win(extra).rewards)
        self.player.refresh_from_db()
        self.deck.refresh_from_db()
        self.assertEqual(self.player.career_progress["tracks"]["OPEN_SA"], 2)
        self.assertEqual(self.player.career_progress["tracks"]["OPEN_EU"], 1)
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

    def test_regional_clear_grants_roster_card_and_prize_once(self):
        self.advance(REG_SA=4)
        final = self.number("REG_SA", 5)
        bots = [S._career_bot_info(S._career_stage(self.number("REG_SA", n)))[0] for n in range(1, 6)]
        owned = set(self.player.cards.filter(kind="pro").values_list("card_id", flat=True))
        eligible = list(dict.fromkeys(slot.pro_id for bot in bots for slot in bot.slots
                                      if slot.pro_id in S.catalog().pros and slot.pro_id not in owned))
        self.assertTrue(eligible)

        first = self.win(final)
        self.assertEqual(first.rewards["career_reward_card"]["card_id"], eligible[0])
        self.assertEqual(first.rewards["circuit_clear"]["circuit"], "Campeonato Regional")
        self.assertEqual(first.rewards["vip_trial_days"], S.E.VIP_TRIAL_DAYS)
        self.player.refresh_from_db()
        self.assertTrue(self.player.career_progress["amateur_complete"])

        repeated = self.win(final)
        self.assertNotIn("career_reward_card", repeated.rewards)
        self.assertNotIn("circuit_clear", repeated.rewards)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_reward_card").count(), 1)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_regional_clear").count(), 1)

    def test_regional_prizes_are_paid_once_per_account_across_regions(self):
        self.advance(REG_SA=4)
        self.player.career_progress["regional_cleared"] = 4
        self.player.save(update_fields=["career_progress"])
        self.assertIn("circuit_clear", self.win(self.number("REG_SA", 5)).rewards)
        S.set_career_region(self.player.pk, "CN")
        self.player.refresh_from_db()
        self.player.career_progress["pro_net"]["CN"] = 40
        self.player.save(update_fields=["career_progress"])
        again = self.win(self.number("REG_CN", 1))
        self.assertTrue(again.rewards["advanced"])
        self.assertNotIn("first_clear", again.rewards)
        circuits = self.circuits()
        self.assertEqual(circuits["REG_CN"]["circuit_clear"], {"chests": 0, "fragments": 0})
        self.assertEqual(circuits["REG_CN"]["stages"][1]["first_clear"], {"points": 0, "fragments": 0})
        self.player.career_progress["tracks"]["REG_CN"] = 4
        self.player.save(update_fields=["career_progress"])
        self.assertNotIn("circuit_clear", self.win(self.number("REG_CN", 5)).rewards)

    def test_regional_does_not_wear_items_and_the_next_phase_does(self):
        self.advance(REG_SA=5)
        result = SimpleNamespace(winner="B", reason="test_loss", ended_phase="late", log=[], trace=[],
                                 replay=lambda: {}, bought={"A": {}}, throne_before_late=False)
        for stage, wears in ((self.number("REG_SA", 1), 0), (self.number("OPEN_SA", 1), 1)):
            with mock.patch.object(S, "play_match", return_value=result), \
                    mock.patch.object(S, "_wear", return_value=[]) as wear, \
                    mock.patch.object(S, "_full_reward", return_value=True):
                S.battle_pve(self.player.pk, self.deck.pk, stage)
            self.assertEqual(wear.call_count, wears, stage)
        circuits = self.circuits()
        self.assertFalse(circuits["REG_SA"]["wear"])
        self.assertTrue(circuits["OPEN_SA"]["wear"])

    def test_pronet_phase_clear_grants_roster_card_once(self):
        cat = S.catalog()
        stage_number = None
        eligible = []
        for candidate_stage in (10010, 10020, 10030, 10040):
            candidate_bot, _ = S._career_bot_info(S._career_stage(candidate_stage, "SA"))
            owned = set(self.player.cards.filter(kind="pro").values_list("card_id", flat=True))
            candidate_eligible = list(dict.fromkeys(slot.pro_id for slot in candidate_bot.slots
                                                    if slot.pro_id in cat.pros and slot.pro_id not in owned))
            if candidate_eligible:
                stage_number, eligible = candidate_stage, candidate_eligible
                break
        self.assertIsNotNone(stage_number)
        state = dict(self.player.career_progress or {})
        state.update({"pro_net": {"SA": stage_number - 10001},
                      "pro_net_cleared": stage_number - 10001, "tracks": {}})
        self.player.career_progress = state
        self.player.save(update_fields=["career_progress"])

        first = self.win(stage_number)
        self.assertEqual(first.rewards["career_reward_card"]["card_id"], eligible[0])
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_reward_card").count(), 1)
        repeated = self.win(stage_number)
        self.assertNotIn("career_reward_card", repeated.rewards)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_reward_card").count(), 1)

    def test_regional_requires_pronet_and_keeps_legacy_cursor_separate(self):
        first = self.number("REG_SA", 1)
        with self.assertRaisesMessage(S.GameError, "Conclua o Pro Net"):
            S.battle_pve(self.player.pk, self.deck.pk, first)
        with self.assertRaisesMessage(S.GameError, "Desafio de carreira inexistente"):
            S.battle_pve(self.player.pk, self.deck.pk, 10041)             # o Circuito Amador saiu

        self.advance()
        match = self.win(first)
        self.assertEqual((match.mode, match.stage), ("career", first))
        self.player.refresh_from_db()
        self.assertEqual(self.player.career_progress["tracks"]["REG_SA"], 1)
        self.assertEqual(self.player.pve_cleared, 0)

        repeated = self.win(first)
        self.assertTrue(repeated.rewards["repeat"])
        self.assertNotIn("first_clear", repeated.rewards)
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_first_clear").count(), 1)

    def test_api_refuses_the_old_amateur_stages_for_new_accounts(self):
        client = Client()
        client.force_login(self.player.user)
        body = json.dumps({"deck": self.deck.pk, "stage": 1})
        response = client.post("/api/pve/battle", body, content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Campeonato Regional", response.json()["error"])
        self.assertFalse(self.player.matches.exists())

    def test_switching_regions_keeps_independent_cursors(self):
        self.advance()
        self.win(self.number("REG_SA", 1))
        self.player.refresh_from_db()
        self.player.career_progress["pro_net"]["CN"] = 40
        self.player.save(update_fields=["career_progress"])
        S.set_career_region(self.player.pk, "CN")
        self.win(self.number("REG_CN", 1))
        data = S.set_career_region(self.player.pk, "SA")
        self.assertEqual(data, "SA")
        self.player.refresh_from_db()
        self.assertEqual(self.player.career_progress["tracks"], {"REG_SA": 1, "REG_CN": 1})
        self.assertEqual(S.career_progress_counts(self.player)[0], 41)

    def test_legacy_migration_preserves_cursors_and_starts_at_the_regional(self):
        players = [make_player(f"legado{cursor}", pve_cleared=cursor) for cursor in (0, 3, 25)]
        for player in players:
            Player.objects.filter(pk=player.pk).update(career_progress={})

        migration = import_module("game.migrations.0042_player_career_progress")
        migration.preserve_legacy_progress(apps, None)
        migration.preserve_legacy_progress(apps, None)  # execução repetida não reaplica estado

        for player, old_cursor in zip(players, (0, 3, 25)):
            S.set_career_region(player.pk, "SA")
            player.refresh_from_db()
            self.assertEqual(player.pve_cleared, old_cursor)
            self.assertTrue(player.career_progress["legacy_migrated"])
            circuits = {c["id"]: c for c in S.career_circuits(player)["circuits"]}
            self.assertTrue(circuits["pro_net"]["cleared"])
            self.assertEqual(circuits["REG_SA"]["stages"][0]["status"], "next")
            self.assertTrue(circuits["OPEN_SA"]["locked"])
            # quem já tinha fechado o Amador não recebe o baú de novo
            self.assertEqual(circuits["REG_SA"]["circuit_clear"]["chests"] > 0, old_cursor < 5)


class OpponentProsTests(TestCase):
    """Preparar desafio mostra o pro-player de cada posição do adversário, com o nível que vale na partida."""

    def test_stage_info_lists_pros_in_position_order(self):
        bot, info = S._career_bot_info(S._career_stage(10001, "SA"))
        self.assertEqual([pro["id"] for pro in info["pros"]], [slot.pro_id for slot in bot.slots])
        self.assertEqual(len(info["pros"]), len(info["hero_ids"]))

    def test_level_is_limited_by_card_rarity(self):
        bot, _ = S._career_bot_info(S._career_stage(10001, "SA"))
        slot = bot.slots[0]
        slot.pro_id = next(p.id for p in S.catalog().pros.values() if p.required_rarity == "epic")
        slot.pro_level, slot.pro_rarity = 20, "common"
        shown = S.pros_of(bot)[0]["level"]
        self.assertEqual(shown, 10)


class RegionalProNetTests(TestCase):
    """PLAN-DOTA86-069: o Pro Net é da região, o avanço fica guardado em cada uma e o prêmio sai uma vez."""

    REGIONS = ["WEU", "EEU", "CN", "SEA", "SA", "NA"]

    def setUp(self):
        self.player = make_player("regional")
        self.client.force_login(self.player.user)
        Player.objects.filter(pk=self.player.pk).update(decks_saved=1)      # Carreira já aberta (CareerGateTests)
        self.player.refresh_from_db()

    def choose(self, region):
        response = self.client.post("/api/pve/region", json.dumps({"region": region}), content_type="application/json")
        self.assertEqual(response.status_code, 200, response.content)
        self.player.refresh_from_db()
        return response.json()

    def win(self, stage, deck=None, draft=None):
        result = SimpleNamespace(winner="A", reason="test_win", ended_phase="late", log=[], trace=[],
                                 replay=lambda: {}, bought={"A": {}}, throne_before_late=False)
        if deck is None and draft is None:
            draft = S.pronet_preparation(self.player, stage)["deck"]
        with mock.patch.object(S, "play_match", return_value=result):
            match = S.battle_pve(self.player.pk, deck, stage, draft=draft)
        self.player.refresh_from_db()
        return match

    def test_every_opponent_and_loan_comes_from_the_region(self):
        cat = S.catalog()
        self.assertEqual(list(S.pve.career_regions()), self.REGIONS)
        for region, teams in S.pve.career_regions().items():
            for number in range(1, 41):
                bot = S.pve.career_pronet_bot(cat, number, region)
                cat.validate_lineup(bot)
                self.assertTrue({cat.pro(s.pro_id).team for s in bot.slots} <= set(teams), (region, number))
                self.assertEqual(len({cat.pro(s.pro_id).name.lower() for s in bot.slots}), 5, (region, number))
            self.choose(region)
            training = S.pronet_preparation(self.player, 10001)
            loaned = [c for c in training["loans"] if c["kind"] == "pro"]
            self.assertTrue(loaned)
            self.assertTrue({cat.pro(c["card_id"]).team for c in loaned} <= set(teams), region)
            names = {c["id"]: cat.pro(c["card_id"]).name.lower() for c in loaned}
            self.assertEqual(len({names[s["pro"]] for s in training["deck"]["slots"]}), 5, region)

    def test_region_is_required_and_validated(self):
        data = S.career_circuits(self.player)
        self.assertIsNone(data["region"])
        self.assertEqual(data["circuits"][0]["stages"], [])
        self.assertEqual([r["id"] for r in data["regions"]], self.REGIONS)
        self.assertIn("Team Spirit", data["regions"][1]["teams"])
        with self.assertRaisesMessage(S.GameError, "Escolha a região"):
            S.pronet_preparation(self.player, 10001)
        for wrong in ("EU", "", None, 3):
            with self.assertRaisesMessage(S.GameError, "Região inexistente"):
                S.set_career_region(self.player.pk, wrong)
        data = self.choose("CN")
        self.assertEqual(data["region"], "CN")
        self.assertEqual(len(data["circuits"][0]["stages"]), 40)
        self.assertEqual(data["circuits"][0]["stages"][0]["team"], "Time misto · CN")

    def test_draft_from_another_region_is_refused(self):
        self.choose("SA")
        draft = S.pronet_preparation(self.player, 10001)["deck"]
        self.choose("CN")
        with self.assertRaises(S.GameError):
            S.battle_pve(self.player.pk, None, 10001, draft=draft)

    def test_each_region_keeps_its_cursor_and_the_prize_is_paid_once(self):
        self.choose("SA")
        self.assertIn("first_clear", self.win(10001).rewards)
        self.assertIn("first_clear", self.win(10002).rewards)
        self.choose("WEU")
        self.assertEqual(self.client.get("/api/pve/pronet/10002").status_code, 400)   # WEU começa do 1
        points = self.player.points
        again = self.win(10001)
        self.assertNotIn("first_clear", again.rewards)
        self.assertTrue(again.rewards["advanced"])
        self.assertEqual(self.player.points, points + again.rewards["points"])
        self.assertNotIn("first_clear", self.win(10002).rewards)
        self.assertIn("first_clear", self.win(10003).rewards)          # nunca pago em nenhuma região
        data = self.choose("SA")
        statuses = [s["status"] for s in data["circuits"][0]["stages"][:3]]
        self.assertEqual(statuses, ["cleared", "cleared", "next"])
        self.assertEqual(self.player.career_progress["pro_net"], {"SA": 2, "WEU": 3})
        self.assertEqual(Ledger.objects.filter(player=self.player, action="career_first_clear").count(), 3)

    def test_finishing_opens_only_that_region_and_graduates_once(self):
        self.player.career_progress.update({"pro_net": {"SA": 39, "CN": 39}, "pro_net_cleared": 39})
        self.player.save(update_fields=["career_progress"])
        self.choose("SA")
        first = self.win(10040)
        deck = self.player.decks.get()
        self.assertEqual(first.rewards["pronet_starter"], deck.pk)
        circuits = {c["id"]: c for c in S.career_circuits(self.player)["circuits"]}
        self.assertFalse(circuits["REG_SA"]["locked"])
        self.assertTrue(circuits["OPEN_SA"]["locked"])
        deck.delete()
        self.choose("CN")
        second = self.win(10040)
        self.assertNotIn("pronet_starter", second.rewards)
        self.assertNotIn("first_clear", second.rewards)
        circuits = {c["id"]: c for c in S.career_circuits(self.player)["circuits"]}
        self.assertFalse(circuits["REG_CN"]["locked"])
        self.assertEqual(Ledger.objects.filter(player=self.player, action="pronet_graduation").count(), 1)

    def test_legacy_account_only_chooses_the_region(self):
        self.player.career_progress = {**S.new_player_career_progress(), "pro_net_cleared": 40,
                                       "tracks_unlocked": True, "legacy_migrated": True}
        self.player.save(update_fields=["career_progress"])
        data = self.choose("NA")
        self.assertTrue(data["circuits"][0]["cleared"])
        self.assertEqual({r["pro_net_cleared"] for r in data["regions"]}, {40})
        self.assertFalse(next(c for c in data["circuits"] if c["id"] == "REG_NA")["locked"])
        with self.assertRaisesMessage(S.GameError, "só está disponível durante o Pro Net"):
            S.pronet_preparation(self.player, 10001)

    def test_beating_a_regional_rival_unlocks_the_single_card_only_there(self):
        bot = S.pve.career_pronet_bot(S.catalog(), 1, "SA")
        pro_id = bot.slots[0].pro_id
        self.assertIn(pro_id, S.career_single_locks(self.player))
        self.choose("SA")
        self.win(10001)
        self.assertNotIn(pro_id, S.career_single_locks(self.player))

