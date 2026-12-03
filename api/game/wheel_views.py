"""GET /api/wheel e POST /api/wheel/spin (SPEC-DOTA86-047). Desligada, as rotas respondem como inexistentes."""
from functools import wraps

from django.http import JsonResponse
from django.views.decorators.http import require_GET, require_POST

from . import wheel as WH
from .views import _body, api, card_json


def _switched(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not WH.enabled():
            return JsonResponse({"error": "não encontrado"}, status=404)
        return view(request, *args, **kwargs)
    return wrapper


@_switched
@require_GET
@api
def wheel_view(request, p):
    return WH.state(p)


@_switched
@require_POST
@api
def wheel_spin(request, p):
    """{"request_id": chave única do clique}: repetir a chave devolve o mesmo prêmio."""
    detail = WH.spin(p.pk, _body(request).get("request_id"))
    p.refresh_from_db()
    return {"result": WH.result_json(p, detail, card_json), "state": WH.state(p)}


@_switched
@require_POST
@api
def wheel_spin_all(request, p):
    """Motor da roleta: {"request_id"}. Mesma regra de repetição do giro simples."""
    details = WH.spin_all(p.pk, _body(request).get("request_id"))
    p.refresh_from_db()
    return {"results": [WH.result_json(p, d, card_json) for d in details], "state": WH.state(p)}
