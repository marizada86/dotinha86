"""Rotas da Comunidade (PLAN-DOTA86-068). Desligada, todas respondem 404; o painel exige `game.manage_community`."""
from __future__ import annotations

from functools import wraps

from django.http import HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from . import community as CM
from . import community_images as CI
from .models import Poll, PollOption
from .services import GameError
from .views import _body, api
from .wallet import WalletError


def _object(request) -> dict:
    body = _body(request)
    if not isinstance(body, dict):
        raise GameError("Requisição inválida.")
    return body


def _panel(view):
    """Confere interruptor e permissão e devolve o painel atualizado (mais o que a view acrescentar)."""
    @wraps(view)
    def wrapper(request, p, *args, **kwargs):
        CM.require_enabled()
        if not CM.can_manage(request.user):
            raise WalletError("Você não tem acesso ao painel da Comunidade.", status=403)
        extra = view(request, p, *args, **kwargs)
        return {**CM.panel_state(), **(extra or {})}
    return wrapper


@never_cache
@require_GET
@api
def index(request, p):
    CM.require_enabled()
    return CM.state(p)


@require_POST
@api
def vote(request, p, poll_id):
    CM.require_enabled()
    return CM.vote(p, poll_id, _object(request).get("option"))


@require_GET
def image(request, option_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "login necessário"}, status=401)
    row = None
    if CM.enabled():
        row = PollOption.objects.filter(pk=option_id).exclude(image_hash="").values_list("image", "poll__status").first()
    if row is None or (row[1] == Poll.Status.DRAFT and not CM.can_manage(request.user)):
        return JsonResponse({"error": "não encontrado"}, status=404)
    resp = HttpResponse(bytes(row[0]), content_type="image/webp")
    # o endereço carrega o hash (?v=): pode ficar em cache no navegador
    resp["Cache-Control"] = "private, max-age=31536000, immutable"
    resp["X-Content-Type-Options"] = "nosniff"
    return resp


@never_cache
@require_GET
@api
@_panel
def panel(request, p):
    pass


@require_POST
@api
@_panel
def create(request, p):
    return {"saved": CM.save_draft(request.user, _object(request))}


@require_POST
@api
@_panel
def edit(request, p, poll_id):
    return {"saved": CM.save_draft(request.user, _object(request), poll_id)}


@require_POST
@api
@_panel
def action(request, p, poll_id, action):
    CM.act(request.user, poll_id, action, _object(request))


@require_POST
@api
@_panel
def upload(request, p, option_id):
    CI.store(request.user, option_id, request.FILES.get("file"))


@require_POST
@api
@_panel
def notice_add(request, p):
    CM.add_notice(request.user, _object(request))


@require_POST
@api
@_panel
def notice_end(request, p, notice_id):
    CM.end_notice(request.user, notice_id)
