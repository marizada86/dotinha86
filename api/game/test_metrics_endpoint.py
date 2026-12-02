"""Endpoint de métricas agregadas (GET /api/internal/metrics/v1): auth, erros, envelope e privacidade (Lote A)."""
import json
from datetime import timedelta, timezone as dt_timezone

from django.apps import apps
from django.contrib.auth import get_user_model
from django.db.migrations.recorder import MigrationRecorder
from django.test import Client, TestCase, override_settings
from django.utils import timezone

from . import metrics as M
from . import services as S
from .models import Deck, StateSnapshot

TOKEN = "k" * 40
URL = "/api/internal/metrics/v1"
FORBIDDEN_KEYS = {"email", "nick", "username", "token", "secret", "password", "ip", "player_id", "account_id",
                  "user_id", "name"}


def bearer(token=TOKEN):
    return {"HTTP_AUTHORIZATION": f"Bearer {token}"}


def keys_of(value):
    """Todas as chaves de um JSON, em qualquer nível."""
    if isinstance(value, dict):
        for k, v in value.items():
            yield k
            yield from keys_of(v)
    elif isinstance(value, list):
        for v in value:
            yield from keys_of(v)


@override_settings(METRICS_TOKEN=TOKEN, METRICS_ENV="dev", METRICS_BUILD_ID="")
class MetricsEndpointTests(TestCase):
    def day(self, delta=-1):
        return (timezone.localdate() + timedelta(days=delta)).isoformat()

    def get(self, query="", **extra):
        return self.client.get(f"{URL}?{query}" if query else URL, **extra)

    # --- desligado, auth e parâmetros -------------------------------------------------------------------------

    @override_settings(METRICS_TOKEN="")
    def test_disabled_without_token_even_with_a_header(self):
        for extra in ({}, bearer("qualquer-coisa")):
            r = self.get(f"day={self.day()}&env=dev", **extra)
            self.assertEqual((r.status_code, r.json()), (503, {"ok": False, "code": "disabled"}))

    def test_unauthorized_without_or_with_wrong_credentials(self):
        q = f"day={self.day()}&env=dev"
        for extra in ({}, bearer("x" * 40), bearer(TOKEN[:-1]), bearer(TOKEN + "a"),
                      {"HTTP_AUTHORIZATION": f"Basic {TOKEN}"}, {"HTTP_AUTHORIZATION": "Bearer"},
                      {"HTTP_AUTHORIZATION": TOKEN}):
            r = self.get(q, **extra)
            self.assertEqual((r.status_code, r.json()), (401, {"ok": False, "code": "unauthorized"}), extra)

    def test_token_in_the_url_is_not_accepted(self):
        r = self.get(f"day={self.day()}&env=dev&token={TOKEN}")
        self.assertEqual(r.status_code, 401)

    def test_player_session_is_not_enough(self):
        user = get_user_model().objects.create(username="jogador_metricas")
        S.ensure_player(user)
        c = Client()
        c.force_login(user)
        r = c.get(f"{URL}?day={self.day()}&env=dev")
        self.assertEqual(r.status_code, 401)

    def test_bad_day(self):
        future = (timezone.localdate() + timedelta(days=1)).isoformat()
        for q in ("", "env=dev", "day=", "day=2026-13-01&env=dev", "day=2026-02-30&env=dev", "day=2026-12-2&env=dev",
                  "day=02/12/2026&env=dev", "day=ontem&env=dev", f"day={future}&env=dev", "day=2026-12-02T00:00:00&env=dev"):
            r = self.get(q, **bearer())
            self.assertEqual((r.status_code, r.json()), (400, {"ok": False, "code": "bad_day"}), q)

    def test_bad_env_and_env_of_other_deployment(self):
        for env in ("production", "", "DEV", "staging", "prod"):
            r = self.get(f"day={self.day()}&env={env}", **bearer())
            self.assertEqual((r.status_code, r.json()["code"]), (400, "bad_env"), env)

    def test_only_get(self):
        for method in ("post", "put", "delete", "patch"):
            r = getattr(self.client, method)(f"{URL}?day={self.day()}&env=dev", **bearer())
            self.assertEqual(r.status_code, 405, method)

    def test_no_redirect_for_the_documented_url(self):
        r = self.get(f"day={self.day()}&env=dev", **bearer())
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.has_header("Location"))

    # --- envelope ----------------------------------------------------------------------------------------------

    def test_envelope_shape(self):
        r = self.get(f"day={self.day()}&env=dev", **bearer())
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "application/json")
        body = r.json()
        self.assertEqual(body["schema_version"], 1)
        self.assertEqual(body["game_id"], "dota86")
        self.assertEqual(body["env"], "dev")
        self.assertEqual(body["period"], {"day": self.day(), "tz": "America/Sao_Paulo"})
        self.assertRegex(body["data_epoch"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertRegex(body["generated_at"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
        self.assertIsInstance(body["metrics"], dict)
        self.assertNotIn("partial", body)
        self.assertNotIn("build_id", body)
        self.assertLessEqual(len(r.content), 64 * 1024)

    def test_current_day_is_partial_and_past_day_is_not(self):
        today = self.get(f"day={self.day(0)}&env=dev", **bearer()).json()
        self.assertIs(today["partial"], True)
        self.assertNotIn("partial", self.get(f"day={self.day(-1)}&env=dev", **bearer()).json())

    def test_env_defaults_to_the_instance_env(self):
        self.assertEqual(self.get(f"day={self.day()}", **bearer()).json()["env"], "dev")

    @override_settings(METRICS_BUILD_ID="cde908a")
    def test_build_id_comes_from_the_environment(self):
        self.assertEqual(self.get(f"day={self.day()}&env=dev", **bearer()).json()["build_id"], "cde908a")

    @override_settings(METRICS_BUILD_ID="com espaço/ou lixo")
    def test_invalid_build_id_is_omitted(self):
        self.assertNotIn("build_id", self.get(f"day={self.day()}&env=dev", **bearer()).json())

    def test_response_is_not_cached_indexed_or_cookied(self):
        r = self.get(f"day={self.day()}&env=dev", **bearer())
        self.assertEqual(r["Cache-Control"], "no-store")
        self.assertIn("noindex", r["X-Robots-Tag"])
        self.assertNotIn("sessionid", r.cookies)
        self.assertNotIn("csrftoken", r.cookies)

    def test_error_responses_also_carry_no_store(self):
        self.assertEqual(self.get(f"day={self.day()}&env=dev")["Cache-Control"], "no-store")

    # --- epoch --------------------------------------------------------------------------------------------------

    def test_data_epoch_is_the_oldest_migration(self):
        oldest = MigrationRecorder.Migration.objects.order_by("applied").first().applied
        self.assertEqual(M.data_epoch(), oldest.astimezone(dt_timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    def test_data_epoch_changes_when_the_database_is_recreated(self):
        before = M.data_epoch()
        rec = MigrationRecorder.Migration.objects.order_by("applied").first()
        rec.applied = rec.applied - timedelta(days=30)         # um banco mais antigo → outra época
        rec.save()
        self.assertNotEqual(M.data_epoch(), before)

    # --- privacidade e leitura ----------------------------------------------------------------------------------

    def test_no_pii_keys_in_the_response(self):
        user = get_user_model().objects.create(username="nome_secreto", email="segredo@exemplo.com")
        p = S.ensure_player(user)
        p.nick = "ApelidoSecreto"
        p.save()
        r = self.get(f"day={self.day(0)}&env=dev", **bearer())
        text = r.content.decode().lower()
        for secret in ("nome_secreto", "segredo@exemplo.com", "apelidosecreto"):
            self.assertNotIn(secret, text)
        self.assertFalse(FORBIDDEN_KEYS & {k.lower() for k in keys_of(r.json())})

    def test_endpoint_only_reads_except_the_state_snapshot(self):
        user = get_user_model().objects.create(username="jogador_leitura")
        S.ensure_player(user)
        models = [m for m in apps.get_app_config("game").get_models() if m.__name__ != "StateSnapshot"]
        counts = {m.__name__: m.objects.count() for m in models}
        for _ in range(2):
            self.get(f"day={self.day(0)}&env=dev", **bearer())
            self.get(f"day={self.day(-1)}&env=dev", **bearer())
            self.get(f"day={self.day(-9)}&env=dev", **bearer())
        self.assertEqual(counts, {m.__name__: m.objects.count() for m in models})
        self.assertEqual(StateSnapshot.objects.count(), 1)           # só o dia fechado dentro do prazo

    def test_closed_day_is_byte_identical_across_calls(self):
        """Mesmos dados → mesmos bytes das métricas (a 1ª chamada congela a foto, as outras a leem do banco)."""
        S.ensure_player(get_user_model().objects.create(username="dono_estado"))
        q = f"day={self.day(-1)}&env=dev"
        a, b, c = (self.get(q, **bearer()) for _ in range(3))
        pick = lambda r: json.dumps(r.json()["metrics"], sort_keys=True)          # noqa: E731
        self.assertEqual(pick(a), pick(b))
        self.assertEqual(pick(b), pick(c))
        self.assertEqual(a.json()["data_epoch"], c.json()["data_epoch"])

    def test_state_of_a_closed_day_does_not_follow_later_changes(self):
        q = f"day={self.day(-1)}&env=dev"
        first = self.get(q, **bearer()).json()["metrics"]["players_with_deck"]
        Deck.objects.create(owner=S.ensure_player(get_user_model().objects.create(username="novo_deck")), name="x")
        self.assertEqual(self.get(q, **bearer()).json()["metrics"]["players_with_deck"], first)
        today = f"day={self.day(0)}&env=dev"
        self.assertEqual(self.get(today, **bearer()).json()["metrics"]["players_with_deck"], first + 1)


class MetricsSettingsTests(TestCase):
    def test_day_bounds_are_the_sao_paulo_civil_day(self):
        from datetime import date
        start, end = M.day_bounds(date(2026, 12, 2))
        self.assertEqual(end - start, timedelta(days=1))
        self.assertEqual((start.hour, start.minute, start.utcoffset()), (0, 0, timedelta(hours=-3)))

    def test_parse_day_rejects_future(self):
        with self.assertRaises(M.BadDay):
            M.parse_day((timezone.localdate() + timedelta(days=1)).isoformat())
        self.assertEqual(M.parse_day(timezone.localdate().isoformat()), timezone.localdate())
