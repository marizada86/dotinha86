"""Regras de disponibilidade e transferência compartilhadas pelo Mercado."""
from django.conf import settings
from django.db.models import Q
from django.utils import timezone

from . import services, social
from .models import DefenseDeck, ItemDiscovery, Player, PlayerBlock, Trade

ORIGINS = ("shop", "starter", "career")
VALUES = {"common": 10, "rare": 30, "epic": 90, "legendary": 270}


def enabled_for(player):
    pilot = settings.DOTA86_MARKET_PILOT_IDS
    return settings.DOTA86_MARKET_ENABLED and (pilot is None or player.pk in pilot)


def lock_players(*ids):
    return {p.pk: p for p in Player.objects.select_for_update(no_key=True).filter(pk__in=ids).order_by("pk")}


def blocked(first, second):
    return PlayerBlock.objects.filter(social.blocks_involving(first) & social.blocks_involving(second)).exists()


def _defense_cards(player):
    defense = DefenseDeck.objects.filter(player=player).first()
    if not defense:
        return set(), set()
    if defense.market_card_ids is not None:
        return set(defense.market_card_ids), set()
    snap = defense.snapshot
    identities = {("team", snap.get("team"))}
    for slot in snap.get("slots", []):
        identities.update((("pro", slot.get("pro")), ("hero", slot.get("hero"))))
        identities.update(("item", i[0]) for part in ("starting", "mid_items", "items") for i in slot.get(part, []))
    return set(), identities


def availability(player):
    defense_ids, legacy = _defense_cards(player)
    return services._in_decks(player) | defense_ids, legacy


def eligible(card, availability):
    used, legacy = availability
    return (card.market_origin in ORIGINS and card.rarity in VALUES and not card.forged and not card.locked and not card.market_reserved
            and not (card.kind == "item" and card.durability == 0)
            and card.pk not in used and (card.kind, card.card_id) not in legacy)


def snapshot(card):
    return {"id": card.pk, "kind": card.kind, "card_id": card.card_id, "rarity": card.rarity,
            "level": card.level if card.kind == "pro" else None, "durability": card.durability,
            "durability_max": card.durability_max, "value": VALUES.get(card.rarity)}


def transfer(card, recipient):
    """O chamador já travou jogadores e carta e registrará a transferência na mesma transação."""
    card.owner = recipient
    card.trade_listed = False
    card.market_reserved = False
    fields = ["owner", "trade_listed", "market_reserved"]
    if card.kind == "pro":
        card.level, card.xp, card.trained_today, card.trained_day = 1, 0, 0, None
        fields.extend(("level", "xp", "trained_today", "trained_day"))
    if card.kind == "item":
        ItemDiscovery.objects.get_or_create(player=recipient, item_id=card.card_id)
    card.save(update_fields=fields)


def pending_for_cards(ids):
    return Trade.objects.filter(status=Trade.Status.PENDING, pk__in=Trade.objects.filter(
        entries__card_pk__in=ids).values("pk"))


def invalidate_trades(ids, *, except_trade=None):
    now = timezone.now()
    pending = pending_for_cards(ids).exclude(pk=except_trade)
    # A ordem também é determinística quando duas operações atingem uma proposta de terceiro.
    locked = list(pending.select_for_update().order_by("pk").values_list("pk", flat=True))
    Trade.objects.filter(pk__in=locked, status=Trade.Status.PENDING, expires__gt=now).update(
        status=Trade.Status.INVALID, closed_at=now)


def trade_participant(id):
    return Q(sender_id=id) | Q(recipient_id=id)
