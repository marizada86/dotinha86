"""GET /api/sponsorship e POST /api/sponsorship/claim (PLAN-DOTA86-064). Desligado, as rotas respondem como inexistentes."""
from functools import wraps

from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from . import sponsorship as SPN
from .views import _body, api


def _switched(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not SPN.enabled():
            return JsonResponse({"error": "não encontrado"}, status=404)
        return view(request, *args, **kwargs)
    return wrapper


@_switched
@require_GET
@api
def sponsorship_view(request, p):
    return SPN.state(p)


@_switched
@require_POST
@api
def sponsorship_claim(request, p):
    """{"request_id": chave única do clique}: repetir a chave devolve o mesmo resgate."""
    result = SPN.claim(p.pk, _body(request).get("request_id"))
    p.refresh_from_db()
    return {"result": result, "points": p.points, "state": SPN.state(p)}
