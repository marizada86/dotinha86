"""Mural da comunidade (PLAN-DOTA86-071), Lote A: envio, ordens, curtidas, moderação e denúncia."""
import uuid
from datetime import timedelta
from io import BytesIO

from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.utils import timezone
from PIL import Image

from . import account_delete
from .models import Player, PlayerBlock, Post, PostImage, PostLike, PostLog, PostReport
from .test_community import picture
from .tests import make_player


def client(p):
    c = Client()
    c.force_login(p.user)
    return c


def player(name, days=10, group=None):
    p = make_player(name)
    Player.objects.filter(pk=p.pk).update(created=timezone.now() - timedelta(days=days))
    if group:
        p.user.groups.add(Group.objects.get(name=f"Dotinha86 · {group}"))
    p.refresh_from_db()
    return p


@override_settings(DOTA86_COMMUNITY_ON=True, DOTA86_POSTS_ON=True)
class PostTests(TestCase):
    def setUp(self):
        self.admin = player("chefe", group="Admin")
        self.a = client(self.admin)
        self.mod = client(player("moderador", group="Moderador"))
        self.author = player("autora")
        self.w = client(self.author)
        self.reader = player("leitor")
        self.r = client(self.reader)

    def post(self, c, url, body=None):
        return c.post(f"/api/{url}", body or {}, content_type="application/json")

    def send(self, c=None, **extra):
        body = {"nonce": str(uuid.uuid4()), "kind": "tip", "title": "Dica", "text": "Compre BKB.", "rules": True, **extra}
        return self.post(c or self.w, "posts/create", body)

    def published(self, c=None, **extra):
        r = self.send(c, **extra)
        self.assertEqual(r.status_code, 200, r.content)
        pk = r.json()["id"]
        self.assertEqual(self.post(self.mod, f"panel/posts/{pk}/approve").status_code, 200)
        return Post.objects.get(pk=pk)

    def feed(self, c=None, **query):
        r = (c or self.r).get("/api/posts", query)
        self.assertEqual(r.status_code, 200, r.content)
        return r.json()

    def ids(self, c=None, **query):
        return [x["id"] for x in self.feed(c, **query)["posts"]]

    def like(self, post, c=None, liked=True):
        return self.post(c or self.r, f"posts/{post.pk}/like", {"liked": liked})

    def test_pending_is_visible_only_to_the_author_until_approved(self):
        pk = self.send().json()["id"]
        self.assertEqual(self.ids(view="new"), [])
        self.assertEqual(self.ids(self.w, view="new"), [])
        mine = self.feed(self.w, view="mine")["posts"][0]
        self.assertEqual((mine["id"], mine["status"]), (pk, "pending"))
        self.assertEqual(self.ids(view="mine"), [])
        self.assertEqual(self.like(Post.objects.get(pk=pk)).status_code, 404)
        self.assertEqual(self.mod.get("/api/panel/posts").json()["waiting"], 1)
        self.post(self.mod, f"panel/posts/{pk}/approve")
        seen = self.feed()["posts"][0]
        self.assertEqual((seen["id"], seen["author"], seen["own"]), (pk, "autora", False))
        self.assertNotIn("status", seen)

    def test_same_request_twice_creates_one_post(self):
        nonce = str(uuid.uuid4())
        first, again = self.send(nonce=nonce), self.send(nonce=nonce)
        self.assertEqual(first.json(), again.json())
        self.assertEqual(Post.objects.count(), 1)

    def test_who_can_post(self):
        young = client(player("novata", days=2))
        self.assertEqual(self.send(young).status_code, 400)
        self.assertFalse(self.feed(young)["can_post"])
        self.assertTrue(self.feed(young)["can_like"])
        self.assertEqual(self.send(rules=False).status_code, 400)
        self.assertFalse(Post.objects.exists())

    def test_bad_content_is_refused(self):
        for extra in ({"title": ""}, {"title": "x" * 61}, {"text": "x" * 601}, {"text": "veja www.exemplo.com"},
                      {"kind": "meme"}, {"text": 5}, {"nonce": "x"}, {"text": "a\x00b"}):
            self.assertEqual(self.send(**extra).status_code, 400, extra)
        self.assertFalse(Post.objects.exists())
        self.assertEqual(self.send(title="  Duas\nlinhas ", text="um\n\n\n\ndois  três").status_code, 200)
        self.assertEqual(Post.objects.values_list("title", "text").get(), ("Duas linhas", "um\n\ndois três"))

    def test_daily_limit_survives_deleting_and_pending_limit(self):
        first = self.send().json()["id"]
        self.assertEqual(self.send().status_code, 200)
        self.assertEqual(self.post(self.w, f"posts/{first}/delete").status_code, 200)
        self.assertEqual(self.send().status_code, 400)
        self.assertEqual(Post.objects.values_list("status", "title", "text").get(pk=first), ("deleted", "", ""))
        Post.objects.update(created=timezone.now() - timedelta(days=2), status="pending")
        self.assertEqual(self.send().status_code, 200)
        self.assertEqual(self.send().status_code, 400)            # já são 3 aguardando análise

    def test_like_once_undo_and_never_own(self):
        post = self.published()
        for _ in range(2):
            self.assertEqual(self.like(post).json(), {"id": post.pk, "liked": True, "likes": 1})
        self.assertEqual(self.like(post, self.w).status_code, 400)
        self.assertEqual(self.like(post, liked="sim").status_code, 400)
        self.assertEqual(self.like(post, liked=False).json()["likes"], 0)
        self.assertFalse(PostLike.objects.exists())

    def test_orders_and_filters(self):
        old = self.published()
        mid = self.published(kind="idea")
        new = self.published(client(player("outra")))
        for fan in (self.r, self.a):
            self.like(old, fan)
        self.like(mid)
        self.assertEqual(self.ids(), [old.pk, mid.pk, new.pk])
        self.assertEqual(self.ids(view="new"), [new.pk, mid.pk, old.pk])
        Post.objects.filter(pk=old.pk).update(published=timezone.now() - timedelta(days=31))
        self.assertEqual(self.ids(), [mid.pk, new.pk])              # saiu do "Em alta"
        self.assertEqual(self.ids(view="top"), [old.pk, mid.pk, new.pk])
        self.assertEqual(self.ids(kind="idea"), [mid.pk])
        self.assertEqual(self.ids(view="answered"), [])
        self.assertEqual(self.r.get("/api/posts", {"view": "x"}).status_code, 400)

    def test_pages(self):
        for i in range(21):
            Post.objects.create(author=self.author, nonce=uuid.uuid4(), kind="tip", title=str(i), text="x",
                                status="published", published=timezone.now() - timedelta(minutes=i))
        first, second = self.feed(view="new"), self.feed(view="new", page=2)
        self.assertEqual((len(first["posts"]), first["more"]), (20, True))
        self.assertEqual((len(second["posts"]), second["more"]), (1, False))

    def test_only_admin_replies_and_moderator_moderates(self):
        post = self.published()
        body = {"status": "done", "text": "Entrou no patch."}
        self.assertEqual(self.post(self.mod, f"panel/posts/{post.pk}/reply", body).status_code, 403)
        self.assertEqual(self.post(self.a, f"panel/posts/{post.pk}/reply", body).status_code, 200)
        reply = self.feed(view="answered")["posts"][0]["reply"]
        self.assertEqual(reply, {"status": "done", "label": "Entrou no jogo", "text": "Entrou no patch."})
        self.assertEqual(self.post(self.a, f"panel/posts/{post.pk}/reply", {"text": "sem situação"}).status_code, 400)
        self.assertEqual(self.r.get("/api/panel/posts").status_code, 403)
        for url in (f"panel/posts/{post.pk}/remove", f"panel/posts/authors/{self.author.pk}/suspend"):
            self.assertEqual(self.post(self.r, url, {"reason": "x"}).status_code, 403)

    def test_reject_and_remove_need_a_reason_and_erase_the_content(self):
        pending = self.send().json()["id"]
        self.assertEqual(self.post(self.mod, f"panel/posts/{pending}/reject").status_code, 400)
        self.assertEqual(self.post(self.mod, f"panel/posts/{pending}/reject", {"reason": "Fora do tema"}).status_code, 200)
        post = self.published()
        self.like(post)
        self.assertEqual(self.post(self.mod, f"panel/posts/{post.pk}/remove", {"reason": "Ofensa"}).status_code, 200)
        self.assertEqual(self.ids(), [])
        mine = {x["id"]: (x["status"], x["reason"], x["text"]) for x in self.feed(self.w, view="mine")["posts"]}
        self.assertEqual(mine, {pending: ("rejected", "Fora do tema", ""), post.pk: ("removed", "Ofensa", "")})
        self.assertFalse(PostLike.objects.exists())
        self.assertEqual(self.post(self.mod, f"panel/posts/{post.pk}/approve").status_code, 400)

    def test_three_reports_hold_the_post(self):
        post = self.published()
        url = f"posts/{post.pk}/report"
        fans = [self.r, self.a, client(player("terceira"))]
        for _ in range(3):
            self.assertEqual(self.post(fans[0], url, {"category": "spam"}).status_code, 200)
        self.post(fans[1], url, {"category": "image"})
        self.assertEqual(self.ids(view="new"), [post.pk])
        self.assertEqual(self.mod.get("/api/panel/posts").json()["queue"][0]["reports"],
                         {"Spam": 1, "Imagem imprópria": 1})
        self.post(fans[2], url, {"category": "other"})
        self.assertEqual(self.ids(view="new"), [])
        self.assertEqual(self.post(fans[2], url, {"category": "other"}).status_code, 200)
        self.assertEqual(self.post(self.mod, f"panel/posts/{post.pk}/approve").status_code, 200)
        self.assertEqual(self.ids(view="new"), [post.pk])
        self.assertEqual(self.mod.get("/api/panel/posts").json()["waiting"], 0)
        self.assertEqual(self.post(self.w, url, {"category": "spam"}).status_code, 400)
        self.assertEqual(self.post(self.r, url, {"category": "x"}).status_code, 400)

    def test_suspended_banned_and_blocked(self):
        post = self.published()
        url = f"panel/posts/authors/{self.author.pk}"
        self.assertEqual(self.post(self.mod, f"{url}/suspend", {"reason": "Spam"}).status_code, 200)
        self.assertEqual(self.send().status_code, 400)
        self.assertEqual(self.ids(), [post.pk])                     # o que já foi aprovado continua
        self.assertEqual(self.post(self.mod, f"{url}/resume", {"reason": "Revisto"}).status_code, 200)
        self.assertEqual(self.send().status_code, 200)
        PlayerBlock.objects.create(blocker=self.reader, blocked=self.author)
        self.assertEqual(self.ids(), [])
        self.assertEqual(self.like(post).status_code, 404)
        self.assertEqual(self.ids(self.a), [post.pk])
        self.author.user.is_active = False
        self.author.user.save(update_fields=["is_active"])
        self.assertEqual(self.ids(self.a), [])

    def test_me_and_log(self):
        self.send()
        self.assertEqual(self.mod.get("/api/me").json()["community"]["posts"], {"moderate": True, "queue": 1})
        self.assertEqual(self.r.get("/api/me").json()["community"]["posts"], {"moderate": False, "queue": 0})
        self.post(self.mod, f"panel/posts/{Post.objects.get().pk}/approve")
        self.assertEqual(list(PostLog.objects.values_list("action", flat=True)), ["approve"])

    def test_deleting_the_account_removes_posts_and_likes(self):
        for name, money in (("apagada", False), ("anonima", True)):
            gone = player(name)
            own = self.published(client(gone))
            other = self.published(client(player(f"fica-{name}")))
            self.like(other, client(gone))
            self.post(client(gone), f"posts/{other.pk}/report", {"category": "spam"})
            if money:
                gone.founder_since = timezone.now()
                gone.save(update_fields=["founder_since"])
            account_delete.delete(gone.pk)
            self.assertFalse(Post.objects.filter(pk=own.pk).exists())
            self.assertFalse(other.likes.exists())
            self.assertEqual(list(PostReport.objects.filter(post=other).values_list("reporter", flat=True)), [None])


@override_settings(DOTA86_COMMUNITY_ON=True, DOTA86_POSTS_ON=True)
class PostImageTests(TestCase):
    def setUp(self):
        self.mod = client(player("moderador", group="Moderador"))
        self.author = player("autora")
        self.w = client(self.author)
        self.r = client(player("leitor"))

    def send(self, file, c=None, **extra):
        body = {"nonce": str(uuid.uuid4()), "kind": "tip", "title": "Dica", "text": "Veja.", "rules": "true",
                "alt": "Tela da Oficina", "file": file, **extra}
        return (c or self.w).post("/api/posts/create", body)

    def moderate(self, pk, action, **body):
        return self.mod.post(f"/api/panel/posts/{pk}/{action}", body, content_type="application/json")

    def test_image_is_rewritten_and_hidden_until_approved(self):
        exif = Image.Exif()
        exif[0x010E] = "segredo"
        r = self.send(picture("JPEG", size=(2400, 1200), exif=exif))
        self.assertEqual(r.status_code, 200, r.content)
        pk = r.json()["id"]
        data = bytes(PostImage.objects.get(post_id=pk).data)
        self.assertNotIn(b"segredo", data)
        with Image.open(BytesIO(data)) as img:
            self.assertEqual((img.format, img.size), ("WEBP", (1600, 800)))
        url = f"/api/posts/{pk}/image"
        self.assertEqual(self.r.get(url).status_code, 404)
        self.assertEqual(Client().get(url).status_code, 401)
        for c in (self.w, self.mod):
            got = c.get(url)
            self.assertEqual((got.status_code, got["Cache-Control"]), (200, "private, no-store"))
        self.assertTrue(self.mod.get("/api/panel/posts").json()["queue"][0]["image"]["url"].startswith(url))
        self.moderate(pk, "approve")
        seen = self.r.get("/api/posts?view=new").json()["posts"][0]["image"]
        self.assertEqual(seen["alt"], "Tela da Oficina")
        got = self.r.get(seen["url"])
        self.assertEqual((got["Content-Type"], got["Cache-Control"]), ("image/webp", "private, max-age=3600"))

    def test_bad_file_or_missing_description_creates_nothing(self):
        for file in (SimpleUploadedFile("x.png", b"nada"), SimpleUploadedFile("x.png", b"0" * (900 * 1024 + 1)),
                     picture("GIF"), picture(size=(4000, 2100))):
            self.assertEqual(self.send(file).status_code, 400)
        self.assertEqual(self.send(picture(), alt="").status_code, 400)
        self.assertEqual(self.send(picture(), rules="false").status_code, 400)
        self.assertFalse(Post.objects.exists())
        self.assertFalse(PostImage.objects.exists())

    def test_image_goes_away_with_the_post_or_the_account(self):
        removed = self.send(picture()).json()["id"]
        self.moderate(removed, "approve")
        self.assertEqual(self.moderate(removed, "remove", reason="Imprópria").status_code, 200)
        self.assertFalse(PostImage.objects.exists())
        self.assertEqual(self.w.get(f"/api/posts/{removed}/image").status_code, 404)
        own = self.send(picture()).json()["id"]
        self.assertEqual(self.w.post(f"/api/posts/{own}/delete", {}, content_type="application/json").status_code, 200)
        self.assertFalse(PostImage.objects.exists())
        Post.objects.all().delete()
        self.send(picture())
        account_delete.delete(self.author.pk)
        self.assertFalse(PostImage.objects.exists())


class PostTextsTests(TestCase):
    def test_manual_and_patch_note_only_with_the_wall_on(self):
        c = client(player("leitora"))
        for on in (False, True):
            with override_settings(DOTA86_COMMUNITY_ON=True, DOTA86_POSTS_ON=on):
                numbers = c.get("/api/manual").json()["numbers"]
                titles = [x["title"] for x in c.get("/api/patch-notes").json()["patches"]]
                self.assertEqual(("posts_on" in numbers, "Mural da comunidade" in titles), (on, on))
        self.assertEqual((numbers["posts_age_days"], numbers["posts_hold"]), (3, 3))


class PostOffTests(TestCase):
    def test_everything_is_404_unless_both_switches_are_on(self):
        c = client(player("desligada", group="Admin"))
        for community, posts in ((False, True), (True, False)):
            with override_settings(DOTA86_COMMUNITY_ON=community, DOTA86_POSTS_ON=posts):
                for url in ("posts", "panel/posts", "posts/1/image"):
                    self.assertEqual(c.get(f"/api/{url}").status_code, 404, url)
                for url in ("posts/create", "posts/1/like", "posts/1/report", "posts/1/delete", "panel/posts/1/approve"):
                    self.assertEqual(c.post(f"/api/{url}", {}, content_type="application/json").status_code, 404, url)
                self.assertNotIn("posts", c.get("/api/me").json()["community"] or {})
