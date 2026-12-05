from datetime import timedelta
from uuid import uuid4

from django.contrib.auth.models import Group, Permission
from django.test import Client, TestCase
from django.utils import timezone

from .models import ChatMessage, ChatModerationLog, ChatReport
from .tests import make_player


class ModerationPanelTests(TestCase):
    url = "/api/moderation/reports"

    def setUp(self):
        self.player = make_player("ordinary", playtester=True)
        self.observer = make_player("observer")
        self.reviewer = make_player("reviewer")
        self.second_reviewer = make_player("second-reviewer")
        group = Group.objects.create(name="Moderadores")
        view, change = [Permission.objects.get(content_type__app_label="game", codename=f"{action}_chatreport")
                        for action in ("view", "change")]
        group.permissions.add(view, change)
        self.reviewer.user.groups.add(group)
        self.second_reviewer.user.groups.add(group)
        self.observer.user.user_permissions.add(view)
        self.message = ChatMessage.objects.create(author=self.player, body="Mensagem de ensaio", nonce=uuid4())
        self.report = ChatReport.objects.create(message=self.message, reporter=self.observer, category="spam")
        self.detail = f"{self.url}/{self.report.pk}"

    def review(self, action="dismiss", reason="Mensagem de teste"):
        return self.client.post(f"{self.detail}/review", {"action": action, "reason": reason},
                                content_type="application/json")

    def test_permissions_cover_menu_queue_detail_and_review(self):
        self.assertEqual(self.client.get(self.url).status_code, 401)
        self.client.force_login(self.player.user)
        self.assertEqual(self.client.get("/api/me").json()["moderation"], {"view": False, "review": False})
        self.assertEqual(self.client.get(self.url).status_code, 403)
        self.assertEqual(self.client.get(self.detail).status_code, 403)
        self.assertEqual(self.review().status_code, 403)
        self.client.force_login(self.observer.user)
        self.assertEqual(self.client.get("/api/me").json()["moderation"], {"view": True, "review": False})
        queue = self.client.get(self.url).json()
        self.assertEqual([report["id"] for report in queue["reports"]], [self.report.pk])
        self.assertNotIn("content", queue["reports"][0])
        self.assertEqual(self.client.get(self.detail).json()["content"], "Mensagem de ensaio")
        self.assertEqual(self.review().status_code, 403)
        self.client.force_login(self.reviewer.user)
        self.assertEqual(self.client.get("/api/me").json()["moderation"], {"view": True, "review": True})
        self.assertEqual(self.client.get(f"{self.url}/9999").status_code, 404)
        self.assertEqual(self.review(reason=" ").status_code, 400)
        self.assertEqual(self.review(action="suspend").status_code, 400)
        self.assertFalse(ChatModerationLog.objects.exists())

    def test_closed_case_retains_audited_decision_and_rejects_second_review(self):
        self.client.force_login(self.reviewer.user)
        result = self.review().json()
        self.assertEqual(result["status"], "dismissed")
        self.assertEqual(result["history"][0]["actor"], "reviewer")
        self.assertEqual(result["history"][0]["reason"], "Mensagem de teste")
        self.client.force_login(self.second_reviewer.user)
        self.assertEqual(self.review(action="hide").status_code, 409)
        self.assertEqual(self.client.get(self.url).json()["total"], 0)
        self.assertEqual(self.client.get(f"{self.url}?status=dismissed").json()["total"], 1)
        self.assertEqual(self.client.get(self.detail).json()["content"], "Mensagem de ensaio")
        self.assertEqual(ChatModerationLog.objects.count(), 1)

    def test_hide_audits_all_related_cases_and_keeps_history_after_message_removal(self):
        related = ChatReport.objects.create(message=self.message, reporter=self.player, category="other")
        self.client.force_login(self.reviewer.user)
        result = self.review(action="hide").json()
        self.assertEqual(result["status"], "resolved")
        self.assertIsNone(result["content"])
        self.message.delete()
        detail = self.client.get(f"{self.url}/{related.pk}").json()
        self.assertEqual(detail["status"], "resolved")
        self.assertEqual(detail["history"][0]["action"], "hide")
        self.assertIsNone(detail["content"])

    def test_expired_text_is_unavailable_and_decision_requires_csrf(self):
        ChatMessage.objects.filter(pk=self.message.pk).update(created=timezone.now() - timedelta(days=31))
        self.client.force_login(self.reviewer.user)
        self.assertIsNone(self.client.get(self.detail).json()["content"])
        self.assertEqual(self.review(action="hide").status_code, 400)
        strict_client = Client(enforce_csrf_checks=True)
        strict_client.force_login(self.reviewer.user)
        self.assertEqual(strict_client.post(f"{self.detail}/review", {"action": "dismiss", "reason": "Teste"},
                                           content_type="application/json").status_code, 403)
        self.assertEqual(self.review().status_code, 200)
