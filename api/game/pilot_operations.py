"""Scheduled maintenance and persisted health for the social pilot."""
import logging
from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from . import auctions, chat, market_feed
from .models import Auction, PilotOperation, Trade

logger = logging.getLogger(__name__)
MARKET = "market_settlement"
CHAT = "chat_purge"
TICK_SECONDS = 5
INTERVALS = {MARKET: timedelta(seconds=TICK_SECONDS), CHAT: timedelta(days=1)}
STALE_AFTER = {MARKET: timedelta(seconds=30), CHAT: timedelta(hours=25)}


def can_view(user):
    return user.has_perm("game.view_pilotoperation")


def settle_market():
    settled = auctions.settle_due()
    cutoff = timezone.now() - timedelta(days=90)
    Trade.objects.filter(Q(closed_at__lte=cutoff) | Q(status=Trade.Status.PENDING, expires__lte=cutoff)).delete()
    Auction.objects.exclude(status=Auction.Status.OPEN).filter(closed_at__lte=cutoff).delete()
    market_feed.prune()
    return {"settled": settled}


@transaction.atomic
def run_if_due(task, job):
    state, _ = PilotOperation.objects.select_for_update().get_or_create(task=task)
    now = timezone.now()
    if state.last_attempt and now - state.last_attempt < INTERVALS[MARKET]:
        return
    if task == CHAT:
        if _failed(state):
            if now - state.last_failure < timedelta(minutes=1):
                return
        elif state.last_success and now - state.last_success < INTERVALS[CHAT]:
            return

    state.last_attempt = now
    try:
        with transaction.atomic():
            result = job()
    except Exception:
        logger.exception("Pilot operation failed: %s", task)
        state.last_failure = timezone.now()
        state.save(update_fields=["last_attempt", "last_failure"])
        return False

    state.result = result
    state.last_success = timezone.now()
    state.save(update_fields=["last_attempt", "last_success", "result"])
    return True


def _failed(state):
    return state.last_failure and (state.last_success is None or state.last_failure > state.last_success)


def run_cycle():
    return {MARKET: run_if_due(MARKET, settle_market), CHAT: run_if_due(CHAT, chat.purge)}


def status():
    now = timezone.now()
    states = PilotOperation.objects.in_bulk(INTERVALS)
    result = {}
    for task, stale_after in STALE_AFTER.items():
        state = states.get(task)
        health = "waiting"
        if state:
            if _failed(state):
                health = "failed"
            elif state.last_success:
                health = "late" if now - state.last_success > stale_after else "ok"
        result[task] = {
            "status": health,
            "last_attempt": state.last_attempt if state else None,
            "last_success": state.last_success if state else None,
            "last_failure": state.last_failure if state else None,
            "result": state.result if state else {},
        }
    return {"tasks": result, "overdue_auctions": Auction.objects.filter(status=Auction.Status.OPEN, ends__lte=now).count()}
