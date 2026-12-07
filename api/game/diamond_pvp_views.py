from django.views.decorators.http import require_GET, require_http_methods, require_POST

from . import diamond_pvp as duels
from .views import _body, api


@require_http_methods(["GET", "POST"])
@api
def index(request, player):
    if request.method == "POST":
        body = _body(request)
        return duels.invite(player, body["nick"], body["deck"], body["stake"], body["nonce"],
                            confirmed=body.get("confirmed"))
    return duels.state(player)


@require_POST
@api
def respond(request, player, duel_id):
    body = _body(request)
    return duels.respond(player, duel_id, body["action"], deck=body.get("deck"), stake=body.get("stake"),
                         confirmed=body.get("confirmed"))


@require_GET
@api
def battle(request, player, duel_id):
    return duels.battle(player, duel_id)


@require_POST
@api
def reconcile(request, player):
    return {"closed": duels.settle_due(player)}
