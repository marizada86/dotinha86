from datetime import timedelta
from io import StringIO
from uuid import uuid4

from django.core.management import call_command
from django.test import Client, TestCase
from django.utils import timezone

from . import account_delete
from .models import ChatMention, ChatMessage, ChatModerationLog, ChatReport
from .tests import make_player


class ChatPilotTests(TestCase):
    def setUp(self):
        self.ana = make_player("chatana", nick="Ana")
        self.bia = make_player("chatbia", nick="Bia")
        self.cai = make_player("chatcai", nick="Caio")
        self.outsider = make_player("chatout", nick="Fora")
        for player in (self.ana, self.bia, self.cai):
            self.mod("invite", player.nick)

    def mod(self, action, subject=None):
        out = StringIO()
        args = [action] if subject is None else [action, str(subject)]
        call_command("chat_moderation", *args, actor="dono", reason="teste", stdout=out)
        return out.getvalue()

    def use(self, player):
        self.client.force_login(player.user)

    def post(self, path, **data):
        return self.client.post(f"/api/chat/{path}", data, content_type="application/json")

    def send(self, text, **data):
        return self.post("send", **{"message": text, "nonce": str(uuid4()), **data})

    def test_invite_is_required_for_read_and_write(self):
        self.assertEqual(Client().get("/api/chat/feed").status_code, 401)
        self.use(self.outsider)
        self.assertEqual(self.client.get("/api/chat/status").json(), {"available": False, "unread": 0})
        for endpoint in ("feed", "activity", "suggestions?q=A"):
            self.assertEqual(self.client.get(f"/api/chat/{endpoint}").status_code, 403)
        self.assertEqual(self.send("Olá").status_code, 403)
        self.use(self.ana)
        self.assertEqual(self.client.get("/api/chat/suggestions?q=B").json(), {"nicks": ["Bia"]})
        self.assertEqual(self.client.get("/api/chat/suggestions?q=F").json(), {"nicks": []})
        self.mod("revoke", "Ana")
        self.assertEqual(self.client.get("/api/chat/feed").status_code, 403)

    def test_reply_mention_notification_and_block(self):
        self.use(self.ana)
        original = self.send("Olá pessoal").json()["id"]
        self.use(self.bia)
        response = self.send("Oi @Ana", reply_to=original)
        self.assertEqual(response.status_code, 200, response.json())
        reply = response.json()["id"]
        self.use(self.cai)
        self.assertEqual(self.send("Cheguei").status_code, 200)
        self.use(self.ana)
        activities = self.client.get("/api/chat/activity").json()
        self.assertEqual(activities["unread"], 1)  # mesma mensagem é resposta e marcação
        self.assertEqual(activities["replies"][0]["reply"]["id"], original)
        self.assertEqual(activities["mentions"][0]["id"], reply)
        self.assertEqual(self.post("silence", message_id=reply, muted=True).status_code, 200)
        self.assertEqual(self.client.get("/api/chat/activity").json()["unread"], 0)
        self.assertEqual(self.post("silence", message_id=reply, muted=False).status_code, 200)
        self.assertEqual(self.post("seen", through=reply).status_code, 200)
        self.assertEqual(self.client.get("/api/chat/status").json()["unread"], 0)
        self.assertEqual(self.post("block", message_id=reply).status_code, 200)
        checked = self.client.get(f"/api/chat/feed?check={original},{reply}").json()["checked"]
        self.assertEqual([message["id"] for message in checked], [original])
        self.assertEqual(self.client.get("/api/chat/activity").json()["mentions"], [])
        self.use(self.bia)
        blocked_quote = self.client.get(f"/api/chat/feed?check={reply}").json()["checked"][0]
        self.assertIsNone(blocked_quote["reply"])

    def test_slow_mode_retry_filter_and_moderator_pause(self):
        self.use(self.ana)
        for invalid in ("https://example.com", "www.example.com", "x" * 201, "CARALHO"):
            self.assertEqual(self.send(invalid).status_code, 400, invalid)
        nonce = str(uuid4())
        first = self.send("Vamos falar no canal", nonce=nonce)
        self.assertEqual(first.status_code, 200, first.json())
        self.assertEqual(self.send("Vamos falar no canal", nonce=nonce).json(), first.json())
        self.assertEqual(ChatMessage.objects.count(), 1)
        self.assertEqual(self.send("Outro texto").status_code, 400)
        self.use(self.bia)
        self.mod("pause")
        self.assertEqual(self.send("Canal pausado").status_code, 400)
        self.mod("open")
        self.mod("suspend", "Bia")
        self.assertEqual(self.send("Conta suspensa").status_code, 400)
        self.mod("resume", "Bia")
        self.assertEqual(self.send("Pronto").status_code, 200)

    def test_history_and_incremental_pages_do_not_repeat_messages(self):
        self.use(self.ana)
        messages = ChatMessage.objects.bulk_create([
            ChatMessage(author=self.bia, nonce=uuid4(), body=f"Mensagem {index}") for index in range(35)
        ])
        latest = self.client.get("/api/chat/feed").json()
        self.assertTrue(latest["has_older"])
        self.assertEqual([m["id"] for m in latest["messages"]], [m.pk for m in messages[5:]])
        older = self.client.get(f"/api/chat/feed?before={messages[5].pk}").json()
        self.assertFalse(older["has_older"])
        self.assertEqual([m["id"] for m in older["messages"]], [m.pk for m in messages[:5]])
        after = self.client.get(f"/api/chat/feed?after={messages[32].pk}&check={messages[32].pk}").json()
        self.assertEqual([m["id"] for m in after["checked"]], [messages[32].pk])
        self.assertEqual([m["id"] for m in after["messages"]], [m.pk for m in messages[33:]])

    def test_report_moderation_and_retention(self):
        self.use(self.ana)
        original = self.send("Mensagem original").json()["id"]
        self.use(self.bia)
        response = self.send("Resposta", reply_to=original).json()["id"]
        for _ in range(2):
            self.assertEqual(self.post("report", message_id=original, category="spam").status_code, 200)
        case = ChatReport.objects.get()
        self.assertIn("Mensagem original", self.mod("queue"))
        self.mod("pin", original)
        self.assertEqual(self.client.get("/api/chat/feed").json()["pinned"]["id"], original)
        self.mod("hide", case.pk)
        self.assertEqual(ChatReport.objects.get().status, "resolved")
        self.assertTrue(ChatModerationLog.objects.filter(actor="dono", action="hide", reason="teste").exists())
        feed = self.client.get("/api/chat/feed").json()
        self.assertIsNone(feed["pinned"])
        self.assertEqual([m["id"] for m in feed["messages"]], [response])
        self.assertIsNone(feed["messages"][0]["reply"])
        self.assertEqual(ChatMessage.objects.get(pk=original).body, "")
        self.use(self.cai)
        self.post("report", message_id=response, category="other")
        pending = ChatReport.objects.get(status="pending")
        ChatMessage.objects.update(created=timezone.now() - timedelta(days=31))
        self.assertIn("Conteúdo indisponível", self.mod("queue"))
        self.mod("purge")
        pending.refresh_from_db()
        self.assertIsNone(pending.message_id)
        self.assertEqual(ChatMessage.objects.count(), 0)
        self.mod("dismiss", pending.pk)
        self.assertEqual(ChatReport.objects.get(pk=pending.pk).status, "dismissed")

    def test_anonymized_account_drops_messages_and_mention_identity(self):
        self.use(self.ana)
        self.send("Oi @Bia")
        self.bia.founder_since = timezone.now()
        self.bia.save(update_fields=["founder_since"])
        self.use(self.bia)
        self.send("Olá")
        self.assertEqual(ChatMention.objects.count(), 1)
        account_delete.delete(self.bia.pk)
        self.assertFalse(ChatMessage.objects.filter(author=self.bia).exists())
        self.assertFalse(ChatMention.objects.filter(recipient=self.bia).exists())
