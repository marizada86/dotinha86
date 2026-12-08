"""SPEC-DOTA86-012 PT5: PvP do playtester.

PV1: nenhuma defesa de playtester na busca (coberto em tests.PvpTests) e nenhum playtester no ranking.
PV2: o desafio do playtester não muda nada do defensor nem do atacante (tests.PvpTests; e pela partida de teste aqui).
PV3: defesa real como lado B: mesma seed, mesmo log; entra no lote.
"""
import json

from django.test import Client, TestCase, override_settings

from dota86.snapshot import lineup_from_json, lineup_to_json

from . import pvp as P
from . import services as S
from .models import DefenseDeck, Ledger, Player, Rating
from .tests import full_deck_cards, make_player


class DefenseAsSideBTests(TestCase):
    """PT5b: defesa real como lado B da partida de teste e do lote (PV2, PV3)."""

    @classmethod
    def setUpTestData(cls):
        P.bot_indexes()

    def player_with_defense(self, name, **kw):
        from dota86 import pve
        kw.setdefault("pve_cleared", len(pve.CIRCUITS[0].stages))
        p = make_player(name, **kw)
        team_card, slots = full_deck_cards(p, "og_ti8")
        d = S.save_deck(p.pk, "pvp", "balanced", team_card, slots)
        P.set_defense(p.pk, d.pk)
        return Player.objects.get(pk=p.pk)

    def setUp(self):
        self.debug = override_settings(DEBUG=True)
        self.debug.enable()
        self.addCleanup(self.debug.disable)
        self.b = self.player_with_defense("pt5b_defensor")
        self.other_pt = self.player_with_defense("pt5b_outro_pt", playtester=True)
        self.p = self.player_with_defense("pt5b_tester", playtester=True)
        self.c = Client()
        self.c.force_login(self.p.user)
        self.deck = self.post("/api/playtest/source", {"from": "bot", "stage": 12}).json()["deck"]
        self.sb = self.post("/api/playtest/decks", {"name": "bot 12", "deck": self.deck}).json()["id"]

    def post(self, url, body, client=None):
        return (client or self.c).post(url, json.dumps(body), content_type="application/json")

    def defender_state(self):
        b = Player.objects.get(pk=self.b.pk)
        r = Rating.objects.filter(player=b).values_list("rating", "defense_wins", "defense_losses", "defense_paid_today").first()
        d = DefenseDeck.objects.get(player=b)
        return (b.points, b.fragments, r, d.last_challenged, d.snapshot_hash, Ledger.objects.filter(player=b).count())

    def test_list_only_real_active_defenses(self):
        out = self.c.get(f"/api/playtest/defenses?sandbox={self.sb}").json()
        ids = [d["id"] for d in out["defenses"]]
        self.assertEqual(ids, [self.b.pk])                       # sem a própria e sem a de outro playtester
        self.assertIsNotNone(out["index"])
        self.assertTrue({"name", "index", "team", "tactic", "heroes", "pros"} <= set(out["defenses"][0]))
        self.assertEqual(self.post("/api/playtest/battle", {"a": {"sandbox": self.sb}, "b": {"defense": self.other_pt.pk}}).status_code, 400)
        self.assertEqual(self.post("/api/playtest/battle", {"a": {"sandbox": self.sb}, "b": {"defense": self.p.pk}}).status_code, 400)
        other = make_player("pt5b_sem_permissao")
        c = Client()
        c.force_login(other.user)
        self.assertEqual(c.get("/api/playtest/defenses").status_code, 403)

    def test_pv3_same_seed_same_log_and_batch(self):
        before = self.defender_state()
        logs = [self.post("/api/playtest/battle", {"a": {"sandbox": self.sb}, "b": {"defense": self.b.pk}, "seed": 42}).json()
                for _ in range(2)]
        self.assertEqual(logs[0]["log"], logs[1]["log"])
        self.assertTrue(logs[0]["casual"])
        self.assertTrue(logs[0]["opponent"].endswith(P.display_name(self.b)))
        self.assertEqual(logs[0]["replay"]["playtest"]["b"], lineup_to_json(lineup_from_json(DefenseDeck.objects.get(player=self.b).snapshot)))
        nv = self.post("/api/playtest/battle", {"a": {"sandbox": self.sb}, "b": {"defense": self.b.pk}, "no_variance": True})
        self.assertEqual(nv.status_code, 200, nv.content)
        bt = self.post("/api/playtest/batch", {"a": {"sandbox": self.sb}, "b": {"defense": self.b.pk}, "n": 50, "seed": 7})
        self.assertEqual(bt.status_code, 200, bt.content)
        s = bt.json()["summary"]
        seed, won, reason, phase = s["matches"][3]
        m = self.post(f"/api/playtest/batch/{bt.json()['id']}/open", {"seed": seed}).json()
        self.assertEqual((int(m["won"]), m["reason"], m["ended_phase"]), (won, reason, phase))
        self.assertEqual(self.defender_state(), before)          # PV2: nada do defensor mudou


class PlaytesterRankingTests(TestCase):
    def test_playtester_out_of_ranking(self):
        """Playtester não aparece no ranking nem recebe posição, mesmo com registro de Rating."""
        a, b = make_player("pt_rank_a"), make_player("pt_rank_b")
        Rating.objects.create(player=b, rating=1100)
        Rating.objects.create(player=a, rating=1500)              # o mais alto, mas playtester
        Player.objects.filter(pk=a.pk).update(playtester=True)
        a = Player.objects.get(pk=a.pk)
        rk = P.ranking(a)
        self.assertEqual([r["name"] for r in rk["top"]], [P.display_name(b)])
        self.assertIsNone(rk["me"])
        self.assertEqual(P.ranking(b)["me"]["pos"], 1)            # o playtester não empurra ninguém para baixo
