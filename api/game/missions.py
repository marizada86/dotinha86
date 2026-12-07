"""Missões por dia civil e resgates sobre eventos confirmados do jogo."""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import date, datetime, time, timedelta
from uuid import NAMESPACE_URL, uuid5

from django.conf import settings
from django.db import transaction
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.utils import timezone

from dota86 import economy as E

from . import services as S
from . import diamonds as D
from . import vip_shop as VS
from .models import DiamondEntry, FederatedIdentity, Ledger

WEEKLY_DAYS = 5
MONTHLY_PRIZE = 3                    # Diamantes com a Loja VIP ligada; sem ela, registro em Marizetes
MONTHLY_SOURCE = "mission_monthly"
CHESTS = {"chest_starter", "chest_free", "chest_paid", "chest_themed", "chest_mission"}
WORKSHOP = {"forge", "fuse", "fuse_batch", "repair", "burn", "train", "train_batch", "dismantle", "auto_repair"}
COUNTED_ACTIONS = CHESTS | WORKSHOP | {"match_reward", "mission_deck_edit"}
WEEKLY_ACTION = "mission_weekly"
MONTHLY_ACTION = "mission_monthly_pending"
DAILY_ACTION = "mission_daily_fragments"
CYCLE_ACTION = "mission_cycle_reward"
DAILY_FRAGMENTS = 55
CYCLE_WEEK_DAYS = 6
CYCLE_DAYS = 28
CYCLE_REWARDS = ((1, 111, 0), (2, 222, 0), (3, 333, 0), (0, 0, 3))


def _month_after(day: date) -> date:
    return (day.replace(day=28) + timedelta(days=4)).replace(day=1)


def _week_start(day: date) -> date:
    return day - timedelta(days=day.weekday())


def _availability() -> date:
    return date.fromisoformat(settings.DOTA86_MISSIONS_START)


def _cutover():
    value = settings.DOTA86_MISSIONS_CYCLE_START
    return date.fromisoformat(value) if value else None


def _account_operation(player, kind, start, part):
    return uuid5(NAMESPACE_URL, f"dotinha86/missions/{player.pk}/{kind}/{start.isoformat()}/{part}")


def _midnight(day):
    return datetime.combine(day, time.min, tzinfo=timezone.get_default_timezone())


def _counts(p, start, end):
    rows = (Ledger.progress(p).filter(action__in=COUNTED_ACTIONS, created__gte=_midnight(max(start, _availability())),
                                     created__lt=_midnight(end))
            .annotate(day=TruncDate("created", tzinfo=timezone.get_default_timezone()))
            .values("day", "action").annotate(total=Count("pk")).values_list("day", "action", "total"))
    counts = defaultdict(Counter)
    for day, action, total in rows:
        bucket = ("career" if action == "match_reward" else "chest" if action in CHESTS else
                  "workshop" if action in WORKSHOP else "deck")
        counts[day][bucket] += total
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


def grant_daily(player, event):
    """A ação e o crédito são gravados na mesma transação com a conta travada pelo serviço."""
    cutover = _cutover()
    if cutover is None or event.action not in COUNTED_ACTIONS:
        return
    today = timezone.localdate(event.created, timezone.get_default_timezone())
    if today < cutover:
        return
    tasks = _tasks(_counts(player, today, today + timedelta(days=1))[today])
    operations = {_account_operation(player, "daily", today, task["id"]): task["id"]
                  for task in tasks if task["done"]}
    paid = set(player.ledger.filter(operation_id__in=operations).values_list("operation_id", flat=True))
    new = {key: task for key, task in operations.items() if key not in paid}
    for key, task in new.items():
        player.fragments += DAILY_FRAGMENTS
        Ledger.objects.create(player=player, action=DAILY_ACTION, operation_id=key, fragments_delta=DAILY_FRAGMENTS,
                              points_after=player.points, fragments_after=player.fragments,
                              detail={"day": today.isoformat(), "task": task})
    if new:
        player.save(update_fields=["fragments"])


def _operation_id(player, kind, start):
    # O crédito mensal pertence à conta, inclusive se o progresso do jogo mudar de geração.
    owner = str(player.pk) if kind == "month" else f"{player.pk}/{player.progress_generation}"
    return uuid5(NAMESPACE_URL, f"dotinha86/missions/{owner}/{kind}/{start.isoformat()}")


def _monthly_credited(p, operation):
    return DiamondEntry.objects.filter(account__player=p, account__sandbox=VS.sandbox(), source=MONTHLY_SOURCE,
                                       reference=operation).exists()


def _period(p, kind, start, end, counts, today, granted, linked):
    done = sum(all(task["done"] for task in _tasks(counts[day])) for day in counts if start <= day < end)
    target = WEEKLY_DAYS if kind == "week" else (end - start).days
    operation = _operation_id(p, kind, start)
    diamonds = kind == "month" and VS.enabled()
    if operation in granted:
        if diamonds:        # registro antigo em Marizetes: ainda dá para receber os Diamantes, uma vez
            status = "claimed" if _monthly_credited(p, operation) else "claimable"
        else:
            status = "pending_wallet" if kind == "month" else "claimed"
    elif kind == "month" and start < _availability():
        status = "transition"
    elif done >= target:
        status = "link_required" if kind == "month" and not linked and not diamonds else "claimable"
    else:
        status = "in_progress" if today < end else "closed"
    return {"period": start.isoformat(), "done": done, "target": target, "status": status,
            "days_remaining": max(0, (end - max(start, today)).days),
            "reward": E.CHEST_PRICE if kind == "week" else MONTHLY_PRIZE,
            "currency": "Pontos" if kind == "week" else "Diamantes" if diamonds else "Marizetes"}


def _legacy(p, today, cutoff):
    reference = min(today, cutoff - timedelta(days=1)) if cutoff else today
    week, month = _week_start(reference), reference.replace(day=1)
    old_week, old_month = week - timedelta(days=7), (month - timedelta(days=1)).replace(day=1)
    counts = _counts(p, min(old_week, old_month), reference + timedelta(days=1))
    periods = {
        "week": [(week, week + timedelta(days=7)), (old_week, week)],
        "month": [(month, _month_after(month)), (old_month, month)],
    }
    if cutoff:
        periods = {kind: [(start, end) for start, end in windows if end <= cutoff]
                   for kind, windows in periods.items()}
    operations = [_operation_id(p, kind, start) for kind, windows in periods.items() for start, _ in windows]
    granted = set(p.ledger.filter(operation_id__in=operations).values_list("operation_id", flat=True))
    linked = FederatedIdentity.objects.filter(user_id=p.user_id).exists()
    return {kind: [_period(p, kind, start, end, counts, today, granted, linked) for start, end in windows]
            for kind, windows in periods.items()}


def _cycle_start(anchor, day):
    return anchor + timedelta(days=((day - anchor).days // CYCLE_DAYS) * CYCLE_DAYS)


def _cycles(p, anchor, today, counts):
    current = _cycle_start(anchor, today)
    completed = Counter(day for day, count in counts.items() if all(task["done"] for task in _tasks(count)))
    starts = {_cycle_start(anchor, day) for day in completed} | {current}
    claimed = set(p.ledger.filter(action=CYCLE_ACTION).values_list("operation_id", flat=True))
    cycles = []
    for start in sorted(starts, reverse=True):
        weeks = []
        for offset in range(4):
            first = start + timedelta(days=7 * offset)
            done = sum(completed[first + timedelta(days=n)] for n in range(7))
            weeks.append({"start": first.isoformat(), "done": done, "qualified": done >= CYCLE_WEEK_DAYS,
                          "lost": done + max(0, (first + timedelta(days=7) - max(first, today)).days) < CYCLE_WEEK_DAYS})
        qualified = sum(week["qualified"] for week in weeks)
        rewards = []
        for number, (chests, fragments, diamonds) in enumerate(CYCLE_REWARDS, 1):
            operation = _account_operation(p, "cycle", start, number)
            status = "claimed" if operation in claimed else "claimable" if qualified >= number else "locked"
            rewards.append({"tier": number, "chests": chests, "fragments": fragments, "diamonds": diamonds, "status": status})
        if start == current or any(reward["status"] == "claimable" for reward in rewards):
            cycles.append({"start": start.isoformat(), "end": (start + timedelta(days=CYCLE_DAYS)).isoformat(),
                           "weeks": weeks, "rewards": rewards, "diamond_lost": any(week["lost"] for week in weeks)})
    return cycles


def state(p) -> dict:
    today = timezone.localdate(timezone=timezone.get_default_timezone())
    cutover = _cutover()
    active = cutover is not None and today >= cutover
    result = _legacy(p, today, cutover if active else None)
    counts = _counts(p, cutover if active else today, today + timedelta(days=1))
    tasks = _tasks(counts[today])
    if active:
        ids = {task["id"]: _account_operation(p, "daily", today, task["id"]) for task in tasks}
        paid = set(p.ledger.filter(operation_id__in=ids.values()).values_list("operation_id", flat=True))
        for task in tasks:
            task.update(reward_fragments=DAILY_FRAGMENTS, rewarded=ids[task["id"]] in paid)
    return {"day": today.isoformat(), "enabled": today >= _availability(),
            "matches": counts[today]["career"], **result, "tasks": tasks,
            "cycle_start": cutover.isoformat() if cutover else None,
            "cycles": _cycles(p, cutover, today, counts) if active else []}


def _claim_cycle(p, state_before, period, tier):
    if type(tier) is not int or tier not in range(1, 5):
        raise S.GameError("Faixa de prêmio inválida")
    start = date.fromisoformat(period)
    operation = _account_operation(p, "cycle", start, tier)
    if p.ledger.filter(operation_id=operation).exists():
        return state_before
    cycle = next((item for item in state_before["cycles"] if item["start"] == period), None)
    if not cycle or cycle["rewards"][tier - 1]["status"] != "claimable":
        raise S.GameError("O prêmio ainda não está disponível")
    chests, fragments, diamonds = CYCLE_REWARDS[tier - 1]
    if diamonds:
        D.record(p, D.Kind.CREDIT, diamonds, source="mission_cycle", reference=operation, sandbox=VS.sandbox())
    p.fragments += fragments
    p.mission_chests += chests
    p.save(update_fields=["fragments", "mission_chests"])
    Ledger.objects.create(player=p, action=CYCLE_ACTION, operation_id=operation, fragments_delta=fragments,
                          points_after=p.points, fragments_after=p.fragments,
                          detail={"period": period, "tier": tier, "chests": chests, "diamonds": diamonds})
    return state(p)


@transaction.atomic
def claim(player_id, kind, period, tier=None):
    p = S._locked(player_id)
    if kind not in ("week", "month", "cycle") or not isinstance(period, str):
        raise S.GameError("Período de missão inválido")
    now = state(p)
    if kind == "cycle":
        return _claim_cycle(p, now, period, tier)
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
    elif VS.enabled():
        D.record(p, D.Kind.CREDIT, MONTHLY_PRIZE, source=MONTHLY_SOURCE, reference=operation, sandbox=VS.sandbox())
        action, delta, detail = MONTHLY_ACTION, 0, {"period": period, "diamonds": MONTHLY_PRIZE}
        if p.ledger.filter(operation_id=operation).exists():
            return state(p)
    else:
        action, delta, detail = MONTHLY_ACTION, 0, {"period": period, "marizetes": MONTHLY_PRIZE}
    Ledger.objects.create(player=p, action=action, operation_id=operation, points_delta=delta,
                          points_after=p.points, fragments_after=p.fragments, detail=detail)
    return state(p)
