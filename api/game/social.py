"""Vínculos entre jogadores, com escritas serializadas pelos IDs das contas."""
from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import Friendship, Player, PlayerBlock, ProfilePreference
from .services import GameError

Status = Friendship.Status
Visibility = ProfilePreference.Visibility
MAX_FRIENDS = 100
MAX_PENDING = 10
MAX_DAILY_REQUESTS = 10


def involving(player_id):
    return Q(first_id=player_id) | Q(second_id=player_id)


def blocks_involving(player_id):
    return Q(blocker_id=player_id) | Q(blocked_id=player_id)


def visibility(player):
    preference = getattr(player, "profile_preference", None)
    return preference.visibility if preference else Visibility.PUBLIC


def visible_to(viewer, players):
    friends = Friendship.objects.filter(involving(viewer.pk), status=Status.ACCEPTED)
    blocks = PlayerBlock.objects.filter(blocks_involving(viewer.pk))
    public = Q(profile_preference__isnull=True) | Q(profile_preference__visibility=Visibility.PUBLIC)
    friend = Q(pk__in=friends.values("first_id")) | Q(pk__in=friends.values("second_id"))
    allowed = public | (Q(profile_preference__visibility=Visibility.FRIENDS) & friend)
    blocked = Q(pk__in=blocks.values("blocker_id")) | Q(pk__in=blocks.values("blocked_id"))
    return players.filter(user__is_active=True).filter(Q(pk=viewer.pk) | (allowed & ~blocked))


@transaction.atomic
def set_visibility(player, value):
    if value not in Visibility.values:
        raise GameError("Escolha uma opção de privacidade válida.")
    player = Player.objects.select_for_update().get(pk=player.pk)
    ProfilePreference.objects.update_or_create(player=player, defaults={"visibility": value})
    return {"visibility": value}


def _sent_by(player_id):
    return Q(first_id=player_id, requested_by_first=True) | Q(second_id=player_id, requested_by_first=False)


def _at_capacity(player_id):
    return Friendship.objects.filter(involving(player_id), status=Status.ACCEPTED).count() >= MAX_FRIENDS


def _summary(player):
    return {"id": player.pk, "nick": player.nick}


def state(player):
    result = {"friends": [], "incoming": [], "outgoing": [], "blocked": []}
    links = Friendship.objects.filter(involving(player.pk), status__in=(Status.PENDING, Status.ACCEPTED))
    links = links.select_related("first__user", "second__user").order_by("-requested_at", "pk")
    for link in links:
        own_first = link.first_id == player.pk
        other = link.second if own_first else link.first
        if not other.user.is_active:
            continue
        key = "friends" if link.status == Status.ACCEPTED else (
            "outgoing" if own_first == link.requested_by_first else "incoming"
        )
        result[key].append(_summary(other))
    blocks = PlayerBlock.objects.filter(blocker=player).select_related("blocked").order_by("blocked__nick_key", "pk")
    result["blocked"] = [_summary(block.blocked) for block in blocks]
    return result


@transaction.atomic
def change(player, action, *, nick=None, target_id=None):
    if action not in ("request", "accept", "decline", "cancel", "remove", "block", "unblock"):
        raise GameError("Ação de amizade inválida.")
    by_nick = action == "request" or (action == "block" and target_id is None)
    if by_nick:
        if not isinstance(nick, str) or not nick.strip() or len(nick.strip()) > 16:
            raise GameError("Informe o nick do jogador.")
        target_id = Player.objects.filter(nick_key=nick.strip().lower()).values_list("pk", flat=True).first()
    if type(target_id) is not int or not 0 < target_id <= 2**63 - 1 or target_id == player.pk:
        raise GameError("Jogador indisponível.")

    ids = sorted((player.pk, target_id))
    locked = list(Player.objects.select_for_update().filter(pk__in=ids).order_by("pk"))
    if len(locked) != 2:
        raise GameError("Jogador indisponível.")
    first_id, second_id = ids
    own_first = first_id == player.pk
    player = locked[0 if own_first else 1]
    other = locked[1 if own_first else 0]
    if by_nick and other.nick_key != nick.strip().lower():
        raise GameError("Jogador indisponível.")
    pair = Friendship.objects.filter(first_id=first_id, second_id=second_id)
    own_block = PlayerBlock.objects.filter(blocker=player, blocked=other)
    if action == "unblock":
        own_block.delete()
        return {"ok": True}
    if action == "block":
        PlayerBlock.objects.get_or_create(blocker=player, blocked=other)
        pair.update(status=Status.CLOSED)
        return {"ok": True}
    if not other.user.is_active or own_block.exists() or PlayerBlock.objects.filter(blocker=other, blocked=player).exists():
        raise GameError("Jogador indisponível.")

    link = pair.first()
    now = timezone.now()
    if action == "request":
        _request(player, other, link, ids, own_first, now)
    else:
        _respond(player, other, link, action, own_first)
    return {"ok": True}


def _request(player, other, link, ids, own_first, now):
    if not player.nick or not other.nick:
        raise GameError("Escolha um nick antes de usar Amigos.")
    since = now - timedelta(days=1)
    if link and (link.status != Status.CLOSED or link.requested_at > since):
        raise GameError("Já existe um vínculo ou pedido recente com esse jogador.")
    sent = Friendship.objects.filter(_sent_by(player.pk))
    if (sent.filter(status=Status.PENDING).count() >= MAX_PENDING
            or sent.filter(requested_at__gt=since).count() >= MAX_DAILY_REQUESTS):
        raise GameError("Você atingiu o limite de pedidos de amizade.")
    if _at_capacity(player.pk) or _at_capacity(other.pk):
        raise GameError("Limite de amizades atingido.")
    Friendship.objects.update_or_create(first_id=ids[0], second_id=ids[1], defaults={
        "requested_by_first": own_first, "requested_at": now, "status": Status.PENDING,
    })


def _respond(player, other, link, action, own_first):
    if not link:
        raise GameError("Vínculo de amizade não encontrado.")
    if action == "remove" and link.status == Status.ACCEPTED:
        link.status = Status.CLOSED
    elif link.status == Status.PENDING:
        sender = link.requested_by_first == own_first
        if action in ("accept", "decline") and not sender:
            if action == "accept" and (_at_capacity(player.pk) or _at_capacity(other.pk)):
                raise GameError("Limite de amizades atingido.")
            link.status = Status.ACCEPTED if action == "accept" else Status.CLOSED
        elif action == "cancel" and sender:
            link.status = Status.CLOSED
        else:
            raise GameError("Ação indisponível para este pedido.")
    else:
        raise GameError("Ação indisponível para este vínculo.")
    link.save(update_fields=["status"])
