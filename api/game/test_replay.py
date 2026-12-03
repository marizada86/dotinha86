"""Replay estruturado guardado na partida e servido pela API (SPEC-DOTA86-009 fase 3)."""
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import Client, TestCase, TransactionTestCase

from dota86 import rules as R

from . import services as S
from .models import Match
from .tests import full_deck_cards, make_player


class ReplayApiTests(TestCase):
    def test_watched_counts_one_owned_completed_battle_and_rejects_ineligible_matches(self):
        player = make_player("watcher")
        other = make_player("other_watcher")
        client = Client()
        client.force_login(player.user)
        match = Match.objects.create(
            owner=player, mode="pve", opponent="Bot", seed=86, won=True, reason="throne",
            ended_phase="mid", replay={"version": 2},
        )
        endpoint = f"/api/matches/{match.pk}/watched"

        self.assertFalse(match.watched)
        eligible = {"owner": player, "mode": "pve", "casual": False, "replay": {"version": 2}}
        recorded = Match.objects.filter(pk=match.pk)
        for invalid in ({"owner": other}, {"replay": {"version": 1}}, {"casual": True}, {"mode": "playtest"}):
            with self.subTest(invalid=invalid):
                recorded.update(**(eligible | invalid))
                self.assertEqual(client.post(endpoint).status_code, 400)
        recorded.update(**(eligible | {"mode": "pvp"}))

        self.assertEqual(Client().post(endpoint).status_code, 401)
        self.assertEqual(client.get(endpoint).status_code, 405)
        self.assertEqual(client.post(endpoint).json(), {"watched": 1})
        self.assertEqual(client.post(endpoint).json(), {"watched": 1})
        match.refresh_from_db()
        self.assertTrue(match.watched)
        self.assertEqual(S.perk_progress(player)["battles_watched"], 1)

    def test_battle_stores_structured_replay(self):
        p = make_player("rep")
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        m = S.battle_pve(p.pk, d.pk, 1)
        rp = m.replay
        fights = R.MATCH_ENGINE == "fights"
        self.assertEqual(rp["version"], 2 if fights else 1)
        self.assertEqual(rp["winner"] == "A", m.won)
        self.assertEqual(rp["events" if fights else "phases"][0]["phase"], R.PHASES[0])
        self.assertTrue(any(s["side"] == "A" for s in rp["shops"]))

        c = Client()
        c.force_login(p.user)
        one = c.get(f"/api/matches/{m.pk}").json()
        self.assertEqual(one["replay"]["ended_phase"], m.ended_phase)
        listed = c.get("/api/matches").json()
        self.assertNotIn("replay", listed[0])                # a lista continua leve
        self.assertNotIn("log", listed[0])


class WatchedMigrationTests(TransactionTestCase):
    def test_upgrade_preserves_existing_matches_and_old_writes(self):
        before = [("game", "0032_notices")]
        after = [("game", "0033_match_watched")]
        executor = MigrationExecutor(connection)
        latest = executor.loader.graph.leaf_nodes()
        self.addCleanup(lambda: MigrationExecutor(connection).migrate(latest))
        executor.migrate(before)
        legacy_apps = executor.loader.project_state(before).apps
        user = legacy_apps.get_model("auth", "User").objects.create(username="legacy_match_owner")
        player = legacy_apps.get_model("game", "Player").objects.create(user_id=user.pk)
        legacy_matches = legacy_apps.get_model("game", "Match").objects
        fields = {"owner_id": player.pk, "opponent": "Bot", "seed": 86, "won": True,
                  "reason": "throne", "ended_phase": "mid", "replay": {"version": 2}}
        existing = legacy_matches.create(**fields)

        MigrationExecutor(connection).migrate(after)
        # Simula a versão anterior inserindo uma partida depois da migração.
        old_writer = legacy_matches.create(**(fields | {"seed": 87}))

        self.assertEqual(
            list(Match.objects.filter(owner_id=player.pk).order_by("pk").values_list("pk", "seed", "watched")),
            [(existing.pk, 86, False), (old_writer.pk, 87, False)],
        )
