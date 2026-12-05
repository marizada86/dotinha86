"""Missões por dia civil e resgates sobre eventos confirmados do jogo."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from uuid import NAMESPACE_URL, uuid5

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from dota86 import economy as E

from . import services as S
from .models import FederatedIdentity, Ledger

WEEKLY_DAYS = 5
MONTHLY_MARIZETES = 3
CHESTS = {"chest_starter", "chest_free", "chest_paid", "chest_themed"}
WORKSHOP = {"forge", "fuse", "fuse_batch", "repair", "burn", "train", "train_batch", "dismantle", "auto_repair"}
COUNTED_ACTIONS = CHESTS | WORKSHOP | {"match_reward", "mission_deck_edit"}
WEEKLY_ACTION = "mission_weekly"
MONTHLY_ACTION = "mission_monthly_pending"


def _month_after(day: date) -> date:
    return (day.replace(day=28) + timedelta(days=4)).replace(day=1)


def _week_start(day: date) -> date:
    return day - timedelta(days=day.weekday())


def _availability() -> date:
    return date.fromisoformat(settings.DOTA86_MISSIONS_START)


def _midnight(day):
    return datetime.combine(day, time.min, tzinfo=timezone.get_default_timezone())


def _counts(p, start, end):
    rows = (Ledger.progress(p).filter(action__in=COUNTED_ACTIONS, created__gte=_midnight(max(start, _availability())),
                                     created__lt=_midnight(end)).values_list("created", "action"))
    counts = defaultdict(Counter)
    for created, action in rows:
        bucket = ("career" if action == "match_reward" else "chest" if action in CHESTS else
                  "workshop" if action in WORKSHOP else "deck")
        counts[timezone.localdate(created, timezone.get_default_timezone())][bucket] += 1
    return counts


def _tasks(count):
    return [
        {"id": "participar", "matches": 1, "collector": "chest",
         "done": count["career"] >= 1 or count["chest"] > 0},
        {"id": "preparar", "matches": 2, "collector": "workshop",
         "done": count["career"] >= 2 or count["workshop"] > 0},
        {"id": "evoluir", "matches": 3, "collector": "deck",
         "done": count["career"] >= 3 or count["deck"] > 0},
    ]


def _operation_id(player, kind, start):
    # O crédito mensal pertence à conta, inclusive se o progresso do jogo mudar de geração.
    owner = str(player.pk) if kind == "month" else f"{player.pk}/{player.progress_generation}"
    return uuid5(NAMESPACE_URL, f"dotinha86/missions/{owner}/{kind}/{start.isoformat()}")


def _period(p, kind, start, end, counts, today, granted, linked):
    done = sum(all(task["done"] for task in _tasks(counts[day])) for day in counts if start <= day < end)
    target = WEEKLY_DAYS if kind == "week" else (end - start).days
    operation = _operation_id(p, kind, start)
    if operation in granted:
        status = "pending_wallet" if kind == "month" else "claimed"
    elif kind == "month" and start < _availability():
        status = "transition"
    elif done >= target:
        status = "link_required" if kind == "month" and not linked else "claimable"
    else:
        status = "in_progress" if today < end else "closed"
    return {"period": start.isoformat(), "done": done, "target": target, "status": status,
            "days_remaining": max(0, (end - max(start, today)).days),
            "reward": E.CHEST_PRICE if kind == "week" else MONTHLY_MARIZETES}


def state(p) -> dict:
    today = timezone.localdate(timezone=timezone.get_default_timezone())
    week, month = _week_start(today), today.replace(day=1)
    old_week, old_month = week - timedelta(days=7), (month - timedelta(days=1)).replace(day=1)
    counts = _counts(p, min(old_week, old_month), today + timedelta(days=1))
    periods = {
        "week": [(week, week + timedelta(days=7)), (old_week, week)],
        "month": [(month, _month_after(month)), (old_month, month)],
    }
    operations = [_operation_id(p, kind, start) for kind, windows in periods.items() for start, _ in windows]
    granted = set(p.ledger.filter(operation_id__in=operations).values_list("operation_id", flat=True))
    linked = FederatedIdentity.objects.filter(user_id=p.user_id).exists()
    result = {kind: [_period(p, kind, start, end, counts, today, granted, linked) for start, end in windows]
              for kind, windows in periods.items()}
    return {"day": today.isoformat(), "enabled": today >= _availability(), "tasks": _tasks(counts[today]),
            "matches": counts[today]["career"], "week": result["week"], "month": result["month"]}


@transaction.atomic
def claim(player_id, kind, period):
    p = S._locked(player_id)
    if kind not in ("week", "month") or not isinstance(period, str):
        raise S.GameError("Período de missão inválido")
    now = state(p)
    eligible = next((entry for entry in now[kind] if entry["period"] == period), None)
    if eligible and eligible["status"] in ("claimed", "pending_wallet"):
        return now
    if not eligible or eligible["status"] != "claimable":
        raise S.GameError("O prêmio ainda não está disponível")
    operation = _operation_id(p, kind, date.fromisoformat(period))
    if kind == "week":
        p.points += E.CHEST_PRICE
        p.save(update_fields=["points"])
        action, delta, detail = WEEKLY_ACTION, E.CHEST_PRICE, {"period": period}
    else:
        action, delta, detail = MONTHLY_ACTION, 0, {"period": period, "marizetes": MONTHLY_MARIZETES}
    Ledger.objects.create(player=p, action=action, operation_id=operation, points_delta=delta,
                          points_after=p.points, fragments_after=p.fragments, detail=detail)
    return state(p)
