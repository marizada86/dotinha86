"""SPEC-DOTA86-012 PT4: lote de partidas, abrir uma partida do lote, ferramentas da conta e "teria ganho" no sandbox.

PL1: o agregado do lote bate com o motor rodado direto (mesmos decks e seeds).
PL2: limites (tamanhos, 5.000 por dia, permissão) e nada da economia se move.
PL3: abrir uma seed do lote dá o mesmo resultado que ela teve no lote.
PL4: zerar limites e definir etapa funcionam, vão para o Ledger e não creditam moeda.
"""
import json
from collections import Counter

from django.test import Client, TestCase, override_settings

from dota86 import play_match
from dota86.snapshot import lineup_from_json

from . import sandbox as SB
from . import services as S
from .models import Card, Ledger, Match, Player, PlaytestBatch
from .tests import make_player, open_pack


class PlaytestBatchTests(TestCase):
    def setUp(self):
        self.debug = override_settings(DEBUG=True)        # conta de dev só é playtester com DEBUG (PC1)
        self.debug.enable()
        self.addCleanup(self.debug.disable)
        self.p = open_pack(make_player("lote_pt", playtester=True, points=33, fragments=44))
        self.c = Client()
        self.c.force_login(self.p.user)
        self.deck = self.post("/api/playtest/source", {"from": "bot", "stage": 12}).json()["deck"]

    def post(self, url, body, client=None):
        return (client or self.c).post(url, json.dumps(body), content_type="application/json")

    def state(self):
        p = Player.objects.get(pk=self.p.pk)
        return (p.points, p.fragments, Card.objects.filter(owner=p).count(), p.full_reward_matches)

    def test_pl1_summary_matches_engine(self):
        r = self.post("/api/playtest/batch", {"a": {"json": self.deck}, "b": {"bot": 10}, "n": 50, "seed": 1000})
        self.assertEqual(r.status_code, 200, r.content)
        out = r.json()
        cat = S.catalog()
        a, b = lineup_from_json(self.deck), lineup_from_json(SB.from_bot(10))
        res = [play_match(cat, a, b, seed=s) for s in range(1000, 1050)]
        wins = sum(x.winner == "A" for x in res)
        s = out["summary"]
        self.assertEqual((s["n"], s["wins"]), (50, wins))
        self.assertEqual(s["reasons"], dict(Counter(x.reason for x in res)))
        self.assertEqual(s["ended_phase"], dict(Counter(x.ended_phase for x in res)))
        self.assertEqual([m[0] for m in s["matches"]], list(range(1000, 1050)))
        early = [x.bar_after_phase["early"] for x in res if "early" in x.bar_after_phase]
        self.assertAlmostEqual(s["bar_by_phase"]["early"]["mean"], sum(early) / len(early), places=2)
        self.assertEqual(set(out["versions"]), {"engine", "catalog"})
        self.assertEqual(out["stage"], 10)

    def test_pl2_limits_and_nothing_moves(self):
        before = self.state()
        self.assertEqual(self.post("/api/playtest/batch", {"a": {"json": self.deck}, "b": {"bot": 1}, "n": 7}).status_code, 400)
        PlaytestBatch.objects.create(owner=self.p, a={}, b={}, a_name="x", b_name="y", n=SB.BATCH_DAILY - 100, seed0=0)
        r = self.post("/api/playtest/batch", {"a": {"json": self.deck}, "b": {"bot": 1}, "n": 200})
        self.assertEqual(r.status_code, 400)
        self.assertIn("restam 100", r.json()["error"])
        self.assertEqual(self.post("/api/playtest/batch", {"a": {"json": self.deck}, "b": {"bot": 1}, "n": 50}).status_code, 200)
        self.assertEqual(self.state(), before)
        self.assertEqual(Match.objects.filter(owner=self.p).count(), 0)          # o lote não grava partidas
        self.assertEqual(Ledger.objects.filter(player=self.p, action="playtest_batch").count(), 1)
        # sem permissão: 403 em toda rota nova
        other = make_player("lote_sem_permissao")
        c = Client()
        c.force_login(other.user)
        for method, url, body in (("post", "/api/playtest/batch", {"a": {"bot": 1}, "b": {"bot": 1}, "n": 50}),
                                  ("get", "/api/playtest/batch", None), ("get", "/api/playtest/batch/1", None),
                                  ("post", "/api/playtest/batch/1/open", {"seed": 1}),
                                  ("post", "/api/playtest/tools", {"action": "reset_day"}),
                                  ("get", "/api/playtest/versions", None)):
            r = c.get(url) if method == "get" else self.post(url, body, c)
            self.assertEqual(r.status_code, 403, url)

    def test_pl3_open_seed_reproduces(self):
        out = self.post("/api/playtest/batch", {"a": {"json": self.deck}, "b": {"bot": 10}, "n": 50, "seed": 77}).json()
        for seed, won, reason, phase in out["summary"]["matches"][:5]:
            m = self.post(f"/api/playtest/batch/{out['id']}/open", {"seed": seed}).json()
            self.assertEqual((m["seed"], int(m["won"]), m["reason"], m["ended_phase"]), (seed, won, reason, phase))
            self.assertTrue(m["casual"] and m["trace"])
            self.assertEqual(m["replay"]["playtest"]["batch"], out["id"])
        self.assertEqual(self.post(f"/api/playtest/batch/{out['id']}/open", {"seed": 77 + 50}).status_code, 400)
        # o lote guarda os decks como estavam: mudar o sandbox depois não muda a partida aberta
        lst = self.c.get("/api/playtest/batch").json()
        self.assertEqual(lst["batches"][0]["id"], out["id"])
        self.assertNotIn("matches", lst["batches"][0]["summary"])
        self.assertEqual(lst["used_today"], 50)

    def test_pl4_tools(self):
        p = Player.objects.get(pk=self.p.pk)
        S._roll_day(p)
        p.chests_bought, p.forges_today, p.full_reward_matches = 3, 2, 5
        p.save()
        before = (p.points, p.fragments)
        r = self.post("/api/playtest/tools", {"action": "reset_day"})
        self.assertEqual(r.status_code, 200, r.content)
        p.refresh_from_db()
        self.assertEqual((p.chests_bought, p.forges_today, p.full_reward_matches), (0, 0, 0))
        r = self.post("/api/playtest/tools", {"action": "set_stage", "cleared": 9})
        self.assertEqual(r.json(), {"from": 0, "to": 9})
        p.refresh_from_db()
        self.assertEqual(p.pve_cleared, 9)
        self.assertEqual((p.points, p.fragments), before)
        self.assertEqual(self.post("/api/playtest/tools", {"action": "set_stage", "cleared": 999}).status_code, 400)
        self.assertEqual(self.post("/api/playtest/tools", {"action": "credit"}).status_code, 400)
        led = Ledger.objects.filter(player=self.p, action__in=("playtest_reset", "playtest_stage"))
        self.assertEqual(led.count(), 2)
        self.assertTrue(all(x.points_delta == 0 and x.fragments_delta == 0 for x in led))

    def test_sandbox_vs_bot_has_would_get(self):
        m = self.post("/api/playtest/battle", {"a": {"json": self.deck}, "b": {"bot": 1}, "seed": 5}).json()
        w = m["rewards"]["would_get"]
        self.assertTrue({"points", "fragments", "pro_xp", "full_reward"} <= set(w))
        if m["won"]:
            self.assertIn("first_clear", w)                  # etapa 1 com pve_cleared = 0
        self.assertEqual(m["replay"]["playtest"]["stage"], 1)
        self.assertEqual(m["replay"]["playtest"]["versions"], SB.versions())
        mirror = self.post("/api/playtest/battle", {"a": {"json": self.deck}, "b": {"json": self.deck}}).json()
        self.assertNotIn("would_get", mirror["rewards"])     # espelho não tem recompensa de referência
        self.assertEqual(self.state()[:2], (33, 44))
