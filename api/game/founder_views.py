"""Avisos de pagamento do Pacote Fundador (SPEC-DOTA86-041).

POST /api/founder/report é do jogador. GET /api/internal/founder/v1 é do painel do site: somente leitura, desligado sem
DOTA86_FOUNDER_TOKEN, autenticado só por `Authorization: Bearer` (token separado do das métricas, porque aqui sai nick)."""
from __future__ import annotations

import hmac

from django.conf import settings
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from . import founder as F
from .views import api


@require_POST
@api
def report(request, p):
    return F.report(p.pk)


def _json(body: dict, status: int = 200) -> JsonResponse:
    resp = JsonResponse(body, status=status)
    resp["Cache-Control"] = "no-store"
    resp["X-Robots-Tag"] = "noindex, nofollow"
    return resp


@require_GET
def claims_v1(request):
    if not settings.DOTA86_FOUNDER_TOKEN:
        return _json({"ok": False, "code": "disabled"}, 503)
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not hmac.compare_digest(token.strip().encode(),
                                                             settings.DOTA86_FOUNDER_TOKEN.encode()):
        return _json({"ok": False, "code": "unauthorized"}, 401)
    return _json({"ok": True, "schema": "founder-claims/v1", "env": settings.METRICS_ENV,
                  "generated_at": timezone.now().isoformat(), **F.claims()})
