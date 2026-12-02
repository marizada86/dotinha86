"""Pedir personagem (PLAN-DOTA86-019 B-007, SPEC-DOTA86-017): serviços. As regras puras vêm de `dota86.charrequests`.

Sem moeda e sem Ledger. Quem decide é só o dono, no admin; nada aqui muda o catálogo.
"""
from __future__ import annotations

from django.db import IntegrityError, transaction
from django.utils import timezone

from dota86 import charrequests as CR

from . import services as S
from .models import CharacterRequest, Player, RequestVote


def _catalog_names(kind: str) -> dict[str, str]:
    """nome normalizado → id, das cartas do catálogo do tipo."""
    cat = S.catalog()
    pool = {"pro": cat.pros, "hero": cat.heroes, "item": cat.items, "team": cat.teams}[kind]
    return {CR.normalize_name(c.name): cid for cid, c in pool.items()}


def _today_new(p: Player) -> int:
    return CharacterRequest.objects.filter(requester=p, created__date=timezone.localdate()).count()


def _today_votes(p: Player) -> int:
    return RequestVote.objects.filter(player=p, created__date=timezone.localdate()).count()


def _open_count(p: Player) -> int:
    return CharacterRequest.objects.filter(requester=p, status__in=CR.OPEN).count()


def _check_eligible(p: Player) -> None:
    if p.playtester:
        raise S.GameError("Conta de playtester não faz pedidos")
    if p.starter_chests_left > 0:
        raise S.GameError("Abra o pacote inicial antes de pedir personagens")


def _vote(p: Player, req: CharacterRequest) -> None:
    if RequestVote.objects.filter(request=req, player=p).exists():
        raise S.GameError("Você já apoiou este pedido")
    if _today_votes(p) >= CR.VOTES_PER_DAY:
        raise S.GameError("Limite diário de apoios atingido")
    RequestVote.objects.create(request=req, player=p)
    CharacterRequest.objects.filter(pk=req.pk).update(votes=req.votes + 1)
    req.votes += 1


def request_json(r: CharacterRequest, p: Player, voted: set[int], *, private: bool = False) -> dict:
    """Lista pública: sem autor e sem motivo. `private` (meus pedidos) acrescenta motivo, link e nota."""
    d = {"id": r.pk, "kind": r.kind, "name": r.name, "votes": r.votes, "status": r.status, "season": r.season,
         "mine": r.requester_id == p.pk, "voted": r.pk in voted}
    if private:
        d.update({"reason": r.reason, "ref": r.ref, "note": r.note, "created": r.created.isoformat()})
    return d


def _voted_ids(p: Player) -> set[int]:
    return set(RequestVote.objects.filter(player=p).values_list("request_id", flat=True))


@transaction.atomic
def create_or_vote(player_id: int, kind: str, name: str, ref: str = "", note: str = "") -> dict:
    """Cria o pedido ou, se o nome já foi pedido, registra +1. Devolve {"request": {...}, "created": bool}."""
    p = S._locked(player_id)
    _check_eligible(p)
    if kind not in CR.KINDS:
        raise S.GameError("Tipo de carta inválido")
    name, note, ref = CR.clean_text(name, CR.NAME_MAX), CR.clean_text(note, CR.NOTE_MAX), CR.clean_text(ref, CR.REF_MAX)
    if len(CR.normalize_name(name)) < 2:
        raise S.GameError("Escreva o nome da carta")
    if CR.has_link(name) or CR.has_link(note):
        raise S.GameError("Nome e nota não aceitam links; use o campo de referência")
    if not CR.valid_ref(ref):
        raise S.GameError("Referência inválida: use um link da Liquipedia (dota2), do OpenDota (jogador) ou opendota:número")
    key = CR.norm_key(kind, name)
    found = _catalog_names(kind).get(CR.normalize_name(name))
    if found:
        raise S.GameError("Já existe no catálogo")
    voted = _voted_ids(p)
    existing = CharacterRequest.objects.select_for_update().exclude(status="rejected").filter(norm_key=key).first()
    if existing is None:
        if _today_new(p) >= CR.NEW_PER_DAY:
            raise S.GameError("Limite diário de pedidos novos atingido")
        if _open_count(p) >= CR.OPEN_MAX:
            raise S.GameError("Você já tem pedidos abertos demais; espere o dono responder")
        try:
            with transaction.atomic():
                req = CharacterRequest.objects.create(kind=kind, name=name, ref=ref, note=note, norm_key=key, requester=p)
                RequestVote.objects.create(request=req, player=p)
            return {"request": request_json(req, p, voted | {req.pk}, private=True), "created": True}
        except IntegrityError:                     # outro jogador pediu o mesmo nome no mesmo instante: vira +1
            existing = CharacterRequest.objects.exclude(status="rejected").filter(norm_key=key).first()
            if existing is None:
                raise
    if existing.status not in CR.LIVE:
        raise S.GameError("Já existe no catálogo")
    _vote(p, existing)
    return {"request": request_json(existing, p, voted | {existing.pk}), "created": False}


@transaction.atomic
def vote(player_id: int, request_id: int) -> dict:
    p = S._locked(player_id)
    _check_eligible(p)
    req = CharacterRequest.objects.select_for_update().get(pk=request_id)
    if req.status not in CR.LIVE:
        raise S.GameError("Este pedido não aceita mais apoios")
    _vote(p, req)
    return request_json(req, p, _voted_ids(p))


def list_top(p: Player) -> list[dict]:
    voted = _voted_ids(p)
    qs = CharacterRequest.objects.filter(status__in=CR.LIVE).order_by("-votes", "created")[:100]
    return [request_json(r, p, voted) for r in qs]


def list_mine(p: Player) -> list[dict]:
    """Os pedidos do jogador, com motivo, link e nota. Abrir a lista marca as mudanças como vistas."""
    voted = _voted_ids(p)
    rows = list(CharacterRequest.objects.filter(requester=p).order_by("-created"))
    CharacterRequest.objects.filter(requester=p, requester_seen=False).update(requester_seen=True)
    return [request_json(r, p, voted, private=True) for r in rows]


def search(p: Player, kind: str, q: str) -> dict:
    """Antes de enviar: cartas do catálogo e pedidos abertos com nome parecido."""
    norm = CR.normalize_name(q)
    if kind not in CR.KINDS or len(norm) < 2:
        return {"catalog": [], "requests": []}
    cat = S.catalog()
    pool = {"pro": cat.pros, "hero": cat.heroes, "item": cat.items, "team": cat.teams}[kind]
    found = [{"id": cid, "name": c.name, "kind": kind} for cid, c in pool.items() if norm in CR.normalize_name(c.name)][:5]
    voted = _voted_ids(p)
    reqs = CharacterRequest.objects.filter(status__in=CR.LIVE, kind=kind, norm_key__contains=norm).order_by("-votes")[:5]
    return {"catalog": found, "requests": [request_json(r, p, voted) for r in reqs]}


def summary(p: Player) -> dict:
    """Para GET /api/me: avisos não vistos, pedidos abertos e quantos pedidos novos ainda cabem hoje."""
    mine = CharacterRequest.objects.filter(requester=p)
    return {"unseen": mine.filter(requester_seen=False, status__in=CR.FINAL).count(),
            "open": mine.filter(status__in=CR.OPEN).count(),
            "left_today": max(0, CR.NEW_PER_DAY - _today_new(p)),
            "enabled": not p.playtester and p.starter_chests_left == 0}
