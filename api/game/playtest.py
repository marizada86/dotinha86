"""Permissão do modo playtester (PLAN-DOTA86-011 §1, SPEC-DOTA86-012 PT0).

A permissão vem do central: o campo booleano `marizverso_playtester` na introspecção do cliente `dota86`. O Dota86
espelha o valor em `Player.playtester` no login e reconfere a cada `RECHECK` ao usar o modo. Tudo falha fechado:
campo ausente, falso, erro de rede ou federação desligada → não é playtester.

Contas de desenvolvimento (sem identidade federada) só são playtester com DEBUG e marcadas no admin.
"""
from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import Player

CLAIM = "marizverso_playtester"
RECHECK = timedelta(minutes=5)


class Denied(Exception):
    """Rota do modo playtester sem a permissão: a API responde 403 (PLAN-011 §1, PS1)."""


def claim_value(proof: dict | None) -> bool:
    """Só o booleano True liga o modo (PC1)."""
    return isinstance(proof, dict) and proof.get(CLAIM) is True


def is_casual(p: Player) -> bool:
    """Ponto único da decisão (PLAN-011 §7): toda partida da conta playtester é casual."""
    return bool(p.playtester)


def sync_from_proof(p: Player, proof: dict | None) -> None:
    """Grava o valor que o central mandou (login ou reintrospecção)."""
    p.playtester = claim_value(proof)
    p.playtester_checked = timezone.now()
    p.save(update_fields=["playtester", "playtester_checked"])


def check(request, p: Player) -> bool:
    """Reconfere a permissão antes de usar o modo (`/api/playtest/*`, PT2). Cache de RECHECK."""
    federated = hasattr(request.user, "federated")
    if not federated:
        # conta de dev: vale o que o admin marcou, e só com DEBUG
        return bool(settings.DEBUG and p.playtester)
    if p.playtester_checked and timezone.now() - p.playtester_checked < RECHECK:
        return bool(p.playtester)
    from . import federation as F
    try:
        _, token = F.configured().token_for(request)
        proof = F.configured().introspect(token)
    except Exception:       # rede, revogação, federação desligada: falha fechada
        proof = None
    sync_from_proof(p, proof)
    return bool(p.playtester)
