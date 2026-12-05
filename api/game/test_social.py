from unittest.mock import patch

from django.test import Client, TestCase
from django.utils import timezone

from . import account_delete
from .models import Friendship, PlayerBlock, ProfilePreference, Rating
from .tests import make_player


class SocialTests(TestCase):
    def setUp(self):
        self.ana = make_player("ana", nick="Ana")
        self.bia = make_player("bia", nick="Bia")
        self.third = make_player("terceiro", nick="Terceiro")
        self.client.force_login(self.ana.user)

    def change(self, action, **target):
        return self.client.post("/api/friends/change", {"action": action, **target}, content_type="application/json")

    def privacy(self, visibility):
        return self.client.post("/api/profile/privacy/set", {"visibility": visibility}, content_type="application/json")

    def become_friends(self):
        self.assertEqual(self.change("request", nick="bIa").status_code, 200)
        self.client.force_login(self.bia.user)
        self.assertEqual(self.change("accept", target_id=self.ana.pk).status_code, 200)

    def test_public_profile_allowlist_and_ranking_respect_privacy(self):
        self.bia.user.email = "private@example.com"
        self.bia.user.save(update_fields=["email"])
        Rating.objects.create(player=self.bia, rating=15, wins=2)
        path = "/api/profile/player/Bia"
        self.assertEqual(Client().get(path).status_code, 401)
        profile = self.client.get(path).json()
        self.assertEqual(set(profile), {"nick", "title", "founder", "ranked", "achievements"})
        self.assertEqual(profile["ranked"]["wins"], 2)
        self.become_friends()
        self.assertEqual(self.privacy("friends").status_code, 200)
        self.client.force_login(self.third.user)
        hidden = self.client.get(path)
        self.assertEqual(hidden.status_code, 404)
        self.assertEqual(hidden.json(), self.client.get("/api/profile/player/Inexistente").json())
        row = self.client.get("/api/pvp/ranking").json()["top"][0]
        self.assertEqual(row, {"pos": 1, "name": "Perfil reservado", "hidden": True, "me": False})
        self.client.force_login(self.ana.user)
        self.assertEqual(self.client.get(path).status_code, 200)
        self.assertEqual(self.client.get("/api/pvp/ranking").json()["top"][0]["profile_nick"], "Bia")
        self.client.force_login(self.bia.user)
        self.assertEqual(self.privacy("private").status_code, 200)
        self.client.force_login(self.ana.user)
        self.assertEqual(self.client.get(path).status_code, 404)

    def test_pair_permissions_and_mutual_block(self):
        self.assertEqual(self.change("request", nick="Bia").status_code, 200)
        self.assertEqual(self.change("request", nick="Bia").status_code, 400)
        self.assertEqual(self.change("accept", target_id=self.bia.pk).status_code, 400)
        self.client.force_login(self.bia.user)
        self.assertEqual(self.client.get("/api/friends").json()["incoming"], [{"id": self.ana.pk, "nick": "Ana"}])
        self.assertEqual(self.change("accept", target_id=self.ana.pk).status_code, 200)
        self.assertEqual(self.change("block", target_id=self.ana.pk).status_code, 200)
        self.assertEqual(self.client.get("/api/profile/player/Ana").status_code, 404)
        self.client.force_login(self.ana.user)
        self.assertEqual(self.client.get("/api/profile/player/Bia").status_code, 404)
        self.assertEqual(self.client.get("/api/friends").json(), {"friends": [], "incoming": [], "outgoing": [], "blocked": []})
        self.assertEqual(self.change("request", nick="Bia").json(), self.change("request", nick="Inexistente").json())
        self.client.force_login(self.bia.user)
        self.assertEqual(self.change("unblock", target_id=self.ana.pk).status_code, 200)
        self.assertEqual(self.client.get("/api/profile/player/Ana").status_code, 200)
        self.assertEqual(self.client.get("/api/friends").json()["friends"], [])

    def test_decline_cancel_remove_and_daily_limit(self):
        self.become_friends()
        self.assertEqual(self.change("remove", target_id=self.ana.pk).status_code, 200)
        self.client.force_login(self.ana.user)
        with patch("game.social.MAX_DAILY_REQUESTS", 1):
            self.assertEqual(self.change("request", nick="Terceiro").status_code, 400)
        self.assertEqual(self.change("request", nick="Terceiro").status_code, 200)
        self.assertEqual(self.change("cancel", target_id=self.third.pk).status_code, 200)
        self.client.force_login(self.bia.user)
        self.assertEqual(self.change("request", nick="Terceiro").status_code, 200)
        self.client.force_login(self.third.user)
        self.assertEqual(self.change("decline", target_id=self.bia.pk).status_code, 200)
        self.assertFalse(Friendship.objects.exclude(status=Friendship.Status.CLOSED).exists())

    def test_financial_account_anonymization_removes_social_records(self):
        self.become_friends()
        self.privacy("friends")
        self.change("block", target_id=self.third.pk)
        self.bia.founder_since = timezone.now()
        self.bia.save(update_fields=["founder_since"])
        self.assertEqual(account_delete.delete(self.bia.pk)["modo"], "anonimizar")
        self.assertFalse(Friendship.objects.exists())
        self.assertFalse(PlayerBlock.objects.exists())
        self.assertFalse(ProfilePreference.objects.exists())
