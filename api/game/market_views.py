"""Entradas autenticadas e sem cache do piloto do Mercado."""
from functools import wraps
from uuid import UUID

from django.http import Http404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from . import auctions, market, market_feed, trades
from .services import GameError
from .views import _body, api


def market_view(view):
    @wraps(view)
    def checked(request, player, *args, **kwargs):
        if not market.enabled_for(player):
            raise Http404("Mercado indisponível.")
        return view(request, player, *args, **kwargs)
    return never_cache(api(checked))


def key(value):
    if type(value) is not int or not 0 < value <= 2**63-1:
        raise GameError("Identificador de carta ou operação inválido.")
    return value


def payload(request):
    data = _body(request)
    if not isinstance(data, dict):
        raise GameError("Requisição inválida.")
    return data


def nonce(value):
    try:
        return UUID(value)
    except (TypeError, ValueError, AttributeError) as exc:
        raise GameError("Identificador de operação inválido.") from exc


@require_GET
@market_view
def trade_state(request, player):
    raw = request.GET.get("history", "1")
    if len(raw) > 4 or not raw.isascii() or not raw.isdecimal() or int(raw) < 1:
        raise GameError("Página inválida.")
    filters = {key: request.GET.get(key, "").strip()[:65] for key in ("nick", "card", "kind", "rarity", "status")}
    if (filters["kind"] not in ("", "hero", "pro", "team", "item") or filters["rarity"] not in ("", *auctions.FLOOR)
            or filters["status"] not in ("", *trades.Status.values)):
        raise GameError("Filtro inválido.")
    return trades.state(player, int(raw), filters)


@require_GET
@market_view
def trade_inventory(request, player):
    nick = request.GET.get("nick", "").strip()
    target = trades.target(player, nick) if nick else player
    return {"nick": target.nick, "cards": trades.inventory(target, shared=bool(nick))}


@require_POST
@market_view
def trade_preferences(request, player):
    return trades.preferences(player, payload(request).get("policy"))


@require_POST
@market_view
def trade_listing(request, player):
    data = payload(request)
    if not isinstance(data.get("listed"), bool):
        raise GameError("Informe se a carta deve aparecer na vitrine.")
    return trades.listing(player, key(data.get("card_id")), data["listed"])


@require_POST
@market_view
def trade_create(request, player):
    data = payload(request)
    def ids(name):
        values = data.get(name)
        if not isinstance(values, list) or len(values) > 40:
            raise GameError("Informe até 40 cartas.")
        return [key(card) for card in values]
    parent = key(data["parent"]) if data.get("parent") is not None else None
    request_id = nonce(data.get("nonce"))
    return trades.create(player, data.get("nick"), ids("offered"), ids("requested"), request_id, parent)


@require_POST
@market_view
def trade_action(request, player):
    data = payload(request)
    return trades.respond(player, key(data.get("trade_id")), data.get("action"))


@require_GET
@market_view
def auction_state(request, player):
    filters = request.GET
    tab, sort = filters.get("tab", "open"), filters.get("sort", "ending")
    kind, rarity = filters.get("kind", ""), filters.get("rarity", "")
    page = filters.get("page", "1")
    if (tab not in ("open", "mine", "bids", "closed") or sort not in ("ending", "recent")
            or kind not in ("", "pro", "hero", "team", "item") or rarity not in ("", *auctions.FLOOR)
            or not page.isascii() or not page.isdecimal() or len(page) > 4 or int(page) < 1):
        raise GameError("Filtro inválido.")
    def bound(name):
        raw = filters.get(name, "")
        if raw == "":
            return None
        if not raw.isascii() or not raw.isdecimal() or len(raw) > 10 or int(raw) > auctions.MAX_AMOUNT:
            raise GameError("Faixa de Pontos inválida.")
        return int(raw)
    return auctions.state(player, tab, filters.get("q", "").strip()[:65], kind, rarity, sort, bound("min"), bound("max"), int(page))


@require_GET
@market_view
def auction_detail(request, player, auction_id):
    return auctions.detail(player, key(auction_id))


def points(value):
    value = key(value)
    if value > auctions.MAX_AMOUNT:
        raise GameError("O valor excede o teto do leilão.")
    return value


@require_POST
@market_view
def auction_create(request, player):
    data = payload(request)
    return auctions.create(player, key(data.get("card_id")), points(data.get("minimum")), nonce(data.get("nonce")))


@require_POST
@market_view
def auction_bid(request, player):
    data = payload(request)
    return auctions.bid(player, key(data.get("auction_id")), points(data.get("amount")), nonce(data.get("nonce")))


@require_POST
@market_view
def auction_cancel(request, player):
    return auctions.cancel(player, key(payload(request).get("auction_id")))


def feed_view(view):
    @wraps(view)
    def checked(request, player, *args, **kwargs):
        if not market_feed.enabled():
            raise Http404("Feed indisponível.")
        return view(request, player, *args, **kwargs)
    return market_view(checked)


@require_GET
@feed_view
def feed_state(request, player):
    data = request.GET
    raw = data.get("before", "")
    if raw and (not raw.isascii() or not raw.isdecimal() or len(raw) > 18):
        raise GameError("Página inválida.")
    rarity, kind = data.get("rarity", ""), data.get("kind", "")
    if rarity not in ("", *market_feed.RARITIES) or kind not in ("", *market_feed.KINDS) or data.get("tradable", "1") not in ("0", "1"):
        raise GameError("Filtro inválido.")
    return market_feed.state(player, before=int(raw) if raw else None, rarity=rarity, kind=kind,
                             name=data.get("q", "").strip()[:65], only_tradable=data.get("tradable", "1") == "1")


@require_POST
@feed_view
def feed_preferences(request, player):
    value = payload(request).get("autolist")
    if not isinstance(value, bool):
        raise GameError("Informe se os drops raros devem ser anunciados.")
    return market_feed.preferences(player, value)
