"""Leilão manual em Pontos. Toda mudança de reserva segue a ordem sala, jogadores, carta."""
from datetime import timedelta

from django.db import transaction
from django.db.models import Count, Q
from django.utils import timezone

from . import market, services, social
from .models import Auction, AuctionBid, AuctionRoom, Card, PlayerBlock, Trade

Status = Auction.Status
FLOOR = {"common": 40, "rare": 60, "epic": 120, "legendary": 270}
MAX_AMOUNT = 2_000_000_000


def lock_room():
    AuctionRoom.objects.select_for_update().get_or_create(pk=1)


def fee(amount):
    return (amount * 5 + 99) // 100


def _move(player, kind, auction, value=0, **detail):
    services._move(player, f"market_{kind}", points=value, auction=auction.pk, **detail)


def _limits(player, now):
    own = Auction.objects.filter(seller=player)
    return {"open": own.filter(status=Status.OPEN).count(), "slots": 2 if player.is_subscriber else 1,
            "recent": own.filter(created__gt=now-timedelta(hours=72)).count(), "recent_limit": 2,
            "leading": Auction.objects.filter(leader=player, status=Status.OPEN).count(), "leading_limit": 3}


def _accessible(player):
    participants = PlayerBlock.objects.filter(social.blocks_involving(player.pk))
    blocked = Q(seller_id__in=participants.values("blocker_id")) | Q(seller_id__in=participants.values("blocked_id"))
    own = Q(seller=player) | Q(leader=player) | Q(pk__in=AuctionBid.objects.filter(bidder=player).values("auction_id"))
    return Auction.objects.select_related("seller__user").annotate(bid_count=Count("bids")).filter(own | ~blocked)


def _public(row, player):
    own = row.seller_id == player.pk
    leading = row.leader_id == player.pk
    count = getattr(row, "bid_count", None)
    return {"id": row.pk, "card": row.snapshot, "seller": row.seller.nick if row.seller and row.seller.user.is_active else "Jogador indisponível",
            "own": own, "leading": leading, "status": row.status, "ends": row.ends.isoformat(),
            "active": row.status == Status.OPEN and row.ends > timezone.now(),
            "minimum": row.minimum, "amount": row.amount, "fee": row.fee if own else None,
            "bids": row.bids.count() if count is None else count}


def detail(player, key):
    row = _accessible(player).filter(pk=key).first()
    if not row:
        raise services.GameError("Anúncio indisponível.")
    return _public(row, player)


def state(player, tab="open", search="", kind="", rarity="", sort="ending", lower=None, upper=None, page=1):
    now = timezone.now()
    rows = _accessible(player)
    if tab == "mine":
        rows = rows.filter(seller=player)
    elif tab == "bids":
        rows = rows.filter(pk__in=AuctionBid.objects.filter(bidder=player).values("auction_id"))
    elif tab == "closed":
        rows = rows.exclude(status=Status.OPEN)
    else:
        rows = rows.filter(status=Status.OPEN, ends__gt=now)
    active = _accessible(player).filter(status=Status.OPEN, ends__gt=now)
    if search:
        cat = services.catalog()
        names = [key for pool in (cat.heroes, cat.pros, cat.teams, cat.items) for key, item in pool.items()
                 if search.casefold() in item.name.casefold()]
        rows = rows.filter(Q(snapshot__card_id__in=names) | Q(snapshot__card_id__icontains=search))
    if kind:
        rows = rows.filter(snapshot__kind=kind)
    if rarity:
        rows = rows.filter(snapshot__rarity=rarity)
    if lower is not None:
        rows = rows.filter(Q(amount__gte=lower) | Q(amount=0, minimum__gte=lower))
    if upper is not None:
        rows = rows.filter(Q(amount__gt=0, amount__lte=upper) | Q(amount=0, minimum__lte=upper))
    rows = rows.order_by("-created", "-pk") if sort == "recent" else rows.order_by("ends", "pk")
    start = (page-1)*24
    result = list(rows[start:start+25])
    last_bids = AuctionBid.objects.filter(bidder=player, auction_id__in=[row.pk for row in result])
    own_bids = {}
    for auction_id, value in last_bids.order_by("-pk").values_list("auction_id", "amount"):
        own_bids.setdefault(auction_id, value)
    return {"items": [{**_public(row, player), "my_bid": own_bids.get(row.pk)} for row in result[:24]],
            "ending": [_public(row, player) for row in active.order_by("ends", "pk")[:3]],
            "recent": [_public(row, player) for row in active.order_by("-created", "-pk")[:3]],
            "limits": _limits(player, now), "more": len(result) > 24, "points": player.points, "floors": FLOOR}


@transaction.atomic
def create(player, card_id, minimum, nonce):
    lock_room()
    player = market.lock_players(player.pk)[player.pk]
    prior = Auction.objects.filter(seller=player, nonce=nonce).first()
    if prior:
        return _public(prior, player)
    card = Card.objects.select_for_update().filter(owner=player, pk=card_id).first()
    if not card or not player.nick or not market.eligible(card, market.availability(player)):
        raise services.GameError("Carta indisponível para leilão.")
    if minimum < FLOOR[card.rarity]:
        raise services.GameError(f"O lance inicial mínimo é {FLOOR[card.rarity]} Pontos.")
    now = timezone.now()
    limits = _limits(player, now)
    if limits["open"] >= limits["slots"] or limits["recent"] >= limits["recent_limit"]:
        raise services.GameError("Limite de anúncios atingido.")
    card.market_reserved, card.trade_listed = True, False
    card.save(update_fields=["market_reserved", "trade_listed"])
    row = Auction.objects.create(seller=player, card=card, nonce=nonce, snapshot=market.snapshot(card),
                                 minimum=minimum, created=now, ends=now+timedelta(hours=24))
    market.invalidate_trades([card_id])
    return _public(row, player)


@transaction.atomic
def bid(player, key, amount, nonce):
    lock_room()
    prior = AuctionBid.objects.filter(bidder=player, nonce=nonce).first()
    if prior:
        if prior.auction_id != key:
            raise services.GameError("Identificador já usado em outro leilão.")
        return {"id": prior.pk, "amount": prior.amount}
    row = Auction.objects.filter(pk=key, status=Status.OPEN).first()
    if not row or row.seller_id == player.pk or not row.seller_id:
        raise services.GameError("Anúncio indisponível para lance.")
    players = market.lock_players(player.pk, row.seller_id, row.leader_id)
    player = players[player.pk]
    now = timezone.now()
    if row.ends <= now or not players[row.seller_id].user.is_active or market.blocked(player.pk, row.seller_id):
        raise services.GameError("Anúncio indisponível para lance.")
    minimum = row.amount + 1 if row.amount else row.minimum
    if amount < minimum or amount > MAX_AMOUNT:
        raise services.GameError(f"O próximo lance deve ser de pelo menos {minimum} Pontos, dentro do teto permitido.")
    if row.bids.filter(bidder=player, created__gt=now-timedelta(seconds=60)).exists():
        raise services.GameError("Aguarde um minuto para lançar novamente neste anúncio.")
    same = row.leader_id == player.pk
    if not same and Auction.objects.filter(leader=player, status=Status.OPEN).count() >= 3:
        raise services.GameError("Você já lidera três leilões.")
    _move(player, "reserve", row, -(amount-row.amount if same else amount))
    if row.leader_id and not same:
        _move(players[row.leader_id], "release", row, row.amount)
    row.leader, row.amount = player, amount
    row.ends = min(row.created+timedelta(hours=24, minutes=10), max(row.ends, now+timedelta(minutes=2)))
    row.save(update_fields=["leader", "amount", "ends"])
    offer = AuctionBid.objects.create(auction=row, bidder=player, nonce=nonce, amount=amount, created=now)
    return {"id": offer.pk, "amount": amount}


def _finish(row, *, cancel=False):
    players = market.lock_players(row.seller_id, row.leader_id)
    card = Card.objects.select_for_update().filter(pk=row.card_id).first()
    winner, seller = players.get(row.leader_id), players.get(row.seller_id)
    if card and card.owner_id == row.seller_id and card.market_reserved and winner and seller and not cancel:
        market.transfer(card, winner)
        row.fee = fee(row.amount)
        _move(seller, "sale", row, row.amount-row.fee, fee=row.fee, card=card.pk, winner=winner.pk)
        _move(winner, "purchase", row, card=card.pk, paid_from_reserve=row.amount)
        row.status = Status.SOLD
    else:
        if winner:
            _move(winner, "release", row, row.amount)
        if card and card.owner_id == row.seller_id and card.market_reserved:
            card.market_reserved = False
            card.save(update_fields=["market_reserved"])
        row.status = Status.CANCELLED if cancel or winner else Status.EXPIRED
    row.closed_at = timezone.now()
    row.save(update_fields=["status", "closed_at", "fee"])


@transaction.atomic
def cancel(player, key):
    lock_room()
    row = Auction.objects.filter(pk=key, seller=player).first()
    if not row or (row.status != Status.CANCELLED and (row.status != Status.OPEN or row.leader_id or row.ends <= timezone.now())):
        raise services.GameError("Só é possível retirar um anúncio ativo antes do primeiro lance.")
    if row.status == Status.OPEN:
        _finish(row, cancel=True)
    return _public(row, player)


@transaction.atomic
def settle(key):
    lock_room()
    row = Auction.objects.filter(pk=key, status=Status.OPEN, ends__lte=timezone.now()).first()
    if not row:
        return False
    _finish(row)
    return True


def settle_due(limit=100):
    ids = list(Auction.objects.filter(status=Status.OPEN, ends__lte=timezone.now()).order_by("ends").values_list("pk", flat=True)[:limit])
    return sum(settle(key) for key in ids)


def close_for_account(player_id):
    """A exclusão já entrou na transação pelo bloqueio da sala."""
    rows = list(Auction.objects.filter(Q(seller_id=player_id) | Q(leader_id=player_id), status=Status.OPEN).order_by("pk"))
    market.lock_players(player_id, *(key for row in rows for key in (row.seller_id, row.leader_id) if key))
    for row in rows:
        _finish(row, cancel=True)
    now = timezone.now()
    Trade.objects.filter(market.trade_participant(player_id), status=Trade.Status.PENDING).update(
        status=Trade.Status.INVALID, closed_at=now)
