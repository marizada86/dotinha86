"""Rotas autenticadas do piloto de chat."""
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from . import chat, social
from .models import ChatReport
from .services import GameError
from .views import _body, api
from .wallet import WalletError


def _member(player):
    member = chat.membership(player)
    if not member:
        raise WalletError("Chat indisponível para sua conta.", status=403)
    return member


def _id(value):
    if type(value) not in (int, str) or (isinstance(value, str) and (len(value) > 19 or not value.isdecimal())):
        raise GameError("Identificador inválido.")
    number = int(value)
    if not 0 < number <= 2**63 - 1:
        raise GameError("Identificador inválido.")
    return number


def _payload(request):
    data = _body(request)
    if not isinstance(data, dict):
        raise GameError("Requisição inválida.")
    return data


@never_cache
@require_GET
@api
def status(request, player):
    return chat.status(player)


@never_cache
@require_GET
@api
def feed(request, player):
    member = _member(player)
    before = request.GET.get("before")
    after = request.GET.get("after")
    checked = request.GET.get("check", "")
    if (before is not None and after is not None) or len(checked) > 20 * chat.MAX_CHECKED:
        raise GameError("Paginação inválida.")
    ids = checked.split(",") if checked else []
    if len(ids) > chat.MAX_CHECKED:
        raise GameError("Paginação inválida.")
    return chat.feed(member, before=_id(before) if before else None, after=_id(after) if after else None,
                     check=[_id(key) for key in ids], channel_name=chat.valid_channel(request.GET.get("channel", chat.GENERAL), player))


@never_cache
@require_GET
@api
def activity(request, player):
    return chat.activity(_member(player))


@never_cache
@require_GET
@api
def suggestions(request, player):
    return {"nicks": chat.suggestions(_member(player), request.GET.get("q", ""))}


@require_POST
@api
def send(request, player):
    member = _member(player)
    data = _payload(request)
    reference = data.get("market_ref")
    return chat.send(member, body=data.get("message"), nonce=data.get("nonce"), reply_to=data.get("reply_to"),
                     channel_name=chat.valid_channel(data.get("channel", chat.GENERAL), player),
                     reference=_id(reference) if reference is not None else None)


@require_POST
@api
def report(request, player):
    member = _member(player)
    data = _payload(request)
    if data.get("category") not in ChatReport.Category.values:
        raise GameError("Escolha uma categoria para a denúncia.")
    return chat.report(member, _id(data.get("message_id")), data["category"])


@require_POST
@api
def seen(request, player):
    member = _member(player)
    return chat.mark_read(member, _id(_payload(request).get("through")))


@require_POST
@api
def silence(request, player):
    member = _member(player)
    data = _payload(request)
    message_id = data.get("message_id")
    return chat.silence(member, data.get("muted"), _id(message_id) if message_id is not None else None,
                        chat.valid_channel(data.get("channel", chat.GENERAL), player))


@require_POST
@api
def block(request, player):
    member = _member(player)
    key = _id(_payload(request).get("message_id"))
    author = chat.visible_messages(member).exclude(author=player).filter(pk=key).values_list("author_id", flat=True).first()
    if not author:
        raise GameError("Mensagem indisponível.")
    return social.change(player, "block", target_id=author)
