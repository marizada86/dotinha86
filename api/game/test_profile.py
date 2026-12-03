"""Perfil básico (SPEC-DOTA86-039, B-010b): e-mail só mascarado."""
from django.test import Client, SimpleTestCase, TestCase

from .profile import mask_email
from .tests import make_player

EMAIL = "capitao.secreto@exemplo.com"


class MaskTests(SimpleTestCase):
    def test_mask(self):
        self.assertEqual(mask_email(EMAIL), "c***@exemplo.com")
        self.assertEqual(mask_email("a@b.co"), "a***@b.co")
        for bad in ("", None, "sem-arroba", "@dominio.com", "alguem@"):
            self.assertIsNone(mask_email(bad), bad)


class ProfileTests(TestCase):
    def test_full_email_never_leaves(self):
        p = make_player("perfil")
        p.user.email = EMAIL
        p.user.save()
        c = Client()
        c.force_login(p.user)
        self.assertEqual(c.get("/api/profile").json(), {"email": "c***@exemplo.com"})
        for url in ("/api/profile", "/api/me", "/api/pvp/ranking"):
            self.assertNotIn("capitao.secreto", c.get(url).content.decode(), url)

    def test_no_email_and_needs_login(self):
        c = Client()
        c.force_login(make_player("perfil2").user)
        self.assertEqual(c.get("/api/profile").json(), {"email": None})
        self.assertEqual(Client().get("/api/profile").status_code, 401)
