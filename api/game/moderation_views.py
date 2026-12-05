from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from . import chat, pilot_operations
from .models import ChatModerationLog, ChatReport
from .services import GameError
from .views import _body, api
from .wallet import WalletError


def _require_access(user, permission):
    if not chat.moderation_access(user)[permission]:
        raise WalletError("Você não tem permissão para esta ação de moderação.", status=403)


def _reports():
    return ChatReport.objects.filter(created__gt=timezone.now() - chat.AUDIT_AGE)


def _summary(case):
    return {"id": case.pk, "category": case.get_category_display(), "status": case.status,
            "created": case.created.isoformat()}


def _details(case):
    logs = ChatModerationLog.objects.filter(
        action__in=chat.CASE_ACTIONS, created__gt=timezone.now() - chat.AUDIT_AGE,
    ).order_by("created", "pk").values("id", "action", "actor", "reason", "created")
    history = list(logs.filter(subject_id=case.pk))
    if not history and case.status == ChatReport.Status.RESOLVED and case.message_id is not None:
        related = _reports().filter(message_id=case.message_id).values("pk")
        history = list(logs.filter(action="hide", subject_id__in=related))
    return {**_summary(case), "content": chat.case_text(case),
            "history": history}


@never_cache
@require_GET
@api
def reports(request, _player):
    _require_access(request.user, "view")
    status = request.GET.get("status", ChatReport.Status.PENDING)
    if status not in ChatReport.Status.values:
        raise GameError("Status de denúncia inválido.")
    results = _reports().filter(status=status)
    ordered = results.order_by("created", "pk") if status == ChatReport.Status.PENDING else results.order_by("-created", "-pk")
    page = Paginator(ordered, 25).get_page(request.GET.get("page", 1))
    return {"reports": [_summary(case) for case in page], "page": page.number,
            "pages": page.paginator.num_pages, "total": page.paginator.count}


@never_cache
@require_GET
@api
def report_detail(request, _player, case_id):
    _require_access(request.user, "view")
    return _details(get_object_or_404(_reports(), pk=case_id))


@never_cache
@require_GET
@api
def operations(request, _player):
    if not pilot_operations.can_view(request.user):
        raise WalletError("Você não tem acesso à operação do piloto.", status=403)
    return pilot_operations.status()


@never_cache
@require_POST
@api
def review(request, _player, case_id):
    _require_access(request.user, "review")
    case = get_object_or_404(_reports(), pk=case_id)
    payload = _body(request)
    if not isinstance(payload, dict):
        raise GameError("Requisição inválida.")
    action, reason = payload.get("action"), payload.get("reason")
    if action not in chat.CASE_ACTIONS or not isinstance(reason, str) or not reason.strip() or len(reason.strip()) > 200:
        raise GameError("Escolha uma decisão e informe um motivo de até 200 caracteres.")
    try:
        chat.moderate(action, subject=case.pk, actor=request.user.get_username(), reason=reason)
    except chat.CaseAlreadyReviewed as exc:
        raise WalletError("Esta denúncia já foi encerrada.", status=409) from exc
    case.refresh_from_db()
    return _details(case)
