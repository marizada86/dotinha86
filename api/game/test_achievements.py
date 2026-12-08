"""Conquistas, títulos e Arena como conquista (PLAN-DOTA86-013 K1; critérios AC1–AC4)."""
import json

from django.test import Client, TestCase

from dota86 import achievements as A
from dota86 import economy as E
from dota86 import pve

from . import achievements as AC
from . import guide as G
from . import services as S
from .models import Achievement, Ledger, Player
from .tests import full_deck_cards, make_player, open_pack

AMATEUR = len(pve.CIRCUITS[0].stages)


class AchievementTests(TestCase):
    def test_new_account_has_none(self):
        p = make_player()
        self.assertEqual(AC.evaluate(p), [])
        self.assertFalse(AC.has_arena(p))

    def test_unlock_is_idempotent_and_permanent(self):
        """AC1: grava uma vez; perder a condição depois não tira a conquista."""
        p = open_pack(make_player())
        new = AC.evaluate(p)
        self.assertIn("primeiros-baus", new)
        self.assertEqual(AC.evaluate(p), [])
        self.assertEqual(Achievement.objects.filter(player=p, achievement_id="primeiros-baus").count(), 1)
        p.cards.all().delete()
        p.starter_chests_left = 1
        p.save()
        AC.evaluate(p)
        self.assertTrue(p.achievements.filter(achievement_id="primeiros-baus").exists())

    def test_no_currency(self):
        """AC2: desbloquear não mexe em Pontos, Fragmentos nem no Ledger."""
        p = open_pack(make_player())
        before = (p.points, p.fragments, Ledger.objects.filter(player=p).count())
        AC.evaluate(p)
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments, Ledger.objects.filter(player=p).count()), before)

    def test_deck_complete_and_arena(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        S.save_deck(p.pk, "d", "balanced", team, slots)
        self.assertIn("deck-completo", AC.evaluate(p))
        self.assertFalse(AC.has_arena(p))
        p.pve_cleared = AMATEUR
        p.save()
        self.assertTrue(AC.has_arena(p))
        self.assertTrue(p.achievements.filter(achievement_id=A.ARENA).exists())

    def test_casual_does_not_count(self):
        """Partida casual (playtester) não dá conquista; a conta playtester entra na Arena sem ela."""
        p = open_pack(make_player("pt", playtester=True))
        fill = S.autofill_deck(p)
        d = S.save_deck(p.pk, "a", fill["tactic"], fill["team_card"], fill["slots"])
        S.battle_pve(p.pk, d.pk, 1)
        self.assertEqual(AC.evaluate(p), [])
        self.assertTrue(AC.has_arena(p))

    def test_secret_hidden_in_state(self):
        st = AC.state(make_player())
        secret = next(x for c in st["categories"] for x in c["items"] if x["id"] == "virada-no-late")
        self.assertEqual(secret["name"], "???")
        self.assertEqual(st["count"], {"done": 0, "total": len(A.ACHIEVEMENTS)})


class TitleTests(TestCase):
    def test_only_unlocked_titles(self):
        """AC4: só título desbloqueado; "sem título" é permitido."""
        p = open_pack(make_player())
        with self.assertRaises(S.GameError):
            AC.set_title(p, "imortal")
        with self.assertRaises(S.GameError):
            AC.set_title(p, "nao-existe")
        AC.evaluate(p)
        self.assertEqual(AC.set_title(p, "primeiros-baus"), {"id": "primeiros-baus", "text": "Novato", "rarity": "common"})
        self.assertIsNone(AC.set_title(p, None))
        self.assertEqual(Player.objects.get(pk=p.pk).title, "")

    def test_api(self):
        p = open_pack(make_player())
        c = Client()
        c.force_login(p.user)
        me = c.get("/api/me").json()
        self.assertFalse(me["arena"])
        self.assertIsNone(me["title"])
        self.assertIn("primeiros-baus", [x["id"] for x in me["achievements_new"]])
        r = c.post("/api/achievements", json.dumps({"seen": "all"}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(c.get("/api/me").json()["achievements_new"], [])
        st = c.get("/api/achievements").json()
        self.assertGreaterEqual(st["count"]["done"], 1)
        r = c.post("/api/title", json.dumps({"achievement": "primeiros-baus"}), content_type="application/json")
        self.assertEqual(r.json()["title"]["text"], "Novato")
        self.assertEqual(c.get("/api/me").json()["title"]["text"], "Novato")
        r = c.post("/api/title", json.dumps({"achievement": "imortal"}), content_type="application/json")
        self.assertEqual(r.status_code, 400)


class PveGateTests(TestCase):
    """O Modo Carreira abre com "Primeiro deck"; GET /api/me traz a conquista e o que falta de cada página trancada."""

    def test_pve_needs_first_deck_and_locks_show_steps(self):
        p = make_player("pve")
        c = Client()
        c.force_login(p.user)
        locks = c.get("/api/me").json()["locks"]
        self.assertEqual(locks["pve"]["achievement"], A.PVE)
        self.assertEqual([s["done"] for s in locks["pve"]["steps"]], [False, False, False])
        with self.assertRaisesMessage(S.GameError, AC.CAREER_LOCKED):
            S.battle_pve(p.pk, None, 1)
        self.assertEqual(locks["pvp"]["achievement"], A.ARENA)
        self.assertEqual(locks["pvp"]["steps"][1]["target"], AMATEUR)
        team, slots = full_deck_cards(p)
        p.starter_chests_left = 0
        p.save()
        d = S.save_deck(p.pk, "d", "balanced", team, slots)
        me = c.get("/api/me").json()
        self.assertIsNone(me["locks"]["pve"])
        self.assertTrue(S.battle_pve(p.pk, d.pk, 1).pk)
        S.delete_deck(p.pk, d.pk)                                          # aberta, não tranca de novo
        self.assertIsNone(c.get("/api/me").json()["locks"]["pve"])
        self.assertTrue(me["locks"]["pvp"]["steps"][0]["done"])            # o deck do teste é completo

    def test_playtester_is_never_locked(self):
        p = make_player("pt")
        p.playtester = True
        p.save()
        self.assertEqual(AC.locks(p), {"pve": None, "pvp": None})


class ArenaGateTests(TestCase):
    """AC3: sem a conquista, defesa, lista e partida são recusadas."""

    @classmethod
    def setUpTestData(cls):
        from . import pvp as P
        P.bot_indexes()

    def test_gate(self):
        from . import pvp as P
        p = make_player("sem")
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "d", "balanced", team, slots)
        for call in (lambda: P.set_defense(p.pk, d.pk), lambda: P.opponents(p.pk, d.pk),
                     lambda: P.battle(p.pk, d.pk, "bot", 1)):
            with self.assertRaisesRegex(S.GameError, "Pronto para o Competitivo"):
                call()
        c = Client()
        c.force_login(p.user)
        r = c.get(f"/api/pvp/opponents?deck={d.pk}")
        self.assertEqual(r.status_code, 400)
        self.assertIn("Conquista necessária", r.json()["error"])
        self.assertEqual(c.get("/api/pvp/ranking").status_code, 200)          # ver o ranking continua livre
        p.pve_cleared = AMATEUR
        p.save()
        self.assertTrue(P.set_defense(p.pk, d.pk).index > 0)
        self.assertTrue(P.opponents(p.pk, d.pk)["opponents"])

    def test_title_in_ranking_and_list(self):
        from . import pvp as P
        a = make_player("a", pve_cleared=AMATEUR)
        b = make_player("b", pve_cleared=AMATEUR)
        for x in (a, b):
            team, slots = full_deck_cards(x)
            x.deck = S.save_deck(x.pk, "d", "balanced", team, slots)
            AC.evaluate(x)
        AC.set_title(b, A.ARENA)
        P.set_defense(b.pk, b.deck.pk)
        offer = P.opponents(a.pk, a.deck.pk)
        human = next(o for o in offer["opponents"] if o["kind"] == "human")
        self.assertEqual(human["title"]["text"], "Desafiante")


class GuideDeckTests(TestCase):
    def test_tips_for_gaps(self):
        """D5: o guia devolve os buracos e uma dica por buraco; a tarefa fill-deck fecha quando não há buraco."""
        p = open_pack(make_player(points=200), complete=False)
        g = G.progress(p)
        deck = g["deck"]
        self.assertEqual(deck["complete"], not deck["gaps"])
        self.assertEqual(g["done"]["fill-deck"], deck["complete"])
        if deck["gaps"]:
            self.assertTrue(deck["tips"])
            for t in deck["tips"]:
                self.assertIn(t["tool"], ("forge", "single", "themed_position", "free_chest", "pve", "fuse",
                                          "dismantle", "wait"))
                self.assertLessEqual(len(t["text"]), 160)
        from .tests import fill_gaps
        fill_gaps(p)
        self.assertTrue(G.progress(p)["deck"]["complete"])


class StuckNewPlayerTipTests(TestCase):
    """Conta nova sem 5 pros, com Pontos, sem pacote na janela e sem baú grátis: não salva deck nem joga."""

    def test_tip_says_to_wait_for_the_next_window(self):
        from .tests import fill_gaps
        p = open_pack(make_player(points=100), complete=False)
        fill_gaps(p)
        pros = list(p.cards.filter(kind="pro").values_list("pk", flat=True))
        p.cards.filter(pk__in=pros[4:]).delete()
        S._roll_day(p)
        lim = E.limits(p.is_subscriber)
        p.singles_bought, p.free_chests_claimed, p.points = lim["singles"], lim["free_chests"], 100
        p.save()
        f = S.autofill_deck(p)
        with self.assertRaises(S.GameError):
            S.save_deck(p.pk, "auto", f["tactic"], f["team_card"], f["slots"])
        tips = [t for t in G.deck_tips(p)["tips"] if t["need"] != "rarity"]
        self.assertEqual({t["tool"] for t in tips}, {"wait"})


class PartialAutofillTests(TestCase):
    def test_autofill_returns_gaps_instead_of_error(self):
        """D4: o Preencher não dá erro com pacote incompleto; lanes sem pro ou herói voltam vazias."""
        p = make_player()
        cat = S.catalog()
        from .tests import give
        give(p, "pro", sorted(x.id for x in cat.pros.values() if x.position == 1)[0])
        give(p, "hero", sorted(h.id for h in cat.heroes.values() if 1 in h.positions)[0])
        fill = S.autofill_deck(p)
        self.assertEqual(len(fill["slots"]), 5)
        self.assertEqual(sum(1 for s in fill["slots"] if s["pro"] and s["hero"]), 1)
        with self.assertRaises(S.GameError):
            S.autofill_deck(make_player("vazio"))
