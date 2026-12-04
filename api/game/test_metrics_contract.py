"""Contrato `metrics/v1` do lado do Dota86: as regras do coletor do site espelhadas em `problems()` e as fixtures de
contrato (copiadas de D:/dev/marizverso.com/tests/fixtures/metrics-v1/) passando pelas mesmas regras."""
import json
import math
import re
from datetime import timedelta
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone

from . import metrics as M
from . import services as S

FIXTURES = Path(__file__).parent / "testdata" / "metrics-v1"
KNOWN_VERSIONS = {1}
GAMES = {"dota86"}
FORBIDDEN = {"email", "nick", "username", "token", "secret", "password", "ip", "player_id", "account_id", "user_id", "name"}
SEGMENT_KEYS = {"pve_stage_matches", "pve_stage_wins", "matches_ended_phase", "matches_reason", "decks_by_tactic",
                "cards_by_rarity", "rating_buckets", "guide_done", "ledger_actions"}
DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")
EXPECTED_KEYS = {
    "dau", "players_24h", "wau", "mau", "new_accounts", "sessions", "session_minutes_p50", "errors", "funnel",
    "time_to_first_pve_win_p50", "time_to_first_pve_win_active_p50", "guide_done", "matches", "pve_win_rate",
    "pve_stage_matches", "pve_stage_wins", "matches_ended_phase", "matches_reason", "decks_by_tactic",
    "points_created", "points_spent", "fragments_created", "fragments_spent", "economy_by_action_points",
    "economy_by_action_fragments", "chests_opened", "forges", "fusions", "repairs", "wallet", "cards_by_rarity",
    "durability_ratio_avg", "players_with_deck", "defense_decks", "rating_buckets", "pvp_defense_wins",
    "pvp_defense_losses", "char_requests_new", "char_request_votes", "char_requests_decided",
    "char_request_decision_hours_p50", "achievements_unlocked", "vip_active", "playtest_batches", "playtest_matches",
    "playtester_players"}
FUNNEL_KEYS = {"cohort", "starter_opened", "deck_saved", "first_battle", "first_pve_win", "amateur_closed",
               "arena_first_match"}


def _num(v) -> bool:
    return v is None or (isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v))


def problems(env) -> list[str]:
    """Regras do coletor: versão, id, ambiente, dia, PII, strings longas, valores, supressão, tamanho."""
    out: list[str] = []
    if env.get("schema_version") not in KNOWN_VERSIONS:
        out.append("version")
    if env.get("game_id") not in GAMES:
        out.append("game_id")
    if env.get("env") not in M.ENVS:
        out.append("env")
    if not DAY.match(str((env.get("period") or {}).get("day", ""))):
        out.append("day")
    if not ISO.match(str(env.get("generated_at", ""))):
        out.append("generated_at")
    if "data_epoch" in env and not ISO.match(str(env["data_epoch"])):
        out.append("data_epoch")
    if len(json.dumps(env).encode()) > 64 * 1024:
        out.append("size")
    metrics = env.get("metrics")
    if not isinstance(metrics, dict):
        return out + ["metrics"]
    leaves = 0
    for key, value in metrics.items():
        if _is_pii(key):
            out.append(f"pii:{key}")
        if isinstance(value, dict):
            for k, v in value.items():
                if k == "_suppressed":
                    ok = isinstance(v, list) and all(isinstance(s, str) and len(s) <= 64 for s in v)
                    if not ok:
                        out.append(f"suppressed_shape:{key}")
                    continue
                leaves += 1
                if _is_pii(k):
                    out.append(f"pii:{key}.{k}")
                if isinstance(v, (dict, list, str)) or not _num(v):
                    out.append(f"value:{key}.{k}")
                elif key in SEGMENT_KEYS and v is not None and 0 < v < M.SUPPRESS_BELOW:
                    out.append(f"unsuppressed:{key}.{k}")
            nulls = {k for k, v in value.items() if k != "_suppressed" and v is None}
            if key in SEGMENT_KEYS and set(value.get("_suppressed", [])) != nulls:
                out.append(f"suppressed_mismatch:{key}")
        else:
            leaves += 1
            if not _num(value):
                out.append(f"value:{key}")
    if leaves > 256:
        out.append("leaves")
    return out


def _is_pii(key: str) -> bool:
    k = key.lower()
    return k in FORBIDDEN or bool(FORBIDDEN & set(k.split("_")))


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


class ContractFixtureTests(TestCase):
    def test_valid_fixture_passes(self):
        self.assertEqual(problems(load("valid.json")), [])

    def test_epoch_fixture_passes(self):
        for env in load("epoch-changed.json"):
            self.assertEqual(problems(env), [])

    def test_pii_fixture_is_rejected(self):
        self.assertIn("pii:top_players.nick", problems(load("pii.json")))

    def test_future_version_is_rejected(self):
        self.assertIn("version", problems(load("future-version.json")))

    def test_unsuppressed_small_cell_is_flagged(self):
        self.assertIn("unsuppressed:pve_stage_matches.2", problems(load("suppressed.json")))

    def test_fixtures_are_the_site_copies(self):
        site = Path("D:/dev/marizverso.com/tests/fixtures/metrics-v1")
        if not site.exists():
            self.skipTest("repositório do site ausente neste ambiente")
        for f in FIXTURES.glob("*.json"):
            self.assertEqual(f.read_bytes(), (site / f.name).read_bytes(), f.name)


@override_settings(METRICS_TOKEN="k" * 40, METRICS_ENV="dev")
class EmittedEnvelopeTests(TestCase):
    """O que o Dota86 emite passa nas mesmas regras e traz todas as chaves pedidas."""

    def setUp(self):
        u = get_user_model().objects.create(username="quem_joga", email="quem@exemplo.com")
        p = S.ensure_player(u)
        p.nick = "ApelidoQueNaoSai"
        p.save()

    def envelope(self, delta):
        day = timezone.localdate() + timedelta(days=delta)
        r = self.client.get(f"/api/internal/metrics/v1?day={day.isoformat()}&env=dev",
                            HTTP_AUTHORIZATION="Bearer " + "k" * 40)
        self.assertEqual(r.status_code, 200)
        return r.json(), r.content.decode()

    def test_today_and_yesterday_pass_the_contract(self):
        for delta in (0, -1, -20):
            env, _ = self.envelope(delta)
            self.assertEqual(problems(env), [], delta)

    def test_every_requested_key_is_present(self):
        env, _ = self.envelope(0)
        self.assertFalse(EXPECTED_KEYS - set(env["metrics"]), EXPECTED_KEYS - set(env["metrics"]))
        self.assertEqual(set(env["metrics"]["funnel"]), FUNNEL_KEYS)

    def test_guide_map_has_the_17_tasks(self):
        env, _ = self.envelope(0)
        tasks = {k for k in env["metrics"]["guide_done"] if k != "_suppressed"}
        self.assertEqual(len(tasks), 17)

    def test_no_personal_data_in_the_text(self):
        for delta in (0, -1):
            _, text = self.envelope(delta)
            for secret in ("quem_joga", "quem@exemplo.com", "apelidoquenaosai"):
                self.assertNotIn(secret, text.lower())

    def test_null_is_not_zero_where_there_is_no_source(self):
        env, _ = self.envelope(0)
        m = env["metrics"]
        self.assertIsNone(m["errors"])
        self.assertIsNone(m["sessions"])                       # sem DailyActivity antes do 1º registro
        self.assertEqual(m["wallet"], {"intents": None, "delivered": None, "void": None})
        self.assertEqual(m["matches"], {"pve": 0, "pvp": 0})   # zero é zero

    def test_old_day_without_snapshot_has_null_state(self):
        env, _ = self.envelope(-20)
        for k in M.STATE_KEYS:
            self.assertIsNone(env["metrics"][k], k)
