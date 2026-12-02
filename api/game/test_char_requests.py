"""Pedir personagem (PLAN-DOTA86-019 B-007, SPEC-DOTA86-017): critérios RQ1 a RQ9."""
import json

from django.contrib.admin.sites import site
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.utils import timezone

from dota86 import charrequests as CR

from . import achievements as AC
from . import char_requests as CRQ
from . import services as S
from .models import CharacterRequest, Ledger, RequestVote
from .tests import make_player


def eligible(name="ana", **kw):
    """Conta que já abriu o pacote inicial (RQ7)."""
    p = make_player(name, **kw)
    p.starter_chests_left = 0
    p.save()
    return p


def ask(p, name="Zeta Prime", kind="pro", **kw):
    return CRQ.create_or_vote(p.pk, kind, name, **kw)


class CreateAndMergeTests(TestCase):
    def test_new_request_counts_as_the_first_plus_one(self):
        p = eligible()
        r = ask(p, "Zeta Prime", ref="https://liquipedia.net/dota2/Zeta_Prime", note="carry da Na'Vi")
        self.assertTrue(r["created"])
        self.assertEqual((r["request"]["votes"], r["request"]["status"], r["request"]["mine"]), (1, "pending", True))
        self.assertTrue(RequestVote.objects.filter(request_id=r["request"]["id"], player=p).exists())

    def test_rq1_same_name_becomes_a_plus_one_and_nobody_votes_twice(self):
        a, b = eligible("ana"), eligible("bia")
        first = ask(a, "Xarlon-Mage", kind="hero")
        self.assertTrue(first["created"])
        again = ask(b, "xarlon mage", kind="hero")       # mesmo nome sem hífen e com outro espaço
        self.assertFalse(again["created"])
        self.assertEqual(CharacterRequest.objects.count(), 1)
        self.assertEqual(CharacterRequest.objects.get().votes, 2)
        for p in (a, b):
            with self.assertRaises(S.GameError):
                ask(p, "XARLONMAGE", kind="hero")
        self.assertEqual(CharacterRequest.objects.get().votes, 2)

    def test_rq1_the_same_name_in_another_kind_is_another_request(self):
        p = eligible()
        ask(p, "Zeta", kind="pro")
        self.assertTrue(ask(p, "Zeta", kind="item")["created"])

    def test_rq2_cards_that_already_exist_are_refused(self):
        p = eligible()
        cat = S.catalog()
        hero = next(iter(cat.heroes.values())).name
        for kind, name in (("hero", hero.upper()), ("item", next(iter(cat.items.values())).name),
                           ("team", next(iter(cat.teams.values())).name), ("pro", next(iter(cat.pros.values())).name)):
            with self.assertRaises(S.GameError, msg=f"{kind}:{name}"):
                ask(p, name, kind=kind)
        self.assertEqual(CharacterRequest.objects.count(), 0)

    def test_a_rejected_request_can_be_asked_again(self):
        a, b = eligible("ana"), eligible("bia")
        rid = ask(a, "Zeta")["request"]["id"]
        CharacterRequest.objects.filter(pk=rid).update(status="rejected", reason="fora do escopo")
        again = ask(b, "Zeta")
        self.assertTrue(again["created"])
        self.assertNotEqual(again["request"]["id"], rid)

    def test_an_added_request_blocks_a_new_one(self):
        a, b = eligible("ana"), eligible("bia")
        rid = ask(a, "Zeta")["request"]["id"]
        CharacterRequest.objects.filter(pk=rid).update(status="added")
        with self.assertRaises(S.GameError):
            ask(b, "Zeta")


class LimitsTests(TestCase):
    def test_rq3_three_new_requests_a_day_and_the_counter_resets(self):
        p = eligible()
        for n in range(CR.NEW_PER_DAY):
            ask(p, f"Pro{n}x")
        with self.assertRaises(S.GameError):
            ask(p, "Pro99x")
        self.assertEqual(CRQ.summary(p)["left_today"], 0)
        CharacterRequest.objects.filter(requester=p).update(created=timezone.now() - timezone.timedelta(days=1))
        self.assertTrue(ask(p, "Pro99x")["created"])
        self.assertEqual(CRQ.summary(p)["left_today"], CR.NEW_PER_DAY - 1)

    def test_rq3_ten_open_requests_at_most(self):
        p = eligible()
        for n in range(CR.OPEN_MAX):
            CharacterRequest.objects.create(kind="pro", name=f"Old{n}", norm_key=f"pro:old{n}", requester=p,
                                            created=timezone.now() - timezone.timedelta(days=2))
        with self.assertRaises(S.GameError):
            ask(p, "Novo")

    def test_rq3_twenty_plus_ones_a_day_and_vip_has_the_same_limits(self):
        voter = eligible("v", subscriber=True)
        author = eligible("a")
        ids = []
        for n in range(CR.VOTES_PER_DAY + 1):
            r = CharacterRequest.objects.create(kind="pro", name=f"P{n}", norm_key=f"pro:p{n}", requester=author)
            ids.append(r.pk)
        for rid in ids[:CR.VOTES_PER_DAY]:
            CRQ.vote(voter.pk, rid)
        with self.assertRaises(S.GameError):
            CRQ.vote(voter.pk, ids[-1])
        for n in range(CR.NEW_PER_DAY):                  # o VIP tem o mesmo limite de pedidos novos
            ask(voter, f"VipPro{n}")
        with self.assertRaises(S.GameError):
            ask(voter, "VipProExtra")

    def test_vote_rules(self):
        a, b = eligible("ana"), eligible("bia")
        rid = ask(a, "Zeta")["request"]["id"]
        self.assertEqual(CRQ.vote(b.pk, rid)["votes"], 2)
        with self.assertRaises(S.GameError):
            CRQ.vote(b.pk, rid)
        with self.assertRaises(S.GameError):
            CRQ.vote(a.pk, rid)                           # o autor já apoiou ao pedir
        CharacterRequest.objects.filter(pk=rid).update(status="rejected")
        c = eligible("cai")
        with self.assertRaises(S.GameError):
            CRQ.vote(c.pk, rid)


class TextTests(TestCase):
    def test_rq4_text_is_cleaned_and_limited(self):
        p = eligible()
        r = ask(p, "  Zé\x00  do   Pro  ", note="x" * 500)["request"]
        self.assertEqual(r["name"], "Zé do Pro")
        self.assertEqual(len(r["note"]), CR.NOTE_MAX)
        self.assertEqual(len(ask(p, "Y" * 500)["request"]["name"]), CR.NAME_MAX)

    def test_rq4_no_links_in_name_or_note_and_ref_only_in_three_formats(self):
        p = eligible()
        for kw in ({"name": "http://x.com"}, {"name": "Zeta", "note": "veja www.site.com"}, {"name": "Zeta", "note": "me chame @fulano"},
                   {"name": "Zeta", "ref": "https://evil.com/dota2/Zeta"}, {"name": "Zeta", "ref": "javascript:alert(1)"},
                   {"name": "Zeta", "ref": "https://liquipedia.net.evil.com/dota2/Zeta"}):
            with self.assertRaises(S.GameError, msg=str(kw)):
                ask(p, **kw)
        for ref in ("https://liquipedia.net/dota2/Zeta", "https://www.opendota.com/players/123", "opendota:123"):
            ask(p, f"N{len(ref)}", ref=ref)
        self.assertEqual(CharacterRequest.objects.count(), 3)

    def test_empty_name_and_bad_kind(self):
        p = eligible()
        for name, kind in (("", "pro"), (" ! ", "pro"), ("Zeta", "carta"), ("Zeta", "")):
            with self.assertRaises(S.GameError):
                ask(p, name, kind=kind)

    def test_html_is_stored_as_text_and_returned_as_json_text(self):
        p = eligible()
        r = ask(p, "<b>Zeta</b>")["request"]
        self.assertEqual(r["name"], "<b>Zeta</b>")        # a tela escapa; o dado não vira HTML em lugar nenhum


class EligibilityTests(TestCase):
    def test_rq7_needs_the_starter_pack_and_no_playtester(self):
        newbie = make_player("novata")                       # pacote inicial fechado
        with self.assertRaises(S.GameError):
            ask(newbie)
        tester = eligible("pt", playtester=True)
        with self.assertRaises(S.GameError):
            ask(tester)
        self.assertFalse(CRQ.summary(newbie)["enabled"])
        self.assertTrue(CRQ.summary(eligible("ok"))["enabled"])


class PrivacyAndLists(TestCase):
    def test_rq6_public_list_has_no_author_and_no_reason_but_mine_has(self):
        a, b = eligible("ana"), eligible("bia")
        rid = ask(a, "Zeta", ref="opendota:123", note="nota")["request"]["id"]
        CharacterRequest.objects.filter(pk=rid).update(status="approved", season="Temporada 2", reason="segredo do dono")
        top = CRQ.list_top(b)
        self.assertEqual(len(top), 1)
        text = json.dumps(top)
        for forbidden in ("ana", "segredo do dono", "requester", "opendota:123", "nota"):
            self.assertNotIn(forbidden, text)
        self.assertEqual((top[0]["votes"], top[0]["season"], top[0]["mine"], top[0]["voted"]), (1, "Temporada 2", False, False))
        mine = CRQ.list_mine(a)[0]
        self.assertEqual((mine["reason"], mine["ref"], mine["note"]), ("segredo do dono", "opendota:123", "nota"))

    def test_top_orders_by_votes_and_hides_rejected(self):
        a, b, c = eligible("a"), eligible("b"), eligible("c")
        r1 = ask(a, "Primeiro")["request"]["id"]
        r2 = ask(a, "Segundo")["request"]["id"]
        r3 = ask(a, "Terceiro")["request"]["id"]
        CRQ.vote(b.pk, r2)
        CRQ.vote(c.pk, r2)
        CRQ.vote(b.pk, r1)
        CharacterRequest.objects.filter(pk=r3).update(status="rejected")
        self.assertEqual([x["name"] for x in CRQ.list_top(a)], ["Segundo", "Primeiro"])

    def test_search_finds_the_catalog_and_open_requests(self):
        p = eligible()
        hero = next(iter(S.catalog().heroes.values())).name
        ask(p, "Zetaprime")
        out = CRQ.search(p, "hero", hero[:4])
        self.assertTrue(any(c["name"] == hero for c in out["catalog"]))
        out = CRQ.search(p, "pro", "zetap")
        self.assertEqual([r["name"] for r in out["requests"]], ["Zetaprime"])
        self.assertEqual(CRQ.search(p, "pro", "z"), {"catalog": [], "requests": []})

    def test_seen_flag_and_summary(self):
        p = eligible()
        rid = ask(p, "Zeta")["request"]["id"]
        self.assertEqual(CRQ.summary(p), {"unseen": 0, "open": 1, "left_today": CR.NEW_PER_DAY - 1, "enabled": True})
        CharacterRequest.objects.filter(pk=rid).update(status="approved", requester_seen=False)
        self.assertEqual(CRQ.summary(p)["unseen"], 1)
        CRQ.list_mine(p)
        self.assertEqual(CRQ.summary(p)["unseen"], 0)


class AchievementTests(TestCase):
    def test_rq8_olheiro_is_a_title_only_and_never_touches_the_ledger(self):
        p = eligible()
        rid = ask(p, "Zeta")["request"]["id"]
        self.assertNotIn("olheiro", AC.evaluate(p))
        CharacterRequest.objects.filter(pk=rid).update(status="approved", season="T2")
        before = (p.points, p.fragments, Ledger.objects.filter(player=p).count())
        self.assertIn("olheiro", AC.evaluate(p))
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments, Ledger.objects.filter(player=p).count()), before)
        self.assertEqual(AC.A.BY_ID["olheiro"].title, "Olheiro")
        self.assertEqual(AC.A.BY_ID["olheiro"].title_rarity, "rare")

    def test_a_request_never_moves_money(self):
        p = eligible()
        before = (p.points, p.fragments, Ledger.objects.filter(player=p).count())
        ask(p, "Zeta")
        p.refresh_from_db()
        self.assertEqual((p.points, p.fragments, Ledger.objects.filter(player=p).count()), before)


class AdminAndHttpTests(TestCase):
    def test_rq5_only_staff_changes_status_and_there_is_no_public_decision_route(self):
        p = eligible()
        rid = ask(p, "Zeta")["request"]["id"]
        c = Client()
        c.force_login(p.user)
        for path in (f"/api/requests/{rid}/status", "/api/requests/decide", f"/api/requests/{rid}/approve"):
            self.assertEqual(c.post(path, "{}", content_type="application/json").status_code, 404)
        self.assertEqual(c.get("/admin/game/characterrequest/").status_code, 302)       # sem ser staff, vai para o login
        self.assertIn(CharacterRequest, site._registry)

    def test_admin_form_requires_season_for_approval_and_reason_for_refusal(self):
        from .admin import RequestForm
        p = eligible()
        req = CharacterRequest.objects.get(pk=ask(p, "Zeta")["request"]["id"])

        def form(**kw):
            data = {"kind": req.kind, "name": req.name, "ref": "", "note": "", "status": "pending", "reason": "", "season": "",
                    **kw}
            return RequestForm(data, instance=req)

        self.assertFalse(form(status="approved").is_valid())
        self.assertTrue(form(status="approved", season="T2").is_valid())
        self.assertFalse(form(status="rejected").is_valid())
        self.assertFalse(form(status="exists").is_valid())
        self.assertTrue(form(status="rejected", reason="fora do escopo").is_valid())

    def test_admin_save_marks_the_author_notice(self):
        from .admin import CharacterRequestAdmin
        p = eligible()
        req = CharacterRequest.objects.get(pk=ask(p, "Zeta")["request"]["id"])
        req.status = "approved"
        req.season = "T2"
        adm = CharacterRequestAdmin(CharacterRequest, site)

        class F:
            changed_data = ["status", "season"]

        adm.save_model(None, req, F(), True)
        req.refresh_from_db()
        self.assertFalse(req.requester_seen)
        self.assertIsNotNone(req.decided_at)

    def test_admin_actions_review_approve_and_mark_added(self):
        p = eligible()
        a = CharacterRequest.objects.get(pk=ask(p, "Zeta Um")["request"]["id"])
        b = CharacterRequest.objects.get(pk=ask(p, "Zeta Dois")["request"]["id"])
        boss = get_user_model().objects.create_superuser("dono", "dono@example.com", "x")
        c = Client()
        c.force_login(boss)
        url = "/admin/game/characterrequest/"

        def act(action, ids, **extra):
            return c.post(url, {"action": action, "_selected_action": [str(i) for i in ids], "index": "0", "select_across": "0", **extra},
                          follow=True)

        act("mark_reviewing", [a.pk, b.pk])
        self.assertEqual(set(CharacterRequest.objects.values_list("status", flat=True)), {"reviewing"})
        act("approve_for_season", [a.pk])                                        # sem temporada: nada muda
        a.refresh_from_db()
        self.assertEqual(a.status, "reviewing")
        act("approve_for_season", [a.pk], season="Temporada 2")
        a.refresh_from_db()
        self.assertEqual((a.status, a.season, a.requester_seen), ("approved", "Temporada 2", False))
        self.assertIsNotNone(a.decided_at)
        act("mark_added", [a.pk, b.pk])                                          # só o aprovado vira "adicionado"
        a.refresh_from_db()
        b.refresh_from_db()
        self.assertEqual((a.status, b.status), ("added", "reviewing"))

    def test_http_flow_and_me_summary(self):
        p, q = eligible("ana"), eligible("bia")
        c = Client()
        c.force_login(p.user)
        post = lambda url, body: c.post(url, json.dumps(body), content_type="application/json")  # noqa: E731
        r = post("/api/requests/create", {"kind": "pro", "name": "Zeta", "ref": "opendota:1"})
        self.assertEqual((r.status_code, r.json()["created"]), (200, True))
        rid = r.json()["request"]["id"]
        self.assertEqual(post("/api/requests/create", {"kind": "pro", "name": "Zeta"}).status_code, 400)   # já apoiou
        self.assertEqual(post("/api/requests/create", {"kind": "pro", "name": "bad", "ref": "http://x"}).status_code, 400)
        self.assertEqual(c.get("/api/me").json()["requests"], {"unseen": 0, "open": 1, "left_today": 2, "enabled": True})
        c2 = Client()
        c2.force_login(q.user)
        self.assertEqual(c2.post(f"/api/requests/{rid}/vote", "{}", content_type="application/json").json()["votes"], 2)
        top = c2.get("/api/requests?view=top").json()
        self.assertEqual((top[0]["votes"], top[0]["voted"], top[0]["mine"]), (2, True, False))
        mine = c.get("/api/requests?view=mine").json()
        self.assertEqual(mine[0]["ref"], "opendota:1")
        found = c.get("/api/requests/search?kind=pro&q=zet").json()
        self.assertEqual([x["name"] for x in found["requests"]], ["Zeta"])
        self.assertEqual(Client().get("/api/requests").status_code, 401)
        self.assertEqual(c.post("/api/requests/999999/vote", "{}", content_type="application/json").status_code, 404)
