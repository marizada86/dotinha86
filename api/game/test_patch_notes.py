"""Patch notes no Início e os três planos do DOTA86+ na tela (PLAN-DOTA86-024 F0)."""
import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings

from . import patch_notes as PN
from . import services as S


def login():
    user = get_user_model().objects.create(username="leitor_patch")
    p = S.ensure_player(user)
    c = Client()
    c.force_login(user)
    return p, c


def post(c, path, body):
    return c.post(path, data=json.dumps(body), content_type="application/json")


class PatchNotesFileTests(TestCase):
    def test_shipped_file_is_valid_and_newest_first(self):
        patches = PN.load()
        self.assertTrue(patches, "data/patch_notes.json precisa existir e ser válido")
        for p in patches:
            self.assertTrue(p["items"])
            self.assertTrue(all(i["kind"] in PN.KINDS for i in p["items"]))

    def test_validate_rejects_bad_files(self):
        good = {"version": "a", "date": "2026-01-01", "title": "t", "items": [{"kind": "novidade", "text": "x"}]}
        self.assertEqual(PN.validate({"patches": [good]})[0]["version"], "a")
        for bad in (
            {"patches": [{**good, "items": []}]},
            {"patches": [{**good, "items": [{"kind": "outro", "text": "x"}]}]},
            {"patches": [{**good, "items": [{"kind": "novidade", "text": ""}]}]},
            {"patches": [{**good, "version": "tem espaço"}]},
            {"patches": [good, good]},                       # versão repetida
            {"patches": [{**good, "title": " "}]},
            {"patches": "x"},
        ):
            with self.assertRaises(ValueError):
                PN.validate(bad)


class PatchNotesApiTests(TestCase):
    def test_new_player_sees_the_latest_as_unseen_then_marks_it(self):
        p, c = login()
        st = c.get("/api/patch-notes").json()
        self.assertTrue(st["unseen"])
        self.assertEqual(st["latest"], st["patches"][0]["version"])
        r = post(c, "/api/patch-notes", {"seen": st["latest"]})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.json()["unseen"])
        p.refresh_from_db()
        self.assertEqual(p.patch_seen, st["latest"])
        self.assertFalse(c.get("/api/patch-notes").json()["unseen"])

    def test_unknown_version_is_refused_and_login_is_required(self):
        _, c = login()
        self.assertEqual(post(c, "/api/patch-notes", {"seen": "nao-existe"}).status_code, 400)
        self.assertEqual(post(c, "/api/patch-notes", {}).status_code, 400)
        self.assertEqual(Client().get("/api/patch-notes").status_code, 401)

    def test_a_newer_patch_is_unseen_again(self):
        p, c = login()
        p.patch_seen = "uma-versao-antiga"
        p.save(update_fields=["patch_seen"])
        self.assertTrue(c.get("/api/patch-notes").json()["unseen"])


class PlansOnScreenTests(TestCase):
    def test_wallet_lists_all_three_plans_and_marks_what_is_for_sale(self):
        _, c = login()
        with override_settings(WALLET_BUNDLES_ENABLED=False):
            plans = c.get("/api/wallet").json()["plans"]
        self.assertEqual(sorted(p["months"] for p in plans.values()), [1, 3, 6])
        self.assertEqual({k: v["price"] for k, v in plans.items()}, {"dota86_vip": 3, "dota86_vip_3m": 9, "dota86_vip_6m": 18})
        self.assertTrue(all(v["price"] == v["full_price"] for v in plans.values()))          # sem desconto
        self.assertEqual({k for k, v in plans.items() if v["available"]}, {"dota86_vip"})   # pacotes escondidos até a Central vender
        with override_settings(WALLET_BUNDLES_ENABLED=True):
            plans = c.get("/api/wallet").json()["plans"]
        self.assertTrue(all(v["available"] for v in plans.values()))


class MarketFeedPatchTests(TestCase):
    """A nota do Feed de drops só aparece com o Feed e o Mercado ligados (PLAN-DOTA86-080)."""

    VERSION = "2026-12-09.3"

    def versions(self, c):
        return [p["version"] for p in c.get("/api/patch-notes").json()["patches"]]

    def test_the_patch_follows_the_feed_switch(self):
        p, c = login()
        with self.settings(DOTA86_MARKET_FEED_ON=False, DOTA86_MARKET_ENABLED=True):
            self.assertNotIn(self.VERSION, self.versions(c))
        with self.settings(DOTA86_MARKET_FEED_ON=True, DOTA86_MARKET_ENABLED=False):
            self.assertNotIn(self.VERSION, self.versions(c))
        with self.settings(DOTA86_MARKET_FEED_ON=True, DOTA86_MARKET_ENABLED=True):
            self.assertIn(self.VERSION, self.versions(c))


class CombatV2PatchTests(TestCase):
    """A nota e a seção do Manual do combate novo só aparecem com a chave ligada (PLAN-DOTA86-075)."""

    VERSION = "2026-12-09.1"

    def versions(self, c):
        return [p["version"] for p in c.get("/api/patch-notes").json()["patches"]]

    def test_the_patch_follows_the_combat_switch(self):
        from unittest import mock

        from dota86 import rules as R
        p, c = login()
        with mock.patch.object(R, "COMBAT_V2", False):
            self.assertNotIn(self.VERSION, self.versions(c))
            self.assertNotIn("combat_v2_on", c.get("/api/manual").json()["numbers"])
        with mock.patch.object(R, "COMBAT_V2", True):
            self.assertIn(self.VERSION, self.versions(c))
            self.assertEqual(c.get("/api/manual").json()["numbers"]["combat_v2_on"], 1)
