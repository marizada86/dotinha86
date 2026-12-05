from django.contrib.auth.models import Group, Permission
from django.test import TestCase, override_settings

from .account_roles import GROUPS
from .models import AccountRoleChange, FederatedIdentity
from .tests import make_player


class AccountRoleTests(TestCase):
    url = "/api/panel/accounts"

    def setUp(self):
        self.admin = make_player("panel-admin")
        self.admin.user.groups.add(Group.objects.get(name=GROUPS["admin"]))
        self.target = make_player("panel-player", nick="Alvo")
        self.detail = f"{self.url}/{self.target.pk}"

    def change(self, roles, previous=(), player=None):
        path = self.detail if player is None else f"{self.url}/{player.pk}"
        return self.client.post(f"{path}/roles", {"previous": list(previous), "roles": list(roles), "reason": "Ensaio de acesso"},
                                content_type="application/json")

    def test_admin_assigns_roles_and_revokes_them_for_an_existing_session(self):
        self.client.force_login(self.admin.user)
        self.assertTrue(self.client.get("/api/me").json()["manage_panel_accounts"])
        self.assertEqual(self.client.get(f"{self.url}?q=alvo").json()["accounts"], [{"id": self.target.pk, "nick": "Alvo"}])
        result = self.change(["moderator", "operator"])
        self.assertEqual(result.status_code, 200, result.content)
        self.assertEqual(result.json()["history"][0]["actor_id"], self.admin.user_id)
        self.assertEqual(result.json()["roles"], ["moderator", "operator"])
        target_client = self.client_class()
        target_client.force_login(self.target.user)
        self.assertEqual(target_client.get("/api/moderation/reports").status_code, 200)
        self.assertEqual(target_client.get("/api/pilot/operations").status_code, 200)
        self.assertEqual(target_client.get(self.url).status_code, 403)
        self.assertEqual(self.change([], previous=["moderator", "operator"]).status_code, 200)
        self.assertEqual(target_client.get("/api/moderation/reports").status_code, 403)
        self.assertEqual(target_client.get("/api/pilot/operations").status_code, 403)

    def test_grant_admin_protect_root_and_self_and_reject_stale_changes(self):
        self.client.force_login(self.target.user)
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.change(["admin"]).status_code, 403)
        self.client.force_login(self.admin.user)
        self.assertEqual(self.change(["moderator"], player=self.admin, previous=["admin"]).status_code, 403)
        root = make_player("root")
        root.user.is_superuser = True
        root.user.save(update_fields=["is_superuser"])
        self.assertEqual(self.change([], player=root).status_code, 403)
        self.assertEqual(self.change(["superuser"]).status_code, 400)
        self.assertEqual(self.change(["admin"]).status_code, 200)
        self.assertEqual(self.change(["operator"]).status_code, 409)
        self.assertEqual(self.change(["admin"], previous=["admin"]).status_code, 200)
        self.assertEqual(AccountRoleChange.objects.count(), 1)
        self.client.force_login(self.target.user)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertEqual(self.client.get("/api/moderation/reports").status_code, 200)
        self.assertEqual(self.client.get("/api/pilot/operations").status_code, 200)

    @override_settings(DEBUG=True)
    def test_playtest_local_and_central_ownership_and_external_grants(self):
        self.client.force_login(self.admin.user)
        result = self.change(["playtester"])
        self.assertEqual(result.status_code, 200)
        self.target.refresh_from_db()
        self.assertTrue(self.target.playtester)
        FederatedIdentity.objects.create(user=self.target.user, issuer="https://central.example", subject="pilot-test")
        external = Permission.objects.get(content_type__app_label="game", codename="view_pilotoperation")
        self.target.user.user_permissions.add(external)
        report = self.client.get(self.detail).json()
        self.assertEqual(report["playtest_source"], "central")
        self.assertEqual(report["roles"], [])
        self.assertEqual(report["external_roles"], ["operator"])
        self.assertEqual(self.change(["playtester"]).status_code, 400)
        result = self.change(["moderator"])
        self.assertTrue(result.json()["playtester"])
        self.assertEqual(result.json()["external_roles"], ["operator"])
