"""Rotas do modo playtester da PT4 e PT5b (PLAN-DOTA86-011 §3 e §5, SPEC-DOTA86-012): lote de partidas, abrir uma
partida do lote, ferramentas da conta, versões para o pacote de reprodução e defesas reais como lado B. Mesma
permissão das rotas do PT2."""
from __future__ import annotations

from django.views.decorators.http import require_GET, require_POST

from . import sandbox as SB
from . import services as S
from .views import _body, match_json, playtest_api


@playtest_api
def batch(request, p):
    """POST {a, b, n, seed?}: roda o lote e devolve o agregado. GET: últimos lotes (sem a lista de partidas)."""
    if request.method == "POST":
        b = _body(request)
        seed = b.get("seed")
        bt = SB.batch(p.pk, b["a"], b["b"], int(b.get("n", 0)), None if seed in (None, "") else int(seed))
        return {**SB.batch_json(bt), "used_today": SB.batch_used_today(p), "daily": SB.BATCH_DAILY}
    if request.method != "GET":
        raise S.GameError("Método não permitido")
    return {"batches": [SB.batch_json(bt, with_matches=False) for bt in p.playtest_batches.order_by("-created")[:20]],
            "used_today": SB.batch_used_today(p), "daily": SB.BATCH_DAILY, "sizes": SB.BATCH_SIZES}


@require_GET
@playtest_api
def batch_detail(request, p, batch_id):
    bt = p.playtest_batches.filter(pk=batch_id).first()
    if bt is None:
        raise S.GameError("Lote inexistente")
    return SB.batch_json(bt)


@require_POST
@playtest_api
def batch_open(request, p, batch_id):
    """POST {seed}: recalcula a partida do lote com trace (vira uma partida de teste com console)."""
    return match_json(SB.open_batch_match(p.pk, batch_id, int(_body(request)["seed"])))


@require_POST
@playtest_api
def tools(request, p):
    """Ferramentas pessoais do playtester; cada mutação usa o mesmo gate e um UUID idempotente."""
    b = _body(request)
    if b.get("action") == "reset_day":
        return SB.reset_day(p.pk)
    if b.get("action") == "set_stage":
        return SB.set_stage(p.pk, int(b["cleared"]))
    if b.get("action") == "reset_account":
        return SB.reset_account(p.pk, b.get("operation_id"))
    if b.get("action") == "adjust_balance":
        return SB.adjust_balance(p.pk, b.get("operation_id"), b.get("resource"), b.get("delta"), b.get("reason"))
    raise S.GameError("Ferramenta inválida")


@require_GET
@playtest_api
def defenses(request, p):
    """Defesas reais que podem ser lado B (PT5b). `?sandbox=ID` ou `?deck=ID` ordena pela distância ao índice do lado A."""
    a = None
    for kind in ("sandbox", "deck"):
        if request.GET.get(kind):
            a = {kind: int(request.GET[kind])}
    return SB.defenses(p, a)


@require_GET
@playtest_api
def versions(request, p):
    return SB.versions()
