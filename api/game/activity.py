"""Atividade diária do jogador (métricas D1): base de DAU, sessões e tempo ativo.

O middleware chama `touch` a cada requisição autenticada em /api/. Uma linha por (jogador, dia): a escrita é no máximo
1 por minuto para quem só lê. Sessão nova quando o intervalo passa de SESSION_GAP; cada intervalo soma ao tempo ativo
no máximo ACTIVE_CAP (quem deixa a aba aberta sem mexer não infla o tempo)."""
from __future__ import annotations

import logging
from datetime import timedelta

from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from .models import DailyActivity, Player

log = logging.getLogger(__name__)

SESSION_GAP = 30 * 60          # segundos sem requisição que fecham a sessão
ACTIVE_CAP = 5 * 60            # teto de cada intervalo somado ao tempo ativo
WRITE_EVERY = 60               # leituras seguidas dentro deste intervalo não gravam

# Requisições que mudam o jogo mas não são "ação de jogador" para o DAU: login/saída, guia, nick, título, modo
# playtester, carteira (Marizetes) e o aviso de patch.
NOT_ACTIONS = ("auth/", "guide", "nick", "title", "playtest/", "wallet/", "patch-notes")
SKIP = ("health", "internal/", "recent-players", "chat/status", "chat/feed", "chat/activity", "chat/suggestions", "chat/seen")
MUTATING = {"POST", "PUT", "PATCH", "DELETE"}


def recent_players() -> list[str]:
    now = timezone.now()
    cutoff = now - timedelta(hours=24)
    return list(
        DailyActivity.objects.filter(
            day__range=(timezone.localdate(cutoff), timezone.localdate(now)),
            last_at__gt=cutoff,
            last_at__lte=now,
            player__user__is_active=True,
        )
        .exclude(player__nick="")
        .values("player_id", "player__nick")
        .annotate(last_seen=Max("last_at"))
        .order_by("-last_seen", "player_id")
        .values_list("player__nick", flat=True)
    )


def is_action(method: str, subpath: str, status: int) -> bool:
    return method in MUTATING and status < 400 and not subpath.startswith(NOT_ACTIONS)


def touch(user_id: int, now, action: bool) -> None:
    day = timezone.localdate(now)
    row = DailyActivity.objects.filter(player__user_id=user_id, day=day).first()
    if row is not None and not action and (now - row.last_at).total_seconds() < WRITE_EVERY:
        return
    with transaction.atomic():
        if row is None:
            player_id = Player.objects.filter(user_id=user_id).values_list("pk", flat=True).first()
            if player_id is None:
                return
            row, created = DailyActivity.objects.select_for_update().get_or_create(
                player_id=player_id, day=day,
                defaults={"first_at": now, "last_at": now, "actions": 1 if action else 0,
                          "last_action_at": now if action else None})
            if created:
                return
        else:
            row = DailyActivity.objects.select_for_update().get(pk=row.pk)
        gap = max(0.0, (now - row.last_at).total_seconds())
        if gap > SESSION_GAP:
            row.sessions += 1
        else:
            row.active_seconds += int(min(gap, ACTIVE_CAP))
        row.last_at = max(row.last_at, now)
        row.actions += 1 if action else 0
        if action:
            row.last_action_at = max(row.last_action_at or now, now)
        row.save(update_fields=["last_at", "last_action_at", "actions", "sessions", "active_seconds"])


class ActivityMiddleware:
    """Registra a atividade depois da resposta. Falha de registro nunca derruba a requisição."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        path = request.path
        if not path.startswith("/api/"):
            return response
        sub = path[len("/api/"):]
        if sub.startswith(SKIP):
            return response
        try:
            user = request.user
            if user.is_authenticated and response.status_code < 500:
                touch(user.pk, timezone.now(), is_action(request.method, sub, response.status_code))
        except Exception:                                       # métrica é secundária
            log.exception("falha ao registrar a atividade diária")
        return response
