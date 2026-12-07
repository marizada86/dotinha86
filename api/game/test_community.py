"""Comunidade (PLAN-DOTA86-068): votações, painel e imagens."""
from datetime import timedelta
from io import BytesIO

from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from PIL import Image

from . import account_delete
from .models import CommunityLog, Notice, Poll, PollOption, PollVote
from .tests import make_player

ADMIN_GROUP = "Dotinha86 · Admin"


def client(p):
    c = Client()
    c.force_login(p.user)
    return c


def picture(fmt="PNG", size=(1600, 800), **kw):
    buf = BytesIO()
    Image.new("RGB", size, (120, 40, 20)).save(buf, fmt, **kw)
    return SimpleUploadedFile("arte.png", buf.getvalue(), content_type="image/png")


@override_settings(DOTA86_COMMUNITY_ON=True)
class CommunityTests(TestCase):
    def setUp(self):
        self.admin = make_player("chefe")
        self.admin.user.groups.add(Group.objects.get(name=ADMIN_GROUP))
        self.a = client(self.admin)
        self.p = make_player("votante")
        self.c = client(self.p)

    def post(self, c, url, body=None):
        return c.post(f"/api/{url}", body or {}, content_type="application/json")

    def draft(self, kind="text", **extra):
        body = {"title": "Qual?", "kind": kind, "options": [{"label": "A", "alt": "a"}, {"label": "B", "alt": "b"}],
                **extra}
        r = self.post(self.a, "panel/community/polls", body)
        self.assertEqual(r.status_code, 200, r.content)
        return Poll.objects.latest("pk")

    def act(self, poll, action, **body):
        return self.post(self.a, f"panel/community/polls/{poll.pk}/{action}", body)

    def published(self):
        poll = self.draft()
        self.assertEqual(self.act(poll, "publish").status_code, 200)
        poll.refresh_from_db()
        return poll, list(poll.options.order_by("position"))

    def vote(self, poll, option, c=None):
        return self.post(c or self.c, f"community/polls/{poll.pk}/vote", {"option": option.pk})

    def state(self, c=None):
        return (c or self.c).get("/api/community").json()

    def test_one_vote_per_account_and_it_can_change(self):
        poll, (first, second) = self.published()
        for option in (first, first, second):
            self.assertEqual(self.vote(poll, option).status_code, 200)
        self.assertEqual(list(PollVote.objects.values_list("option_id", flat=True)), [second.pk])
        self.assertEqual((poll.closes - poll.published).days, 7)

    def test_partial_only_after_voting_and_everyone_sees_when_closed(self):
        poll, (first, _) = self.published()
        self.vote(poll, first, client(make_player("outro")))
        hidden = self.state()["open"][0]
        self.assertIsNone(hidden["total"])
        self.assertNotIn("votes", hidden["options"][0])
        shown = self.vote(poll, first).json()["open"][0]
        self.assertEqual((shown["total"], shown["options"][0]["votes"], shown["mine"]), (2, 2, first.pk))
        self.assertEqual(self.act(poll, "close").status_code, 200)
        closed = self.state(client(make_player("terceiro")))["closed"][0]
        self.assertEqual((closed["total"], closed["mine"], closed["state"]), (2, None, "closed"))

    def test_expired_closed_and_draft_refuse_votes(self):
        poll, (first, _) = self.published()
        Poll.objects.filter(pk=poll.pk).update(closes=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.vote(poll, first).status_code, 400)
        self.assertEqual(self.state()["closed"][0]["state"], "closed")
        self.assertEqual(self.act(poll, "decide", decision="Fica A").status_code, 200)
        self.assertEqual(self.state()["closed"][0]["decision"], "Fica A")
        hidden = self.draft()
        self.assertEqual(self.vote(hidden, hidden.options.first()).status_code, 404)
        self.assertEqual(self.state()["open"], [])
        self.assertNotIn(hidden.pk, [x["id"] for x in self.state()["closed"]])

    def test_option_from_another_poll_is_refused(self):
        poll, _ = self.published()
        _, (foreign, _) = self.published()
        self.assertEqual(self.vote(poll, foreign).status_code, 400)
        for bad in ("x", True, 10**30):
            r = self.post(self.c, f"community/polls/{poll.pk}/vote", {"option": bad})
            self.assertEqual(r.status_code, 400, bad)

    def test_published_poll_is_not_editable_after_a_vote(self):
        poll, (first, _) = self.published()
        body = {"title": "Outra", "kind": "text", "options": [{"label": "C"}, {"label": "D"}]}
        self.assertEqual(self.post(self.a, f"panel/community/polls/{poll.pk}", body).status_code, 400)
        self.vote(poll, first)
        self.assertEqual(self.act(poll, "unpublish").status_code, 400)
        self.assertEqual(self.act(poll, "delete").status_code, 400)
        self.assertEqual(self.act(poll, "cancel").status_code, 400)          # sem motivo
        self.assertEqual(self.act(poll, "cancel", reason="Erro").status_code, 200)
        out = self.state()["closed"][0]
        self.assertEqual((out["state"], out["cancel_reason"], out["total"]), ("cancelled", "Erro", None))

    def test_option_count_and_pending_count(self):
        for options in ([{"label": "só"}], [{"label": str(i)} for i in range(7)]):
            r = self.post(self.a, "panel/community/polls", {"title": "t", "kind": "text", "options": options})
            self.assertEqual(r.status_code, 400)
        poll, (first, _) = self.published()
        self.assertEqual(self.c.get("/api/me").json()["community"], {"pending": 1, "manage": False})
        self.vote(poll, first)
        self.assertEqual(self.c.get("/api/me").json()["community"]["pending"], 0)
        self.assertTrue(self.a.get("/api/me").json()["community"]["manage"])

    def test_panel_needs_permission(self):
        moderator = make_player("mod")
        moderator.user.groups.add(Group.objects.get(name="Dotinha86 · Moderador"))
        for c in (self.c, client(moderator)):
            self.assertEqual(c.get("/api/panel/community").status_code, 403)
            self.assertEqual(self.post(c, "panel/community/polls").status_code, 403)
            self.assertEqual(self.post(c, "panel/community/notices").status_code, 403)
        self.assertFalse(Poll.objects.exists())

    def test_panel_notices(self):
        r = self.post(self.a, "panel/community/notices", {"title": "Oi", "text": "x", "pinned": True, "days": 2})
        self.assertEqual(r.status_code, 200, r.content)
        n = Notice.objects.get()
        self.assertEqual([x["title"] for x in self.c.get("/api/notices").json()["home"]], ["Oi"])
        bad = {"title": "t", "text": "x", "link": "https://exemplo.com", "link_label": "ir"}
        self.assertEqual(self.post(self.a, "panel/community/notices", bad).status_code, 400)
        self.assertEqual(self.post(self.a, f"panel/community/notices/{n.pk}/end").status_code, 200)
        self.assertEqual(self.c.get("/api/notices").json()["home"], [])
        self.assertEqual(list(CommunityLog.objects.order_by("pk").values_list("action", flat=True)),
                         ["notice_add", "notice_end"])

    def upload(self, option, file, c=None):
        return (c or self.a).post(f"/api/panel/community/options/{option.pk}/image", {"file": file})

    def test_image_is_rewritten_without_metadata(self):
        poll = self.draft("image", card={"kind": "hero", "card_id": "axe"})
        first, second = poll.options.order_by("position")
        self.assertEqual(self.act(poll, "publish").status_code, 400)          # sem imagem
        exif = Image.Exif()
        exif[0x010E] = "segredo"
        self.assertEqual(self.upload(first, picture("JPEG", exif=exif)).status_code, 200)
        data = bytes(PollOption.objects.get(pk=first.pk).image)
        self.assertNotIn(b"segredo", data)
        with Image.open(BytesIO(data)) as img:
            self.assertEqual((img.format, img.size), ("WEBP", (1024, 512)))
        url = f"/api/community/images/{first.pk}"
        self.assertEqual(self.c.get(url).status_code, 404)                    # rascunho: só o painel
        self.assertEqual(self.a.get(url)["Content-Type"], "image/webp")
        self.assertEqual(Client().get(url).status_code, 401)
        # editar o rascunho mantém a imagem da opção que continua
        body = {"title": "Qual?", "kind": "image",
                "options": [{"id": first.pk, "label": "A2", "alt": "a"}, {"id": second.pk, "label": "B", "alt": "b"}]}
        self.assertEqual(self.post(self.a, f"panel/community/polls/{poll.pk}", body).status_code, 200)
        self.assertEqual(self.upload(second, picture()).status_code, 200)
        self.assertEqual(self.act(poll, "publish").status_code, 200)
        self.assertEqual(self.c.get(url).status_code, 200)
        self.assertEqual(self.upload(first, picture()).status_code, 400)      # publicada

    def test_bad_uploads_are_refused(self):
        option = self.draft("image").options.order_by("position").first()
        for file in (SimpleUploadedFile("x.png", b"nada"), SimpleUploadedFile("x.png", b"0" * (900 * 1024 + 1)),
                     picture("GIF"), picture(size=(5000, 4000))):
            r = self.upload(option, file)
            self.assertEqual(r.status_code, 400, r.content)
        self.assertEqual(self.upload(option, picture(), self.c).status_code, 403)
        self.assertEqual(PollOption.objects.get(pk=option.pk).image_hash, "")

    def test_deleting_a_draft_removes_options(self):
        poll = self.draft()
        self.assertEqual(self.act(poll, "delete").status_code, 200)
        self.assertFalse(PollOption.objects.exists())

    def test_deleting_the_account_removes_the_vote(self):
        for name, money in (("apagada", False), ("anonima", True)):
            voter = make_player(name)
            poll, (first, _) = self.published()
            self.vote(poll, first, client(voter))
            if money:
                voter.founder_since = timezone.now()
                voter.save(update_fields=["founder_since"])
            account_delete.delete(voter.pk)
            self.assertFalse(PollVote.objects.filter(poll=poll).exists())


@override_settings(DOTA86_COMMUNITY_ON=False)
class CommunityOffTests(TestCase):
    def test_everything_is_404(self):
        p = make_player("desligada")
        p.user.groups.add(Group.objects.get(name=ADMIN_GROUP))
        c = client(p)
        self.assertIsNone(c.get("/api/me").json()["community"])
        for url in ("community", "panel/community", "community/images/1"):
            self.assertEqual(c.get(f"/api/{url}").status_code, 404, url)
        self.assertEqual(c.post("/api/community/polls/1/vote", {}, content_type="application/json").status_code, 404)
