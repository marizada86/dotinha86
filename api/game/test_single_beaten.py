"""PLAN-DOTA86-074 lote C (D4): pro-player e time da Carreira só no avulso depois de vencidos; quem não é
adversário em nenhuma etapa é livre."""

import json
from types import SimpleNamespace
from unittest import mock

from django.test import TestCase

from . import services as S
from .models import Player
from .tests import full_deck_cards, make_player


class SingleBeatenTests(TestCase):
    def setUp(self):
        self.player = make_player("avulso-vencidos", points=100_000)
        self.client.force_login(self.player.user)
        Player.objects.filter(pk=self.player.pk).update(decks_saved=1)      # Carreira já aberta
        S.set_career_region(self.player.pk, "SA")
        self.player.refresh_from_db()

    def listed(self):
        return self.client.get("/api/me").json()["single_allowed"]

    def allowed(self):
        """Só o que a conta liberou jogando: tira os que são livres por não estarem na Carreira."""
        career = S._career_cards()
        return {kind: [x for x in ids if x in career[kind]] for kind, ids in self.listed().items()}

    def buy(self, kind, card_id):
        return self.client.post("/api/shop/single", json.dumps({"kind": kind, "card_id": card_id}),
                                content_type="application/json")

    def play(self, stage, won, deck=None):
        result = SimpleNamespace(winner="A" if won else "B", reason="test", ended_phase="late", log=[], trace=[],
                                 replay=lambda: {}, bought={"A": {}}, throne_before_late=False)
        draft = None if deck else S.pronet_preparation(self.player, stage)["deck"]
        with mock.patch.object(S, "play_match", return_value=result):
            S.battle_pve(self.player.pk, deck, stage, draft=draft)
        self.player.refresh_from_db()

    @staticmethod
    def track(route_id, local=1):
        route = next(r for r in S._career_routes() if r["id"] == route_id)
        return S.pve.career_stage_number(route["stage_group"], local)

    def pronet(self, number):
        """Pros do desafio do Pro Net na região SA."""
        return sorted(slot.pro_id for slot in S.pve.career_pronet_bot(S.catalog(), number, "SA").slots)

    def old_account(self):
        self.player.career_progress.update({"legacy_migrated": True, "pro_net_cleared": 40})
        self.player.save(update_fields=["career_progress"])
        team_card, slots = full_deck_cards(self.player)       # conta antiga joga com deck próprio, fora de ordem
        return S.save_deck(self.player.pk, "antigo", "balanced", team_card, slots).pk

    def test_new_account_sees_no_career_pro_nor_team_and_server_refuses(self):
        self.assertEqual(self.allowed(), {"pro": [], "team": []})
        career = S._career_cards()
        for kind in ("pro", "team"):
            response = self.buy(kind, sorted(career[kind])[0])
            self.assertEqual(response.status_code, 400, response.content)
            self.assertIn("vença primeiro", response.json()["error"])
        self.player.refresh_from_db()
        self.assertEqual((self.player.points, self.player.singles_bought, self.player.cards.count()), (100_000, 0, 0))
        self.assertEqual(self.buy("hero", "lion").status_code, 200)      # herói e item não mudam

    def test_cards_outside_career_are_free_for_everyone(self):
        cat, career = S.catalog(), S._career_cards()
        free = {"pro": sorted(set(cat.pros) - career["pro"]), "team": sorted(set(cat.teams) - career["team"])}
        self.assertTrue(free["pro"] and free["team"])
        self.assertEqual(self.listed(), free)
        self.assertIn("og_ti8", free["team"])
        for kind, ids in free.items():
            self.assertEqual(self.buy(kind, ids[0]).status_code, 200)

    def test_only_a_win_unlocks_the_pronet_pros(self):
        self.play(10001, won=False)
        self.assertEqual(self.allowed(), {"pro": [], "team": []})
        self.assertEqual(self.buy("pro", self.pronet(1)[0]).status_code, 400)
        self.play(10001, won=True)
        self.assertEqual(self.allowed(), {"pro": self.pronet(1), "team": []})
        self.assertEqual(self.buy("pro", self.pronet(1)[0]).status_code, 200)

    def test_pronet_wins_are_kept_after_switching_region(self):
        self.play(10001, won=True)
        S.set_career_region(self.player.pk, "CN")
        self.assertEqual(self.allowed()["pro"], self.pronet(1))

    def test_old_account_unlocks_only_what_it_wins(self):
        deck = self.old_account()
        self.assertEqual(self.allowed(), {"pro": [], "team": []})      # o Pro Net dispensado não é vitória
        self.play(10020, won=False, deck=deck)
        self.assertEqual(self.allowed(), {"pro": [], "team": []})
        self.play(10020, won=True, deck=deck)
        self.assertEqual(self.allowed(), {"pro": self.pronet(20), "team": []})

    def test_won_track_stage_unlocks_team_and_pros_even_without_match_records(self):
        bot, _ = S._career_bot_info(S._career_stage(self.track("REG_SA")))
        self.player.career_progress["tracks"] = {"REG_SA": 1}           # vitórias antigas ficam no cursor
        self.player.save(update_fields=["career_progress"])
        self.assertEqual(self.allowed(), {"pro": sorted(slot.pro_id for slot in bot.slots), "team": [bot.team_id]})
        self.assertEqual(self.buy("team", bot.team_id).status_code, 200)

    def test_old_ladder_wins_count(self):
        Player.objects.filter(pk=self.player.pk).update(pve_cleared=6)
        career = S._career_cards()
        pros = set(self.allowed()["pro"])
        for number in (1, 6):
            bot = S.pve.stage_bot(S.catalog(), number)
            self.assertLessEqual({s.pro_id for s in bot.slots} & career["pro"], pros)
