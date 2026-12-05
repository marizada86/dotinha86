"""Propostas privadas de permuta, com os exemplares revisados na hora do aceite."""
from collections import Counter
from datetime import timedelta

from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from . import market, social
from .models import Card, Friendship, Ledger, Player, ProfilePreference, Trade, TradeCard
from .services import GameError, catalog

Status = Trade.Status
POLICIES = ("none", "friends", "public")
LIFETIME = timedelta(hours=24)
REVIEW = timedelta(seconds=3)


def _policy(player):
    return getattr(getattr(player, "profile_preference", None), "trade_visibility", "none")


def _can_propose(sender, recipient):
    policy = _policy(recipient)
    if policy == "public":
        return True
    return policy == "friends" and Friendship.objects.filter(
        first_id=min(sender.pk, recipient.pk), second_id=max(sender.pk, recipient.pk), status=Friendship.Status.ACCEPTED).exists()


def target(viewer, nick):
    players = social.visible_to(viewer, Player.objects.filter(nick_key=nick.lower()).exclude(nick_key=""))
    recipient = players.exclude(pk=viewer.pk).first()
    if not recipient or not market.enabled_for(recipient) or not _can_propose(viewer, recipient):
        raise GameError("Vitrine de trocas indisponível.")
    return recipient


def inventory(player, shared=False):
    use = market.availability(player)
    cards = player.cards.order_by("kind", "card_id", "pk")
    if shared:
        cards = cards.filter(trade_listed=True)
    return [{**market.snapshot(card), "listed": card.trade_listed, "eligible": market.eligible(card, use)}
            for card in cards if market.eligible(card, use) or (not shared and card.trade_listed)]


@transaction.atomic
def preferences(player, policy):
    if policy not in POLICIES:
        raise GameError("Escolha quem pode enviar propostas.")
    player = market.lock_players(player.pk)[player.pk]
    ProfilePreference.objects.update_or_create(player=player, defaults={"trade_visibility": policy})
    return {"policy": policy}


@transaction.atomic
def listing(player, card_id, listed):
    player = market.lock_players(player.pk)[player.pk]
    card = player.cards.select_for_update().filter(pk=card_id).first()
    if not card or (listed and (_policy(player) == "none" or not market.eligible(card, market.availability(player)))):
        raise GameError("Escolha quem pode propor e use uma carta elegível.")
    card.trade_listed = listed
    card.save(update_fields=["trade_listed"])
    return {"ok": True}


def _active(trade, now):
    return trade.status == Status.PENDING and trade.expires > now


def _close(trade, status, now):
    trade.status, trade.closed_at = status, now
    trade.save(update_fields=["status", "closed_at"])


def _matches(left, right):
    def group(cards):
        return Counter((card.kind, card.card_id, card.rarity) for card in cards)
    return group(left) == group(right)


def _validated_cards(sender, recipient, offered, requested, *, public_requested=False):
    by_id = {card.pk: card for card in Card.objects.select_for_update().filter(pk__in=[*offered, *requested]).order_by("pk")}
    def side(player, ids, listed):
        available = market.availability(player)
        cards = [by_id.get(key) for key in ids]
        if any(not card or card.owner_id != player.pk or not market.eligible(card, available)
               or (listed and not card.trade_listed) for card in cards):
            raise GameError("Uma das cartas já não está disponível para troca.")
        return cards
    return side(sender, offered, False), side(recipient, requested, public_requested)


def _payload(trade, viewer):
    now = timezone.now()
    pending = trade.status == Status.PENDING
    status = Status.EXPIRED if pending and trade.expires <= now else trade.status
    entries = list(trade.entries.all())
    def name(player):
        return player.nick if player and player.user.is_active and player.nick else "Jogador indisponível"
    return {"id": trade.pk, "sender": name(trade.sender), "recipient": name(trade.recipient),
            "sent": trade.sender_id == viewer.pk, "status": status, "parent": trade.parent_id,
            "expires": trade.expires.isoformat(), "closed": (trade.closed_at or trade.expires).isoformat() if status != Status.PENDING else None,
            "review_until": (trade.reviewed_at + REVIEW).isoformat() if trade.reviewed_at and status == Status.PENDING else None,
            "offered": [entry.snapshot for entry in entries if entry.offered],
            "requested": [entry.snapshot for entry in entries if not entry.offered]}


def _mine(player):
    return Trade.objects.filter(market.trade_participant(player.pk)).select_related("sender__user", "recipient__user")


def state(player, history_page=1, filters=None):
    now = timezone.now()
    pending = _mine(player).filter(status=Status.PENDING, expires__gt=now).prefetch_related("entries").order_by("-pk")
    past = _mine(player).filter(closed_at__gt=now - timedelta(days=30)) | _mine(player).filter(
        status=Status.PENDING, expires__lte=now, expires__gt=now - timedelta(days=30))
    filters = filters or {}
    nick, name = filters.get("nick"), filters.get("card")
    if nick:
        past = past.filter(Q(sender=player, recipient__nick__icontains=nick) | Q(recipient=player, sender__nick__icontains=nick))
    status = filters.get("status")
    if status:
        past = past.filter(Q(status=Status.EXPIRED) | Q(status=Status.PENDING, expires__lte=now)) if status == Status.EXPIRED else past.filter(status=status)
    entry = TradeCard.objects.all()
    if filters.get("rarity"):
        entry = entry.filter(snapshot__rarity=filters["rarity"])
    if filters.get("kind"):
        entry = entry.filter(snapshot__kind=filters["kind"])
    if name:
        cat = catalog()
        groups = (("hero", cat.heroes), ("pro", cat.pros), ("team", cat.teams), ("item", cat.items))
        match = Q(snapshot__card_id__icontains=name)
        for kind, cards in groups:
            codes = [key for key, card in cards.items() if name.casefold() in card.name.casefold()]
            if codes:
                match |= Q(snapshot__kind=kind, snapshot__card_id__in=codes)
        entry = entry.filter(match)
    if name or filters.get("rarity") or filters.get("kind"):
        past = past.filter(pk__in=entry.values("trade_id"))
    history = past.prefetch_related("entries").order_by("-pk")
    start = (history_page - 1) * 30
    rows = list(history[start:start + 31])
    return {"policy": _policy(player), "pending": [_payload(t, player) for t in pending],
            "history": [_payload(t, player) for t in rows[:30]], "more_history": len(rows) > 30}


@transaction.atomic
def create(player, recipient_nick, offered, requested, nonce, parent=None):
    if len(offered) + len(requested) > 40 or not offered or not requested or len(set(offered + requested)) != len(offered + requested):
        raise GameError("Informe cartas distintas dos dois lados, até 40 no total.")
    previous = _mine(player).filter(sender=player, nonce=nonce).first()
    if previous:
        return _payload(previous, player)
    if parent:
        original = _mine(player).filter(pk=parent, recipient=player).first()
        if not original or not original.sender_id:
            raise GameError("Proposta indisponível.")
        recipient = original.sender
    else:
        if not isinstance(recipient_nick, str) or not 0 < len(recipient_nick.strip()) <= 16:
            raise GameError("Informe o nick do outro jogador.")
        recipient = target(player, recipient_nick.strip())
    players = market.lock_players(player.pk, recipient.pk)
    if len(players) != 2:
        raise GameError("Jogador indisponível.")
    player, recipient = players[player.pk], players[recipient.pk]
    previous = _mine(player).filter(sender=player, nonce=nonce).first()
    if previous:
        return _payload(previous, player)
    now = timezone.now()
    if not recipient.user.is_active or market.blocked(player.pk, recipient.pk):
        raise GameError("Jogador indisponível.")
    if parent:
        original = Trade.objects.select_for_update().get(pk=parent)
        known = set(original.entries.filter(offered=True).values_list("card_pk", flat=True))
        if not _active(original, now) or not set(requested) <= known:
            raise GameError("A contraproposta deve pedir cartas ofertadas na proposta original.")
    elif not _can_propose(player, recipient) or not social.visible_to(player, Player.objects.filter(pk=recipient.pk)).exists():
        raise GameError("Vitrine de trocas indisponível.")
    sent = Trade.objects.filter(sender=player)
    if sent.filter(status=Status.PENDING, expires__gt=now).count() >= 5 or sent.filter(created__gt=now-LIFETIME).count() >= 10:
        raise GameError("Limite de propostas atingido.")
    left, right = _validated_cards(player, recipient, offered, requested, public_requested=not bool(parent))
    if _matches(left, right) or (not parent and sum(market.VALUES[c.rarity] for c in left) < sum(market.VALUES[c.rarity] for c in right)):
        raise GameError("Ofereça cartas diferentes e com valor suficiente para a proposta.")
    trade = Trade.objects.create(sender=player, recipient=recipient, nonce=nonce, parent_id=parent, expires=now+LIFETIME)
    TradeCard.objects.bulk_create([TradeCard(trade=trade, card_pk=card.pk, offered=own, snapshot=market.snapshot(card))
                                   for cards, own in ((left, True), (right, False)) for card in cards])
    if parent:
        _close(original, Status.COUNTERED, now)
    return _payload(trade, player)


@transaction.atomic
def respond(player, key, action):
    known = _mine(player).filter(pk=key).first()
    if not known or not known.sender_id or not known.recipient_id:
        raise GameError("Proposta indisponível.")
    players = market.lock_players(known.sender_id, known.recipient_id)
    if len(players) != 2:
        raise GameError("Proposta indisponível.")
    trade = Trade.objects.select_for_update().get(pk=key)
    own = trade.sender_id == player.pk
    if action not in (("cancel",) if own else ("prepare", "accept", "decline")):
        raise GameError("Ação indisponível para esta proposta.")
    target_status = {"cancel": Status.CANCELLED, "decline": Status.DECLINED, "accept": Status.ACCEPTED}.get(action)
    if trade.status == target_status:
        return _payload(trade, player)
    now = timezone.now()
    if not _active(trade, now):
        raise GameError("Proposta encerrada.")
    if action == "prepare":
        if not trade.reviewed_at:
            trade.reviewed_at = now
            trade.save(update_fields=["reviewed_at"])
        return _payload(trade, player)
    if action != "accept":
        _close(trade, target_status, now)
        return _payload(trade, player)
    if not trade.reviewed_at or now < trade.reviewed_at + REVIEW:
        raise GameError("Revise os dois lados por 3 segundos antes de confirmar.")
    sender, recipient = players[trade.sender_id], players[trade.recipient_id]
    if not sender.user.is_active or not recipient.user.is_active or market.blocked(sender.pk, recipient.pk):
        raise GameError("Jogador indisponível.")
    entries = list(trade.entries.all())
    left, right = _validated_cards(sender, recipient, [e.card_pk for e in entries if e.offered],
                                   [e.card_pk for e in entries if not e.offered], public_requested=not bool(trade.parent_id))
    current = {card.pk: market.snapshot(card) for card in (*left, *right)}
    if _matches(left, right) or any(current[entry.card_pk] != entry.snapshot for entry in entries):
        raise GameError("Os detalhes destas cartas mudaram. Monte outra proposta.")
    for giver, receiver, cards in ((sender, recipient, left), (recipient, sender, right)):
        for card in cards:
            market.transfer(card, receiver)
        Ledger.objects.create(player=giver, action="market_trade", points_after=giver.points, fragments_after=giver.fragments,
                              detail={"trade": trade.pk, "to": receiver.pk, "cards": [card.pk for card in cards]})
    _close(trade, Status.ACCEPTED, now)
    market.invalidate_trades([e.card_pk for e in entries], except_trade=trade.pk)
    return _payload(trade, player)
