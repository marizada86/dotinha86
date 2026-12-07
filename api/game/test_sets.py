"""Coleções completas (PLAN-DOTA86-019 B-003, SPEC-DOTA86-016): estado, resgate único e conquistas de coleção."""
import json

from django.test import Client, TestCase

from dota86 import economy as E

from . import achievements as AC
from . import services as S
from .models import Ledger, SetClaim
from .tests import give, make_player

SETS = {s.id: s for s in S.card_sets()}


def give_set(p, set_id, skip=()):
    for kind, cid in SETS[set_id].members:
        if (kind, cid) not in skip:
            give(p, kind, cid)


class SetsStateTests(TestCase):
    def test_new_account_has_all_catalog_sets_incomplete_and_no_value(self):
        st = S.sets_state(make_player())
        self.assertCountEqual((s["id"] for s in st["sets"]), SETS.keys())
        self.assertFalse(any(s["complete"] or s["claimed"] for s in st["sets"]))
        self.assertEqual(st["value"], 0)
        self.assertTrue(st["enabled"])

    def test_progress_members_and_value(self):
        p = make_player()
        give(p, "team", "navi_ti1")
        give(p, "pro", SETS["team:navi_ti1"].members[1][1], "rare")
        s = next(x for x in S.sets_state(p)["sets"] if x["id"] == "team:navi_ti1")
        self.assertEqual((s["have"], s["size"], s["complete"]), (2, 6, False))
        self.assertEqual([m["have"] for m in s["members"]], [True, True, False, False, False, False])
        self.assertEqual(S.sets_state(p)["value"], E.card_value("common") + E.card_value("rare"))

    def test_duplicate_copies_do_not_add_set_members(self):
        p = make_player()
        set_id = "team:navi_ti1"
        kind, card_id = SETS[set_id].members[1]
        for rarity in ("common", "common", "rare"):
            give(p, kind, card_id, rarity)
        state = next(s for s in S.sets_state(p)["sets"] if s["id"] == set_id)
        self.assertEqual(state["have"], 1)
        self.assertEqual([m for m in state["members"] if m["have"]], [{"kind": kind, "id": card_id, "have": True}])


class ClaimTests(TestCase):
    def test_claim_pays_once_with_a_single_ledger_entry(self):
        p = make_player()
        give_set(p, "team:navi_ti1")
        self.assertEqual(S.claim_set(p.pk, "team:navi_ti1"), {"set": "team:navi_ti1", **dict(zip(("points", "fragments"), E.set_reward(6)))})
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments), E.set_reward(6))
        rows = Ledger.objects.filter(player=p, action="set_reward")
        self.assertEqual(rows.count(), 1)
        self.assertEqual((rows[0].points_delta, rows[0].fragments_delta, rows[0].detail["set"]), (*E.set_reward(6), "team:navi_ti1"))
        with self.assertRaises(S.GameError):
            S.claim_set(p.pk, "team:navi_ti1")
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments), E.set_reward(6))
        self.assertTrue(next(s for s in S.sets_state(p)["sets"] if s["id"] == "team:navi_ti1")["claimed"])

    def test_incomplete_and_unknown_sets_are_refused_without_side_effects(self):
        p = make_player()
        give_set(p, "team:navi_ti1", skip={SETS["team:navi_ti1"].members[3]})
        for sid in ("team:navi_ti1", "team:nao_existe", ""):
            with self.assertRaises(S.GameError):
                S.claim_set(p.pk, sid)
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments), (0, 0))
        self.assertFalse(SetClaim.objects.exists())
        self.assertFalse(Ledger.objects.filter(player=p, action="set_reward").exists())

    def test_items_count_by_discovery_even_after_the_copy_is_gone(self):
        p = make_player()
        give_set(p, "shop:initial")
        p.cards.filter(kind="item").delete()                         # o registro de descoberta é permanente
        self.assertTrue(next(s for s in S.sets_state(p)["sets"] if s["id"] == "shop:initial")["complete"])
        self.assertEqual(S.claim_set(p.pk, "shop:initial")["points"], E.set_reward(16)[0])

    def test_the_prize_is_never_paid_twice_when_a_set_reopens(self):
        p = make_player()
        give_set(p, "attr:uni")
        S.claim_set(p.pk, "attr:uni")
        p.cards.filter(kind="hero").first().delete()                  # o conjunto reabre (ou o catálogo cresce)
        self.assertFalse(next(s for s in S.sets_state(p)["sets"] if s["id"] == "attr:uni")["complete"])
        give(p, "hero", SETS["attr:uni"].members[0][1])
        with self.assertRaises(S.GameError):
            S.claim_set(p.pk, "attr:uni")
        p.refresh_from_db()
        self.assertEqual(p.points, E.set_reward(7)[0])

    def test_playtester_and_switch_off_do_not_claim(self):
        pt = make_player("pt", playtester=True)
        give_set(pt, "attr:uni")
        with self.assertRaises(S.GameError):
            S.claim_set(pt.pk, "attr:uni")
        p = make_player("ana")
        give_set(p, "attr:uni")
        E.SET_REWARDS_ENABLED = False
        try:
            with self.assertRaises(S.GameError):
                S.claim_set(p.pk, "attr:uni")
        finally:
            E.SET_REWARDS_ENABLED = True


class SetAchievementTests(TestCase):
    def test_completing_a_team_unlocks_a_title_but_pays_nothing(self):
        p = make_player()
        give_set(p, "team:navi_ti1")
        before = (p.points, p.fragments, Ledger.objects.filter(player=p).count())
        self.assertIn("time-completo", AC.evaluate(p))
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments, Ledger.objects.filter(player=p).count()), before)   # AC2: a conquista só dá título
        self.assertEqual(AC.A.BY_ID["time-completo"].title, "Gerente")

    def test_group_achievements_follow_the_sets(self):
        p = make_player()
        for sid in ("position:1", "attr:uni", "shop:universal"):
            give_set(p, sid)
        new = set(AC.evaluate(p))
        self.assertTrue({"posicao-completa", "atributo-completo", "loja-completa"} <= new)
        self.assertFalse({"todas-as-posicoes", "todos-os-atributos", "arsenal", "dinastia", "completista"} & new)
        fx = AC.facts(p)
        self.assertEqual((fx["sets_position"], fx["sets_attr"], fx["sets_shop"], fx["sets_done"], fx["sets_total"]),
                         (1, 1, 1, 3, len(SETS)))

    def test_ti_edition_needs_every_historic_team_card(self):
        p = make_player()
        members = list(SETS["edition:ti"].members)
        for k, i in members[:-1]:
            give(p, k, i)
        self.assertNotIn("campeoes-do-ti", AC.evaluate(p))
        give(p, *members[-1])
        self.assertIn("campeoes-do-ti", AC.evaluate(p))

    def test_everything_unlocks_the_completionist(self):
        p = make_player()
        for sid in SETS:
            give_set(p, sid)
        new = set(AC.evaluate(p))
        self.assertTrue({"dinastia", "todas-as-posicoes", "todos-os-atributos", "arsenal", "campeoes-do-ti",
                         "completista"} <= new)


class SetEndpointTests(TestCase):
    def test_state_and_claim_over_http(self):
        p = make_player()
        give_set(p, "attr:uni")
        c = Client()
        c.force_login(p.user)
        post = lambda body: c.post("/api/collections/claim", json.dumps(body), content_type="application/json")  # noqa: E731
        st = c.get("/api/collections").json()
        uni = next(s for s in st["sets"] if s["id"] == "attr:uni")
        self.assertEqual((uni["complete"], uni["claimed"], uni["reward"]),
                         (True, False, dict(zip(("points", "fragments"), E.set_reward(7)))))
        self.assertEqual(post({"set": "team:navi_ti1"}).status_code, 400)
        r = post({"set": "attr:uni"})
        self.assertEqual((r.status_code, r.json()["points"]), (200, E.set_reward(7)[0]))
        self.assertEqual(post({"set": "attr:uni"}).status_code, 400)
        self.assertEqual(c.get("/api/me").json()["points"], E.set_reward(7)[0])
        self.assertTrue(next(s for s in c.get("/api/collections").json()["sets"] if s["id"] == "attr:uni")["claimed"])
