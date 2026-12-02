"""SPEC-DOTA86-018 (parte B): aviso da renovação semanal de Marizetes.

Sem rede: a Central é falsa (substitui `requests.Session.request`). O aviso nunca bloqueia o jogo nem derruba a sessão.
"""
import json
import time
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings

from . import services as S
from . import weekly as WK
from .test_account import CENTRAL, session_client

URL = "https://central.example/api/wallet/weekly-reset"
GOOD = {"enabled": True, "pending": True, "week": "2026-12-10", "next_reset_at": "2026-12-10T03:00:00.000Z",
        "amount": 100, "balance": 100, "previous_balance": 30, "first_time": False}


class FakeResponse:
    def __init__(self, body=b"", status=200):
        self.status_code, self._body = status, body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def iter_content(self, size):
        for i in range(0, len(self._body), size):
            yield self._body[i:i + size]


def reply(value, status=200):
    return FakeResponse(value if isinstance(value, bytes) else json.dumps(value).encode(), status)


def fake_central(response=None, error=None):
    calls = []

    def request(session, method, url, **kwargs):
        calls.append({"method": method, "url": url, **kwargs, "trust_env": session.trust_env})
        if error:
            raise error
        return response
    patcher = patch("requests.Session.request", autospec=True, side_effect=request)
    return patcher, calls


@override_settings(**CENTRAL)
class WeeklyNoticeTests(TestCase):
    def get(self, client, response=None, error=None):
        patcher, calls = fake_central(response, error)
        with patcher:
            r = client.get("/api/wallet/weekly-reset")
        return r, calls

    def test_pending_notice_is_sanitised_and_sent_with_the_server_side_token(self):
        client, _ = session_client()
        r, calls = self.get(client, reply(GOOD))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"pending": True, "week": "2026-12-10", "next_reset_at": "2026-12-10T03:00:00.000Z",
                                    "first_time": False, "amount": 100, "balance": 100})
        self.assertNotIn("previous_balance", r.json())
        self.assertNotIn("token", r.content.decode().lower())
        (c,) = calls
        self.assertEqual((c["method"], c["url"]), ("GET", URL))
        self.assertEqual(c["headers"]["Authorization"], "Bearer token-de-acesso")
        self.assertFalse(c["allow_redirects"])
        self.assertTrue(c["verify"])
        self.assertFalse(c["trust_env"])                                  # sem proxy do ambiente

    def test_first_time_is_passed_through(self):
        client, _ = session_client()
        r, _ = self.get(client, reply({**GOOD, "first_time": True, "balance": 100, "previous_balance": 0}))
        self.assertTrue(r.json()["first_time"])

    def test_nothing_to_show(self):
        client, _ = session_client()
        for body in ({"enabled": True, "pending": False}, {"enabled": False, "pending": False},
                     {**GOOD, "enabled": False}, {**GOOD, "pending": False},
                     {"enabled": True, "pending": False, "starts_week": "2026-12-03"}):
            r, _ = self.get(client, reply(body))
            self.assertEqual(r.json(), {"pending": False}, body)

    def test_any_central_failure_is_no_notice_and_the_session_survives(self):
        client, _ = session_client()
        bad = [reply(GOOD, 401), reply(GOOD, 404), reply(GOOD, 429), reply(GOOD, 500), reply(GOOD, 302),
               reply(b"isto nao e json"), reply([1, 2]), reply(b"x" * (WK.MAX_BODY + 1)),
               reply({**GOOD, "week": "2026-12-10; DROP"}), reply({**GOOD, "week": 20261210}),
               reply({**GOOD, "amount": "100"}), reply({**GOOD, "amount": True}), reply({**GOOD, "balance": -1}),
               reply({**GOOD, "balance": 10 ** 9}), reply({**GOOD, "balance": None}),
               reply({**GOOD, "next_reset_at": "quinta"}), reply({**GOOD, "next_reset_at": None}),
               reply({**GOOD, "first_time": "yes"}), reply({**GOOD, "enabled": "true"})]
        for response in bad:
            r, calls = self.get(client, response)
            self.assertEqual((r.status_code, r.json()), (200, {"pending": False}), response._body[:60])
            self.assertEqual(len(calls), 1)
        r, _ = self.get(client, error=OSError("sem rede"))
        self.assertEqual((r.status_code, r.json()), (200, {"pending": False}))
        self.assertEqual(client.get("/api/me").status_code, 200)          # nunca derruba a sessão

    def test_expired_token_means_no_notice_and_no_call(self):
        client, _ = session_client(token_ttl=-5)
        r, calls = self.get(client, reply(GOOD))
        self.assertEqual(r.json(), {"pending": False})
        self.assertEqual(calls, [])
        self.assertEqual(client.get("/api/me").status_code, 200)

    def test_development_account_and_disabled_federation_make_no_call(self):
        user = get_user_model().objects.create(username="dev")
        S.ensure_player(user)
        client = Client()
        client.force_login(user)
        r, calls = self.get(client, reply(GOOD))
        self.assertEqual((r.json(), calls), ({"pending": False}, []))
        real, _ = session_client()
        with override_settings(FEDERATION_ENABLED=False):
            r, calls = self.get(real, reply(GOOD))
        self.assertEqual((r.json(), calls), ({"pending": False}, []))

    def test_works_with_the_wallet_switched_off(self):
        client, _ = session_client()
        with override_settings(WALLET_ENABLED=False):
            r, calls = self.get(client, reply(GOOD))
        self.assertTrue(r.json()["pending"])
        self.assertEqual(len(calls), 1)

    def test_requires_login(self):
        self.assertEqual(Client().get("/api/wallet/weekly-reset").status_code, 401)
        self.assertEqual(Client().post("/api/wallet/weekly-reset/ack", {"week": "2026-12-10"},
                                       content_type="application/json").status_code, 401)

    def test_notice_is_always_requested_from_the_issuer_origin(self):
        client, _ = session_client()
        with override_settings(OIDC_ISSUER="https://central.example/api/account-auth"):
            _, calls = self.get(client, reply(GOOD))
        self.assertTrue(calls[0]["url"].startswith("https://central.example/"))


@override_settings(**CENTRAL)
class WeeklyAckTests(TestCase):
    def post(self, client, body, response=None, error=None, raw=None):
        patcher, calls = fake_central(response if response is not None else reply({"ok": True}), error)
        with patcher:
            r = client.post("/api/wallet/weekly-reset/ack", raw if raw is not None else body, content_type="application/json")
        return r, calls

    def test_ack_posts_exactly_the_week(self):
        client, _ = session_client()
        r, calls = self.post(client, {"week": "2026-12-10"})
        self.assertEqual(r.json(), {"ok": True})
        (c,) = calls
        self.assertEqual((c["method"], c["url"]), ("POST", URL + "/ack"))
        self.assertEqual(json.loads(c["data"]), {"week": "2026-12-10"})
        self.assertEqual(c["headers"]["Authorization"], "Bearer token-de-acesso")
        self.assertEqual(c["headers"]["Content-Type"], "application/json")

    def test_bad_week_never_reaches_the_central(self):
        client, _ = session_client()
        for body in ({"week": "x"}, {"week": None}, {"week": 20261210}, {"week": "2026-12-10; x"}, {"week": "2026-12-10\n"},
                     {"semana": "2026-12-10"}, {}, ["2026-12-10"]):
            r, calls = self.post(client, body)
            self.assertEqual((r.status_code, r.json(), calls), (200, {"ok": False}, []), body)
        r, calls = self.post(client, None, raw="isto não é json")
        self.assertEqual((r.status_code, r.json(), calls), (200, {"ok": False}, []))

    def test_central_failure_is_not_an_error_for_the_player(self):
        client, _ = session_client()
        for response in (reply({"ok": True}, 404), reply({"ok": True}, 429), reply({"ok": False}), reply(b"lixo"), reply([1])):
            r, _ = self.post(client, {"week": "2026-12-10"}, response)
            self.assertEqual((r.status_code, r.json()), (200, {"ok": False}))
        r, _ = self.post(client, {"week": "2026-12-10"}, error=OSError("sem rede"))
        self.assertEqual((r.status_code, r.json()), (200, {"ok": False}))
        self.assertEqual(client.get("/api/me").status_code, 200)

    def test_expired_token_and_development_account_make_no_call(self):
        client, _ = session_client(token_ttl=-5)
        r, calls = self.post(client, {"week": "2026-12-10"})
        self.assertEqual((r.json(), calls), ({"ok": False}, []))
        user = get_user_model().objects.create(username="dev2")
        S.ensure_player(user)
        dev = Client()
        dev.force_login(user)
        r, calls = self.post(dev, {"week": "2026-12-10"})
        self.assertEqual((r.json(), calls), ({"ok": False}, []))

    def test_ack_is_post_only(self):
        client, _ = session_client()
        self.assertEqual(client.get("/api/wallet/weekly-reset/ack").status_code, 405)
