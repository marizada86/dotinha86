"""Perfil básico, só do próprio jogador (SPEC-DOTA86-039, B-010b). O resto do Perfil a tela já tem em GET /api/me; aqui
sai o que só o dono da conta vê. O e-mail é mascarado no servidor: o completo nunca vai para a API."""
from __future__ import annotations

from dota86 import achievements as achievement_catalog
from dota86 import strength

from . import achievements, social
from .models import Player, Rating


def mask_email(email: str) -> str | None:
    """`guilherme@dominio.com` → `g***@dominio.com`. Sem e-mail (conta de desenvolvimento): None."""
    local, sep, domain = (email or "").strip().partition("@")
    return f"{local[0]}***@{domain}" if sep and local and domain else None


def state(user) -> dict:
    return {"email": mask_email(user.email)}


def public_state(viewer, nick):
    player = social.visible_to(viewer, Player.objects.filter(nick_key=nick.lower()).exclude(nick_key="")).get()
    rating = Rating.objects.filter(player=player, player__playtester=False).first()
    unlocked = player.achievements.order_by("-unlocked_at", "-pk").values_list("achievement_id", flat=True)
    badges = [achievement_catalog.BY_ID[key].name for key in unlocked if key in achievement_catalog.BY_ID][:6]
    return {
        "nick": player.nick,
        "title": achievements.title_of(player),
        "founder": player.founder_since is not None,
        "ranked": {"rating": rating.rating, "rank": strength.rank_name(rating.rating),
                   "wins": rating.wins, "losses": rating.losses} if rating else None,
        "achievements": badges,
    }
