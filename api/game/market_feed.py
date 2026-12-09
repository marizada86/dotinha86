"""Feed de drops do Mercado (PLAN-DOTA86-080): cartas Raras ou melhores que jogadores de perfil público tiram de baús.

A gravação roda dentro da transação do baú e nunca a derruba. A leitura filtra perfil, bloqueio e conta ativa e calcula na hora
se a carta ainda pode ser pedida: o drop é um fato, a disponibilidade muda depois."""
import logging
from collections import Counter
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .models import Card, DropFeedEntry, Player, ProfilePreference, Trade, TradeCard

# Importações de `social`, `market` e `services` ficam dentro das funções: `services` importa este módulo (ciclo).
log = logging.getLogger(__name__)

ORIGINS = ("shop", "career")
RARITIES = ("rare", "epic", "legendary")
KINDS = ("hero", "pro", "team", "item")
RETENTION = timedelta(days=7)
PAGE = 30
SCAN = 240     # quantas entradas olhar por consulta antes de devolver o que achou


def enabled():
    return settings.DOTA86_MARKET_FEED_ON


def enabled_for(player):
    from . import market
    return enabled() and market.enabled_for(player)


def record(player, cards, origin):
    """Anota os drops elegíveis. Qualquer falha vira log: o baú do jogador vale mais que o Feed."""
    if not enabled() or origin not in ORIGINS:
        return
    chosen = [card for card in cards if card.rarity in RARITIES]
    if not chosen:
        return
    try:
        with transaction.atomic():
            preference = ProfilePreference.objects.filter(player=player).first()
            if (preference and preference.visibility != ProfilePreference.Visibility.PUBLIC) or not player.user.is_active:
                return
            from . import market
            DropFeedEntry.objects.bulk_create([
                DropFeedEntry(owner=player, card=card, kind=card.kind, code=card.card_id, rarity=card.rarity,
                              origin=origin, snapshot=market.snapshot(card)) for card in chosen])
            if preference and preference.feed_autolist and preference.trade_visibility == "public":
                Card.objects.filter(pk__in=[card.pk for card in chosen]).update(trade_listed=True)
                for card in chosen:
                    card.trade_listed = True
    except Exception:
        log.exception("Feed de drops: falha ao gravar; o baú segue.")


def prune(now=None):
    now = now or timezone.now()
    return DropFeedEntry.objects.filter(created__lte=now - RETENTION).delete()[0]


def preferences(player, autolist):
    from . import market
    player = market.lock_players(player.pk)[player.pk]
    ProfilePreference.objects.update_or_create(player=player, defaults={"feed_autolist": autolist})
    return {"autolist": autolist}


def _reason(card, owner, viewer, availability, can_propose):
    from . import market
    if not card or card.owner_id != owner.pk:
        return "A carta já mudou de dono ou foi usada."
    if not market.enabled_for(owner) or not can_propose:
        return "O dono não recebe propostas suas."
    if not card.trade_listed:
        return "O dono ainda não colocou esta carta na vitrine."
    if not market.eligible(card, availability):
        return "A carta está em deck, na defesa, travada ou quebrada."
    return ""


def state(viewer, *, before=None, rarity="", kind="", name="", only_tradable=True):
    from . import market, social, trades
    from .services import catalog
    now = timezone.now()
    public = ProfilePreference.Visibility.PUBLIC
    entries = (DropFeedEntry.objects.filter(created__gt=now - RETENTION)
               .filter(owner__in=social.visible_to(viewer, Player.objects.exclude(pk=viewer.pk)))
               .exclude(owner__profile_preference__visibility__in=[v for v in ProfilePreference.Visibility.values if v != public])
               .select_related("owner__user", "owner__profile_preference"))
    pilot = settings.DOTA86_MARKET_PILOT_IDS
    if pilot is not None:
        entries = entries.filter(owner_id__in=pilot)
    if rarity:
        entries = entries.filter(rarity=rarity)
    if kind:
        entries = entries.filter(kind=kind)
    if name:
        cat = catalog()
        match = Q()
        for key, group in (("hero", cat.heroes), ("pro", cat.pros), ("team", cat.teams), ("item", cat.items)):
            codes = [code for code, card in group.items() if name.casefold() in card.name.casefold()]
            if codes:
                match |= Q(kind=key, code__in=codes)
        entries = entries.filter(match) if match else entries.none()
    if before:
        entries = entries.filter(pk__lt=before)
    rows = list(entries.order_by("-pk")[:SCAN + 1])
    more = len(rows) > SCAN
    rows = rows[:SCAN]

    cards = Card.objects.in_bulk([row.card_id for row in rows if row.card_id])
    pending = Counter(TradeCard.objects.filter(
        card_pk__in=list(cards), offered=False, trade__status=Trade.Status.PENDING, trade__expires__gt=now
    ).values_list("card_pk", flat=True))
    by_owner = {}

    def owner_state(owner):
        if owner.pk not in by_owner:
            by_owner[owner.pk] = (market.availability(owner), trades._can_propose(viewer, owner))
        return by_owner[owner.pk]

    out, last = [], None
    for row in rows:
        last = row.pk
        card = cards.get(row.card_id)
        availability, can_propose = owner_state(row.owner)
        reason = _reason(card, row.owner, viewer, availability, can_propose)
        if reason and only_tradable:
            continue
        snap = market.snapshot(card) if not reason else {k: v for k, v in row.snapshot.items() if k != "id"}
        out.append({"id": row.pk, "nick": row.owner.nick or "Jogador", "created": row.created.isoformat(), "origin": row.origin,
                    "tradable": not reason, "reason": reason, "proposals": pending.get(row.card_id, 0) if not reason else 0,
                    "card": snap})
        if len(out) == PAGE:
            more = more or row is not rows[-1]
            break
    preference = getattr(viewer, "profile_preference", None)
    return {"entries": out, "next": last if more and last else None,
            "autolist": bool(preference and preference.feed_autolist),
            "policy": getattr(preference, "trade_visibility", "none"),
            "profile": getattr(preference, "visibility", "public")}
