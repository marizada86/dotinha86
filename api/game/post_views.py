"""Rotas do Mural (PLAN-DOTA86-071). Desligado, todas respondem 404; o painel exige `game.moderate_posts`."""
from __future__ import annotations

from functools import wraps

from django.http import Http404, HttpResponse, JsonResponse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from . import posts as PS
from .community_views import _object
from .services import ensure_player
from .views import api
from .wallet import WalletError


def _panel(view):
    """Confere interruptor e permissão e devolve a fila atualizada."""
    @wraps(view)
    def wrapper(request, p, *args, **kwargs):
        PS.require_enabled()
        if not PS.can_moderate(request.user):
            raise WalletError("Você não tem acesso à moderação do Mural.", status=403)
        view(request, p, *args, **kwargs)
        return PS.panel_state(request.user)
    return wrapper


@never_cache
@require_GET
@api
def index(request, p):
    PS.require_enabled()
    q = request.GET
    return PS.state(p, q.get("view", "hot"), q.get("kind", ""), q.get("page", 1))


@require_POST
@api
def create(request, p):
    """JSON para só texto; formulário (multipart) quando vai imagem, no mesmo pedido."""
    PS.require_enabled()
    if request.content_type != "multipart/form-data":
        return PS.create(p, _object(request))
    body = {**request.POST.dict(), "rules": request.POST.get("rules") == "true"}
    return PS.create(p, body, request.FILES.get("file"))


@require_GET
def image(request, post_id):
    if not request.user.is_authenticated:
        return JsonResponse({"error": "login necessário"}, status=401)
    try:
        PS.require_enabled()
        data, public = PS.image(ensure_player(request.user), request.user, post_id)
    except Http404:
        return JsonResponse({"error": "não encontrado"}, status=404)
    resp = HttpResponse(data, content_type="image/webp")
    # cache curto: um post removido não pode ficar um ano no navegador de quem viu
    resp["Cache-Control"] = "private, max-age=3600" if public else "private, no-store"
    resp["X-Content-Type-Options"] = "nosniff"
    return resp


@require_POST
@api
def like(request, p, post_id):
    PS.require_enabled()
    return PS.like(p, post_id, _object(request).get("liked"))


@require_POST
@api
def report(request, p, post_id):
    PS.require_enabled()
    return PS.report(p, post_id, _object(request).get("category"))


@require_POST
@api
def delete(request, p, post_id):
    PS.require_enabled()
    return PS.delete_own(p, post_id)


@never_cache
@require_GET
@api
@_panel
def panel(request, p):
    pass


@require_POST
@api
@_panel
def action(request, p, post_id, action):
    PS.moderate(request.user, post_id, action, _object(request))


@require_POST
@api
@_panel
def author(request, p, player_id, action):
    PS.suspend(request.user, player_id, action, _object(request))
