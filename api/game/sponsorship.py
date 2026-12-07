"""Patrocínio no servidor (PLAN-DOTA86-064, B-002): estado por conta, resgate por janela e lançamento no Ledger.

Os números e as regras estão em `dota86.sponsorship` (motor puro). Aqui só se lê a coleção, se trava a conta, se grava o
estado e se paga em Pontos. Nada aqui toca Fragmentos, Diamantes ou Marizetes. Desligado, as rotas respondem 404.
"""
import re
from collections import Counter
from datetime import datetime, time, timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from dota86 import sponsorship as SP

from . import services as S
from .models import Ledger, Player, SponsorshipState

ACTION = "sponsorship"
REQUEST_ID = re.compile(r"^[A-Za-z0-9-]{8,64}$")
KINDS = tuple(SP.RATES)                        # só time e pro


def enabled() -> bool:
    return bool(settings.DOTA86_SPONSORSHIP_ON)


def _cards(p: Player) -> list[tuple[str, str]]:
    """Todas as cartas de time e pro da conta; cada cópia conta. Anunciada em Trocas ou Leilão continua valendo até sair (D9)."""
    return list(p.cards.filter(kind__in=KINDS).values_list("kind", "rarity"))


def _saved(p: Player) -> SP.State | None:
    row = SponsorshipState.objects.filter(player=p).first()
    return SP.State(row.window, row.rate, row.carry) if row else None


def _next_window_at(now: datetime) -> str:
    """Quando cai a próxima janela (hora local do jogo)."""
    later = [h for h in SP.WINDOW_STARTS if h > now.hour]
    day = now.date() if later else now.date() + timedelta(days=1)
    return timezone.make_aware(datetime.combine(day, time(later[0] if later else SP.WINDOW_STARTS[0]))).isoformat()


def summary(p: Player) -> dict | None:
    """Para o menu e o Início: None com o Patrocínio desligado ou numa conta de playtester, sem tocar nas tabelas dele."""
    if not enabled() or p.playtester:
        return None
    now = timezone.localtime()
    rate = SP.account_rate(_cards(p))
    c = SP.claim(_saved(p), rate, SP.window_index(now))
    return {"windows": c.windows, "points": c.points, "daily_cp": SP.daily_income(rate), "rates": {k: dict(v) for k, v in SP.RATES.items()}}


def _last(p: Player) -> dict | None:
    entry = Ledger.progress(p).filter(action=ACTION).order_by("-pk").first()
    if not entry:
        return None
    return {"points": entry.points_delta, "windows": entry.detail.get("windows"), "at": entry.created.isoformat()}


def state(p: Player) -> dict:
    """Tudo o que a tela precisa: taxa, o que um resgate pagaria agora, as cartas que rendem e as faixas."""
    now = timezone.localtime()
    window = SP.window_index(now)
    cards = _cards(p)
    raw = SP.account_rate(cards)
    saved = _saved(p)
    c = SP.claim(saved, raw, window)
    counts = Counter(cards)
    return {
        "enabled": enabled(),
        "locked": bool(p.playtester),               # conta de playtester vê a tela, mas não resgata
        "rate_cp": raw,                              # centésimos de Ponto por dia, antes das faixas
        "daily_cp": SP.daily_income(raw),            # depois das faixas
        "window_cp": SP.daily_income(raw) // SP.WINDOWS_PER_DAY,
        "pending": {"windows": c.windows, "points": c.points, "rate_cp": c.rate},   # rate_cp: a que vale (a menor, D5)
        "window_hours": list(SP.WINDOW_STARTS), "max_pending": SP.MAX_PENDING,
        "next_window_at": _next_window_at(now),
        "cards": [{"kind": k, "rarity": r, "count": n, "rate_cp": SP.card_rate(k, r), "total_cp": n * SP.card_rate(k, r)}
                  for (k, r), n in sorted(counts.items(), key=lambda kv: (-kv[1] * SP.card_rate(*kv[0]), kv[0]))],
        "bands": {"ruler_cp": SP.RULER, "edges_cp": list(SP.BAND_EDGES), "percent": list(SP.BAND_PERCENT)},
        "rates": {k: dict(v) for k, v in SP.RATES.items()},
        "last": _last(p),
    }


@transaction.atomic
def claim(player_id: int, request_id) -> dict:
    """Resgata as janelas pendentes. Repetir a chave devolve o mesmo resgate sem pagar de novo; a linha travada da conta
    serializa resgates simultâneos, então o segundo da mesma janela encontra o estado já gravado e recebe o erro."""
    if not isinstance(request_id, str) or not REQUEST_ID.match(request_id):
        raise S.GameError("Pedido de resgate inválido")
    p = S._locked(player_id)
    done = Ledger.progress(p).filter(action=ACTION, detail__request=request_id).first()
    if done:
        return {"points": done.points_delta, **done.detail}
    if p.playtester:
        raise S.GameError("Esta conta não resgata o Patrocínio")
    now = timezone.localtime()
    c = SP.claim(_saved(p), SP.account_rate(_cards(p)), SP.window_index(now))
    if c.windows == 0:
        raise S.GameError("Nenhuma janela para resgatar agora")
    SponsorshipState.objects.update_or_create(
        player=p, defaults={"window": c.state.window, "rate": c.state.rate, "carry": c.state.carry})
    detail = {"request": request_id, "windows": c.windows, "rate_cp": c.rate, "daily_cp": c.daily}
    S._move(p, ACTION, points=c.points, **detail)
    return {"points": c.points, **detail}
