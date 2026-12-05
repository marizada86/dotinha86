from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from . import account_roles
from .models import Player
from .services import GameError
from .views import _body, api
from .wallet import WalletError


def _require_admin(user):
    if not account_roles.can_manage(user):
        raise WalletError("Você não tem acesso à gestão de contas.", status=403)


@never_cache
@require_GET
@api
def accounts(request, _player):
    _require_admin(request.user)
    search = request.GET.get("q", "").strip()[:40]
    users = Player.objects.order_by("pk")
    if search:
        match = Q(nick_key__contains=search.lower())
        if search.isascii() and search.isdecimal() and len(search) <= 18:
            match |= Q(pk=int(search))
        users = users.filter(match)
    page = Paginator(users.only("id", "nick"), 25).get_page(request.GET.get("page", 1))
    return {"accounts": [account_roles.summary(player) for player in page], "page": page.number,
            "pages": page.paginator.num_pages}


@never_cache
@require_GET
@api
def detail(request, _player, player_id):
    _require_admin(request.user)
    player = get_object_or_404(Player.objects.select_related("user", "user__federated"), pk=player_id)
    return account_roles.details(player, request.user)


@never_cache
@require_POST
@api
def update(request, _player, player_id):
    _require_admin(request.user)
    body = _body(request)
    if not isinstance(body, dict):
        raise GameError("Requisição inválida.")
    player = account_roles.change(request.user.pk, player_id, roles=body.get("roles"),
                                  previous=body.get("previous"), reason=body.get("reason"))
    return account_roles.details(player, request.user)
