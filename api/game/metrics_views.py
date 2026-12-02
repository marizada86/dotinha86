"""GET /api/internal/metrics/v1 — envelope diário de métricas agregadas para o painel do site (somente leitura).

Desligado por padrão: sem DOTA86_METRICS_TOKEN a rota responde 503 `disabled`. Autenticação só por
`Authorization: Bearer <token>` (nunca por sessão de jogador, nunca na URL). Sem redirecionamento, fora da UI."""
from __future__ import annotations

import hmac
import json

from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.http import require_GET

from . import metrics as M


def _dumps(body: dict) -> str:
    """Chaves ordenadas: o mesmo dado dá os mesmos bytes (o jsonb do Postgres não preserva a ordem do snapshot)."""
    return json.dumps(body, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def _json(body: dict, status: int = 200) -> HttpResponse:
    resp = HttpResponse(_dumps(body),
                        status=status, content_type="application/json")
    resp["Cache-Control"] = "no-store"
    resp["X-Robots-Tag"] = "noindex, nofollow"
    return resp


def _error(code: str, status: int) -> HttpResponse:
    return _json({"ok": False, "code": code}, status)


def _authorized(request) -> bool:
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return False
    return hmac.compare_digest(token.strip().encode(), settings.METRICS_TOKEN.encode())


@require_GET
def metrics_v1(request):
    if not settings.METRICS_TOKEN:
        return _error("disabled", 503)
    if not _authorized(request):
        return _error("unauthorized", 401)
    env = request.GET.get("env", "dev")
    if env not in M.ENVS or env != settings.METRICS_ENV:
        return _error("bad_env", 400)
    try:
        day = M.parse_day(request.GET.get("day"))
    except M.BadDay:
        return _error("bad_day", 400)
    body = M.envelope(day, env)
    if len(_dumps(body).encode()) > M.MAX_BYTES or M.leaf_count(body["metrics"]) > M.MAX_LEAVES:
        return _error("too_large", 500)
    return _json(body)
