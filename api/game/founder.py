"""Pacote Fundador (PLAN-DOTA86-033): venda única por Pix, liberada à mão. Desligado por padrão.

O anúncio só existe com DOTA86_FOUNDER_ON=1 **e** uma data de encerramento em DOTA86_FOUNDER_UNTIL (AAAA-MM-DD, último
dia, horário de Brasília). Só contas playtester o veem, salvo com DOTA86_FOUNDER_AUDIENCE=all. O jogo não confirma pagamento: o dono confere o extrato e roda `grant_founder`.
O código Pix e a imagem do QR (web/public/founder/pix-fundador.png) trocam juntos.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone as tz

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from dota86 import perks as P

from . import services as S
from .models import Ledger, Player

PRICE = "29,90"
VIP_DAYS = 90
TITLE_ID = "fundador"
TITLE = {"id": TITLE_ID, "text": "Fundador", "rarity": "legendary"}
BRASILIA = tz(timedelta(hours=-3))
CLAIMS_LIMIT = 200


def until() -> date | None:
    try:
        return date.fromisoformat(settings.DOTA86_FOUNDER_UNTIL)
    except ValueError:
        return None


def is_open(now: datetime | None = None) -> bool:
    last = until()
    return bool(settings.DOTA86_FOUNDER_ON and last and (now or timezone.now()).astimezone(BRASILIA).date() <= last)


def sees(p: Player) -> bool:
    """O anúncio está aberto **para esta conta**: na janela e, enquanto for fase de teste, só playtester."""
    return is_open() and (settings.DOTA86_FOUNDER_AUDIENCE == "all" or p.playtester)


def state(p: Player) -> dict:
    """Para GET /api/me. A oferta (com os dados do Pix) só vai a quem está logado, pode ver e ainda não é Fundador."""
    mine = p.founder_since is not None
    offer = None
    if not mine and sees(p):
        offer = {"price": PRICE, "vip_days": VIP_DAYS, "until": until().isoformat(),
                 "pix_code": settings.DOTA86_FOUNDER_PIX, "email": settings.DOTA86_FOUNDER_EMAIL,
                 "receiver": settings.DOTA86_FOUNDER_RECEIVER,
                 "test": settings.DOTA86_FOUNDER_AUDIENCE != "all",
                 "reported": p.founder_reported.isoformat() if p.founder_reported else None}
    return {"is": mine, "offer": offer}


@transaction.atomic
def report(player_id: int) -> dict:
    """"Informar pagamento" (SPEC-DOTA86-041): um aviso por conta. Não libera nada nem prova que alguém pagou."""
    p = Player.objects.select_for_update().get(pk=player_id)
    if p.founder_since or not sees(p):
        raise S.GameError("o Pacote Fundador não está disponível para esta conta")
    if not p.founder_reported:
        p.founder_reported = timezone.now()
        p.save(update_fields=["founder_reported"])
        Ledger.objects.create(player=p, action="founder_report", points_after=p.points, fragments_after=p.fragments,
                              detail={"playtester": p.playtester})
    return state(p)


def claims() -> dict:
    """Avisos pendentes para o painel do site, do mais antigo ao mais novo. Nunca e-mail nem username da Central."""
    qs = (Player.objects.filter(founder_reported__isnull=False, founder_since__isnull=True)
          .select_related("user", "user__federated").order_by("founder_reported", "pk"))
    rows = [{"player": p.pk, "nick": p.nick or ("" if hasattr(p.user, "federated") else p.user.username),
             "reported_at": p.founder_reported.isoformat(), "playtester": p.playtester} for p in qs[:CLAIMS_LIMIT]]
    return {"total": qs.count(), "claims": rows}


@transaction.atomic
def dismiss(player_id: int, note: str = "") -> bool:
    """Tira o aviso da lista sem liberar (playtester, engano). False = não havia aviso pendente."""
    p = Player.objects.select_for_update().get(pk=player_id)
    if p.founder_since or not p.founder_reported:
        return False
    p.founder_reported = None
    p.save(update_fields=["founder_reported"])
    Ledger.objects.create(player=p, action="founder_dismiss", points_after=p.points, fragments_after=p.fragments,
                          detail={"note": note[:200]})
    return True


def _pack_perks() -> list[str]:
    return [k for k in P.PERKS if k != "deck_slots"]        # vagas de deck são repetíveis: fora do pacote


@transaction.atomic
def grant(player_id: int, note: str = "") -> bool:
    """Libera o pacote uma vez. False = já era Fundador. Funciona fora da janela (o pagamento pode ser conferido depois)."""
    p = Player.objects.select_for_update().get(pk=player_id)
    if p.founder_since:
        return False
    now = timezone.now()
    start = p.subscriber_until if p.subscriber_until and p.subscriber_until > now else now
    added = [k for k in _pack_perks() if k not in (p.perks or [])]
    set_title = not p.title
    p.founder_since = now
    p.founder_reported = None
    p.subscriber_until = start + timedelta(days=VIP_DAYS)
    p.perks = [*(p.perks or []), *added]
    if set_title:
        p.title = TITLE_ID
    p.save(update_fields=["founder_since", "founder_reported", "subscriber_until", "perks", "title"])
    Ledger.objects.create(player=p, action="founder_grant", points_after=p.points, fragments_after=p.fragments,
                          detail={"perks": added, "days": VIP_DAYS, "note": note[:200]})
    return True


@transaction.atomic
def revoke(player_id: int, note: str = "") -> bool:
    """Desfaz (reembolso): tira o selo, os dias somados e só as Melhorias que o pacote acrescentou."""
    p = Player.objects.select_for_update().get(pk=player_id)
    if not p.founder_since:
        return False
    last = Ledger.objects.filter(player=p, action="founder_grant").order_by("-pk").first()
    detail = last.detail if last else {}
    if p.subscriber_until:
        p.subscriber_until -= timedelta(days=detail.get("days", VIP_DAYS))
    p.perks = [k for k in (p.perks or []) if k not in detail.get("perks", [])]
    if p.title == TITLE_ID:
        p.title = ""
    p.founder_since = None
    p.save(update_fields=["founder_since", "subscriber_until", "perks", "title"])
    Ledger.objects.create(player=p, action="founder_revoke", points_after=p.points, fragments_after=p.fragments,
                          detail={"note": note[:200]})
    return True
