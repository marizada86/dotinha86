"""Perfil básico, só do próprio jogador (SPEC-DOTA86-039, B-010b). O resto do Perfil a tela já tem em GET /api/me; aqui
sai o que só o dono da conta vê. O e-mail é mascarado no servidor: o completo nunca vai para a API."""
from __future__ import annotations


def mask_email(email: str) -> str | None:
    """`guilherme@dominio.com` → `g***@dominio.com`. Sem e-mail (conta de desenvolvimento): None."""
    local, sep, domain = (email or "").strip().partition("@")
    return f"{local[0]}***@{domain}" if sep and local and domain else None


def state(user) -> dict:
    return {"email": mask_email(user.email)}
