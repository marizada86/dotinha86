"""Relógio do jogo (PLAN-DOTA86-065): quando cada coisa reseta, na hora do jogo. Só leitura; as regras continuam onde estão."""
from __future__ import annotations

from datetime import date, datetime, time, timedelta

from django.utils import timezone

from dota86 import economy as E
from dota86 import sponsorship as SP
from dota86 import wheel as W

from . import missions as M
from . import sponsorship as SPN
from . import wheel as WH
from .models import Player


def _instant(day: date, hour: int = 0) -> datetime:
    return datetime.combine(day, time(hour), tzinfo=timezone.get_default_timezone())


def _rhythms(p: Player) -> list[tuple[str, tuple[int, ...]]]:
    """(id, horas do dia em que vira). Recurso desligado ou que a conta não usa fica de fora."""
    rhythms = [("daily", (0,)), ("singles", tuple(range(0, 24, E.SINGLES_RESET_HOURS)))]
    if WH.enabled() and not WH._locked_out(p):
        rhythms.append(("wheel", tuple(range(0, 24, W.WINDOW_HOURS))))
    if SPN.enabled() and not p.playtester:
        rhythms.append(("sponsorship", SP.WINDOW_STARTS))
    return rhythms


def _marks(p: Player, today: date) -> list[dict]:
    """Os horários de hoje, em ordem, fechando na meia-noite seguinte (todo ritmo vira à meia-noite)."""
    rhythms = _rhythms(p)
    hours = sorted({hour for _, starts in rhythms for hour in starts})
    marks = [{"at": _instant(today, hour).isoformat(), "items": [key for key, starts in rhythms if hour in starts]}
             for hour in hours]
    return marks + [{"at": _instant(today + timedelta(days=1)).isoformat(), "items": [key for key, _ in rhythms]}]


def _later(today: date) -> list[dict]:
    """Viradas que não cabem na barra do dia: semana, ciclo de recompensas ou mês."""
    monday = W.week_start(today) + timedelta(days=7)
    ends: list[tuple[date, str]] = []
    if WH.enabled():
        ends.append((monday, "wheel_pool"))
    if today >= M._availability():
        ends.append((monday, "mission_week"))
        cutover = M._cutover()
        if cutover is not None and today >= cutover:
            ends.append((M._cycle_start(cutover, today) + timedelta(days=M.CYCLE_DAYS), "mission_cycle"))
        else:
            month_end = M._month_after(today)
            if cutover is None or month_end <= cutover:      # o mês que não fecha antes do ciclo não paga mais
                ends.append((month_end, "mission_month"))
    grouped: dict[date, list[str]] = {}
    for day, key in ends:
        grouped.setdefault(day, []).append(key)
    return [{"at": _instant(day).isoformat(), "items": grouped[day]} for day in sorted(grouped)]


def state(p: Player, local_now: datetime) -> dict:
    today = local_now.date()
    return {"now": local_now.isoformat(), "day_start": _instant(today).isoformat(),
            "day_end": _instant(today + timedelta(days=1)).isoformat(), "marks": _marks(p, today), "later": _later(today)}
