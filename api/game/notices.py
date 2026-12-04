"""Avisos do dono (SPEC-DOTA86-039, B-010a). Diferente das notas de patch: o aviso é escrito na hora, tem período e
público, e o "Entendi" é por jogador. Texto simples: a tela nunca o interpreta como HTML.

Escreve-se no admin do Django (local) ou com `manage.py notice` (no servidor, onde o admin não fica exposto)."""
from __future__ import annotations

from django.db.models import Q
from django.utils import timezone

from .models import Notice, NoticeRead, Player
from .services import GameError

HOME_LIMIT = 3


def _visible(p: Player, now):
    """Já começados e do público do jogador (os encerrados continuam no histórico)."""
    qs = Notice.objects.filter(starts__lte=now)
    return qs if p.is_subscriber else qs.exclude(audience="vip")


def state(p: Player) -> dict:
    now = timezone.now()
    seen = set(NoticeRead.objects.filter(player=p).values_list("notice_id", flat=True))
    history = [{"id": n.pk, "title": n.title, "text": n.text, "kind": n.kind, "pinned": n.pinned,
                "starts": n.starts.isoformat(), "link": n.link, "link_label": n.link_label, "ended": bool(n.ends and n.ends <= now), "read": n.pk in seen}
               for n in _visible(p, now).order_by("-starts", "-pk")]
    for notice in history:
        if not notice["ended"]:
            notice["title"] = notice["title"].replace("DOTA86+", "Dotinha+")
            notice["text"] = notice["text"].replace("DOTA86+", "Dotinha+")
    active = [n for n in history if not n["ended"]]
    # fixos ficam sempre (mesmo lidos antes), do mais antigo ao mais novo; o limite vale só para os comuns
    fixed = [n for n in reversed(active) if n["pinned"]]
    unread = [n for n in active if not n["pinned"] and not n["read"]]
    return {"home": fixed + unread[:HOME_LIMIT], "history": history}


def mark_read(p: Player, notice_id) -> dict:
    now = timezone.now()
    n = _visible(p, now).filter(Q(pk=int(notice_id))).first()
    if n is None:
        raise GameError("Aviso inexistente")
    if n.pinned and not (n.ends and n.ends <= now):
        raise GameError("Aviso fixado não sai do Início")
    NoticeRead.objects.get_or_create(player=p, notice=n)
    return state(p)
