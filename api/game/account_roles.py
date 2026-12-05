"""Dotinha86 panel roles and their audit trail."""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction
from django.shortcuts import get_object_or_404

from . import chat, pilot_operations
from .models import AccountRoleChange, Player
from .services import GameError
from .wallet import WalletError

GROUPS = {"admin": "Dotinha86 · Admin", "moderator": "Dotinha86 · Moderador", "operator": "Dotinha86 · Operador"}
ROLES = (*GROUPS, "playtester")


def can_manage(user):
    return user.has_perm("game.manage_panel_accounts")


def _local_playtest(user):
    return settings.DEBUG and not hasattr(user, "federated")


def _managed_roles(player):
    names = {group.name for group in player.user.groups.all()}
    roles = [role for role, name in GROUPS.items() if name in names]
    if _local_playtest(player.user) and player.playtester:
        roles.append("playtester")
    return roles


def summary(player):
    return {"id": player.pk, "nick": player.nick or f"Conta #{player.pk}"}


def details(player, actor):
    user = player.user
    roles = _managed_roles(player)
    moderation = chat.moderation_access(user)
    effective = {"admin": can_manage(user), "moderator": moderation["review"], "operator": pilot_operations.can_view(user)}
    external = [role for role, granted in effective.items() if granted and role not in roles
                and not ("admin" in roles and role in ("moderator", "operator"))]
    if moderation["view"] and not moderation["review"]:
        external.append("moderation_view")
    return {**summary(player), "roles": roles, "external_roles": external,
            "playtest_source": "local" if _local_playtest(user) else ("central" if hasattr(user, "federated") else "unavailable"),
            "playtester": player.playtester, "editable": actor.pk != user.pk and not user.is_superuser,
            "history": list(player.role_changes.order_by("-pk").values("id", "actor_id", "before", "after", "reason", "created")[:25])}


@transaction.atomic
def change(actor_id, player_id, *, roles, previous, reason):
    if any(not isinstance(value, list) or any(not isinstance(role, str) or role not in ROLES for role in value)
           or len(value) != len(set(value)) for value in (roles, previous)):
        raise GameError("Informe uma lista válida de tipos de conta.")
    if not isinstance(reason, str) or not reason.strip() or len(reason.strip()) > 200:
        raise GameError("Informe um motivo de até 200 caracteres.")

    # Serialize assignments and recheck the operator after acquiring the lock.
    groups = {group.name: group for group in Group.objects.select_for_update().filter(name__in=GROUPS.values()).order_by("pk")}
    actor = get_user_model().objects.get(pk=actor_id)
    if not can_manage(actor):
        raise WalletError("Você não tem acesso à gestão de contas.", status=403)
    player = get_object_or_404(Player.objects.select_for_update().select_related("user"), pk=player_id)
    user = player.user
    if actor.pk == user.pk or user.is_superuser:
        raise WalletError("Esta conta é protegida e não pode ser alterada pelo painel.", status=403)
    if "playtester" in roles and not _local_playtest(user):
        raise GameError("A permissão de playtester desta conta não pode ser alterada aqui.")
    before = _managed_roles(player)
    if set(previous) != set(before):
        raise WalletError("Os acessos desta conta mudaram. Reabra a conta antes de salvar.", status=409)
    after = [role for role in ROLES if role in roles]
    if after == before:
        return player

    for role, name in GROUPS.items():
        if role in roles and role not in before:
            user.groups.add(groups[name])
        elif role in before and role not in roles:
            user.groups.remove(groups[name])
    if _local_playtest(user) and player.playtester != ("playtester" in roles):
        player.playtester = "playtester" in roles
        player.save(update_fields=["playtester"])
    AccountRoleChange.objects.create(target=player, actor=actor, before=before, after=after, reason=reason.strip())
    return player
