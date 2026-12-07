"""Comunidade (PLAN-DOTA86-068): votações consultivas criadas no painel e os avisos do painel.

Um voto por conta, trocável até encerrar. A parcial só aparece para quem votou; encerrada, para todos. Só totais saem:
ninguém vê o voto de outro. Nada aqui muda o jogo sozinho. Desligada por padrão (DOTA86_COMMUNITY_ON)."""
from __future__ import annotations

from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Prefetch
from django.http import Http404
from django.utils import timezone

from .models import CommunityLog, Notice, Player, Poll, PollOption, PollVote
from .services import GameError

MIN_OPTIONS, MAX_OPTIONS = 2, 6
DEFAULT_DAYS, MAX_DAYS = 7, 30
CLOSED_LIMIT = 20
CARD_KINDS = ("hero", "pro", "item", "team")


def enabled() -> bool:
    return settings.DOTA86_COMMUNITY_ON


def require_enabled() -> None:
    if not enabled():
        raise Http404("não encontrado")


def can_manage(user) -> bool:
    return user.has_perm("game.manage_community")


def _can_vote(p: Player) -> bool:
    """Toda conta com nick. Conta de desenvolvimento usa o nome de usuário como nick."""
    return bool(p.nick) or not hasattr(p.user, "federated")


def _open(now):
    return Poll.objects.filter(status=Poll.Status.OPEN, closes__gt=now)


def phase(poll: Poll, now) -> str:
    """"closed" também quando o prazo passou: não há agendador para virar o estado no banco."""
    if poll.status == Poll.Status.OPEN and poll.closes <= now:
        return Poll.Status.CLOSED
    return poll.status


def summary(p: Player, user) -> dict | None:
    """Para GET /api/me. None com a Comunidade desligada."""
    if not enabled():
        return None
    pending = _open(timezone.now()).exclude(votes__player=p).count() if _can_vote(p) else 0
    out = {"pending": pending, "manage": can_manage(user)}
    from . import posts                      # o Mural (PLAN-DOTA86-071) depende deste módulo
    if posts.enabled():
        out["posts"] = posts.summary(user)
    return out


def _with_options(qs):
    # os bytes das imagens só saem pela rota de imagem
    return qs.prefetch_related(Prefetch("options", queryset=PollOption.objects.defer("image").order_by("position", "pk")))


def _totals(polls) -> dict:
    rows = PollVote.objects.filter(poll__in=polls).values("option_id").annotate(n=Count("pk"))
    return {r["option_id"]: r["n"] for r in rows}


def _poll_json(poll: Poll, now, mine: int | None, totals: dict, reveal: bool) -> dict:
    state_now = phase(poll, now)
    show = reveal and state_now != Poll.Status.CANCELLED
    options = []
    for o in poll.options.all():
        row = {"id": o.pk, "label": o.label, "alt": o.alt,
               "image": f"/api/community/images/{o.pk}?v={o.image_hash}" if o.image_hash else None}
        if show:
            row["votes"] = totals.get(o.pk, 0)
        options.append(row)
    return {"id": poll.pk, "title": poll.title, "text": poll.text, "kind": poll.kind, "state": state_now,
            "closes": poll.closes.isoformat() if poll.closes else None,
            "card": {"kind": poll.card_kind, "card_id": poll.card_id} if poll.card_id else None,
            "decision": poll.decision, "cancel_reason": poll.cancel_reason, "mine": mine,
            "total": sum(o["votes"] for o in options) if show else None, "options": options}


def state(p: Player) -> dict:
    now = timezone.now()
    opened = list(_with_options(_open(now).order_by("closes", "pk")))
    over = list(_with_options(Poll.objects.exclude(status=Poll.Status.DRAFT).exclude(pk__in=[x.pk for x in opened])
                              .order_by("-published", "-pk"))[:CLOSED_LIMIT])
    mine = dict(PollVote.objects.filter(player=p, poll__in=opened + over).values_list("poll_id", "option_id"))
    totals = _totals(opened + over)
    rows = [_poll_json(x, now, mine.get(x.pk), totals, x.pk in mine) for x in opened]
    rows.sort(key=lambda r: r["mine"] is not None)          # as que faltam votar primeiro
    return {"can_vote": _can_vote(p), "open": rows,
            "closed": [_poll_json(x, now, mine.get(x.pk), totals, True) for x in over]}


@transaction.atomic
def vote(p: Player, poll_id: int, option_id) -> dict:
    if not _can_vote(p):
        raise GameError("Escolha um nick para votar.")
    poll = Poll.objects.select_for_update().filter(pk=poll_id).exclude(status=Poll.Status.DRAFT).first()
    if poll is None:
        raise Http404("votação não encontrada")
    if phase(poll, timezone.now()) != Poll.Status.OPEN:
        raise GameError("Esta votação já encerrou.")
    option = (poll.options.defer("image").filter(pk=option_id).first()
              if type(option_id) is int and 0 < option_id < 2**62 else None)
    if option is None:
        raise GameError("Opção inválida.")
    PollVote.objects.update_or_create(poll=poll, player=p, defaults={"option": option})
    return state(p)


# --- Painel -----------------------------------------------------------------------------------------------------

def _log(actor, action: str, poll: Poll | None = None, notice: Notice | None = None, detail: str = "") -> None:
    CommunityLog.objects.create(actor=actor, action=action, poll_ref=poll.pk if poll else None,
                                notice_ref=notice.pk if notice else None, detail=detail[:200])


def _text(value, name: str, limit: int, required: bool = True) -> str:
    if value is None and not required:
        return ""
    if not isinstance(value, str) or len(value.strip()) > limit or (required and not value.strip()):
        raise GameError(f"{name}: informe até {limit} caracteres.")
    return value.strip()


def _days(value, default: int | None = DEFAULT_DAYS) -> int | None:
    if value is None or value == "":
        return default
    if type(value) is not int or not 1 <= value <= MAX_DAYS:
        raise GameError(f"Prazo: de 1 a {MAX_DAYS} dias.")
    return value


def panel_state() -> dict:
    now = timezone.now()
    polls = list(_with_options(Poll.objects.order_by("-pk"))[:50])
    totals = _totals(polls)
    rows = [{**_poll_json(x, now, None, totals, x.status != Poll.Status.DRAFT), "days": x.days} for x in polls]
    notices = [{"id": n.pk, "title": n.title, "kind": n.kind, "pinned": n.pinned, "audience": n.audience,
                "ended": bool(n.ends and n.ends <= now)}
               for n in Notice.objects.order_by("-starts", "-pk")[:50]]
    return {"polls": rows, "notices": notices, "notice_kinds": Notice.KINDS,
            "limits": {"min": MIN_OPTIONS, "max": MAX_OPTIONS, "days": DEFAULT_DAYS, "max_days": MAX_DAYS}}


@transaction.atomic
def save_draft(actor, body: dict, poll_id: int | None = None) -> int:
    """Cria ou altera um rascunho. A opção que vem com `id` mantém a imagem já enviada."""
    if poll_id is None:
        poll = Poll()
    else:
        poll = Poll.objects.select_for_update().filter(pk=poll_id).first()
        if poll is None:
            raise Http404("votação não encontrada")
        if poll.status != Poll.Status.DRAFT:
            raise GameError("Só um rascunho pode ser editado.")
    kind = body.get("kind")
    if kind not in Poll.Kind.values:
        raise GameError("Tipo de votação inválido.")
    options = body.get("options")
    if not isinstance(options, list) or not MIN_OPTIONS <= len(options) <= MAX_OPTIONS \
            or not all(isinstance(o, dict) for o in options):
        raise GameError(f"Informe de {MIN_OPTIONS} a {MAX_OPTIONS} opções.")
    card = body.get("card") or None
    if card is not None and (not isinstance(card, dict) or card.get("kind") not in CARD_KINDS):
        raise GameError("Carta da moldura inválida.")
    framed = kind == Poll.Kind.IMAGE and card is not None
    poll.title = _text(body.get("title"), "Título", 80)
    poll.text = _text(body.get("text"), "Explicação", 400, required=False)
    poll.kind = kind
    poll.days = _days(body.get("days"))
    poll.card_kind = card["kind"] if framed else ""
    poll.card_id = _text(card.get("card_id"), "Carta", 60) if framed else ""
    poll.save()
    old = set(poll.options.values_list("pk", flat=True))
    kept = set()
    for position, data in enumerate(options):
        ident = data.get("id")
        fields = {"position": position, "label": _text(data.get("label"), "Opção", 60),
                  "alt": _text(data.get("alt"), "Descrição da imagem", 120, required=False)}
        if ident is None:
            kept.add(PollOption.objects.create(poll=poll, **fields).pk)
        elif type(ident) is int and ident in old and ident not in kept:
            PollOption.objects.filter(pk=ident).update(**fields)
            kept.add(ident)
        else:
            raise GameError("Opção desconhecida. Reabra a votação.")
    poll.options.exclude(pk__in=kept).delete()
    _log(actor, "poll_save", poll)
    return poll.pk


@transaction.atomic
def act(actor, poll_id: int, action: str, body: dict) -> None:
    poll = Poll.objects.select_for_update().filter(pk=poll_id).first()
    if poll is None:
        raise Http404("votação não encontrada")
    now = timezone.now()
    state_now = phase(poll, now)
    detail = ""
    if action == "publish":
        if state_now != Poll.Status.DRAFT:
            raise GameError("Esta votação já foi publicada.")
        options = list(poll.options.defer("image"))
        if poll.kind == Poll.Kind.IMAGE and not all(o.image_hash and o.alt for o in options):
            raise GameError("Cada opção precisa de imagem e de descrição.")
        poll.status, poll.published, poll.closes = Poll.Status.OPEN, now, now + timedelta(days=poll.days)
    elif action == "unpublish":
        if state_now != Poll.Status.OPEN or poll.votes.exists():
            raise GameError("Só volta para rascunho uma votação aberta e sem nenhum voto.")
        poll.status, poll.published, poll.closes = Poll.Status.DRAFT, None, None
    elif action == "close":
        if state_now != Poll.Status.OPEN:
            raise GameError("A votação não está aberta.")
        poll.status, poll.closes = Poll.Status.CLOSED, now
    elif action == "cancel":
        if state_now != Poll.Status.OPEN:
            raise GameError("Só uma votação aberta pode ser cancelada.")
        detail = _text(body.get("reason"), "Motivo", 200)
        poll.status, poll.closes, poll.cancel_reason = Poll.Status.CANCELLED, now, detail
    elif action == "decide":
        if state_now != Poll.Status.CLOSED:
            raise GameError("A decisão é registrada depois que a votação encerra.")
        detail = _text(body.get("decision"), "Decisão", 400)
        poll.status, poll.decision = Poll.Status.CLOSED, detail
    elif action == "delete":
        if state_now != Poll.Status.DRAFT:
            raise GameError("Só um rascunho pode ser apagado.")
        _log(actor, "poll_delete", poll, detail=poll.title)
        poll.delete()
        return
    else:
        raise Http404("ação desconhecida")
    poll.save()
    _log(actor, f"poll_{action}", poll, detail=detail)


@transaction.atomic
def add_notice(actor, body: dict) -> None:
    now = timezone.now()
    days = _days(body.get("days"), default=None)
    kind = body.get("kind") or "aviso"
    notice = Notice(title=_text(body.get("title"), "Título", 80), text=_text(body.get("text"), "Texto", 400),
                    kind=kind, pinned=body.get("pinned") is True, audience="vip" if body.get("vip") is True else "all",
                    link=_text(body.get("link"), "Link", 200, required=False),
                    link_label=_text(body.get("link_label"), "Rótulo do link", 30, required=False),
                    starts=now, ends=now + timedelta(days=days) if days else None)
    try:
        notice.full_clean()
    except ValidationError as e:
        raise GameError("; ".join(m for msgs in e.message_dict.values() for m in msgs)) from e
    notice.save()
    _log(actor, "notice_add", notice=notice, detail=notice.title)


@transaction.atomic
def end_notice(actor, notice_id: int) -> None:
    notice = Notice.objects.select_for_update().filter(pk=notice_id).first()
    if notice is None:
        raise Http404("aviso não encontrado")
    now = timezone.now()
    if notice.ends and notice.ends <= now:
        raise GameError("Este aviso já está encerrado.")
    notice.ends = now
    notice.save(update_fields=["ends"])
    _log(actor, "notice_end", notice=notice, detail=notice.title)
