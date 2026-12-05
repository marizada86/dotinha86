"""Chat Geral do piloto. As leituras compartilham a mesma regra de visibilidade."""
import re
import unicodedata
from datetime import timedelta
from uuid import UUID

from django.db import transaction
from django.db.models import Max, Q
from django.utils import timezone

from . import auctions, market, nick, social, trades
from .models import (Card, ChatChannel, ChatMember, ChatMention, ChatMessage, ChatModerationLog, ChatMute,
                     ChatReport, Player, PlayerBlock)
from .services import GameError

CHANNEL_ID = 1
MESSAGE_AGE = timedelta(days=30)
AUDIT_AGE = timedelta(days=90)
PAGE_SIZE = 30
MAX_CHECKED = 90
MIN_INTERVAL = timedelta(seconds=10)
MAX_PER_MINUTE = 6
MENTION = re.compile(r"(?<![\w@])@([a-z0-9_-]{3,16})(?![\w-])", re.I | re.ASCII)
URL = re.compile(r"[a-z][a-z0-9+.-]*://|\bwww\.|\b[a-z0-9-]+\.[a-z]{2,}\b|\b(?:\d{1,3}\.){3}\d{1,3}\b", re.I | re.ASCII)
WORDS = set(nick.BLOCKED_SUBSTRINGS) | set(nick.BLOCKED_EXACT)
WORD = re.compile(r"[a-z0-9]+", re.ASCII)
GENERAL = "general"
MARKET_CHANNELS = ("trades", "auctions")


def valid_channel(value, player):
    if value != GENERAL and not (market.enabled_for(player) and value in MARKET_CHANNELS):
        raise GameError("Canal indisponível.")
    return value


def membership(player):
    return ChatMember.objects.filter(player=player, invited=True).first()


def channel():
    return ChatChannel.objects.filter(pk=CHANNEL_ID).first()


def _locked_channel():
    return ChatChannel.objects.select_for_update().get_or_create(pk=CHANNEL_ID)[0]


def retained_messages():
    return ChatMessage.objects.filter(created__gt=timezone.now() - MESSAGE_AGE)


def _excluded_players(player):
    pairs = PlayerBlock.objects.filter(social.blocks_involving(player.pk))
    return Q(pk__in=pairs.values("blocker_id")) | Q(pk__in=pairs.values("blocked_id"))


def visible_messages(member):
    player = member.player
    excluded = Player.objects.filter(_excluded_players(player)).exclude(pk=player.pk)
    query = retained_messages().filter(hidden=False, author__user__is_active=True).exclude(author__in=excluded)
    return query if market.enabled_for(player) else query.filter(channel=GENERAL)


def _invited_players(member):
    return Player.objects.filter(chat_member__invited=True, user__is_active=True).exclude(pk=member.player_id).exclude(
        _excluded_players(member.player)).exclude(nick_key="")


def suggestions(member, query):
    query = query.strip().lower()
    if not re.fullmatch(r"[a-z0-9_-]{1,16}", query):
        return []
    return list(_invited_players(member).filter(nick_key__startswith=query).order_by("nick_key").values_list("nick", flat=True)[:6])


def _content(body):
    if not isinstance(body, str):
        raise GameError("Escreva uma mensagem.")
    body = " ".join(unicodedata.normalize("NFKC", body).split())
    if not body or len(body) > 200 or any(unicodedata.category(char).startswith("C") for char in body):
        raise GameError("A mensagem deve ter entre 1 e 200 caracteres válidos.")
    if URL.search(body):
        raise GameError("Links externos estão desativados no chat.")
    comparison = "".join(char for char in unicodedata.normalize("NFKD", body.casefold()) if not unicodedata.combining(char))
    if WORDS.intersection(WORD.findall(comparison)):
        raise GameError("Revise a linguagem antes de enviar a mensagem.")
    return body


def _summary(message):
    return {"id": message.pk, "author": message.author.nick or "Jogador", "body": message.body, "channel": message.channel}


def _reference(player, channel_name, key, author):
    if channel_name == "trades":
        card = Card.objects.filter(pk=key, owner=author, trade_listed=True).first()
        if card and market.eligible(card, market.availability(author)):
            if player.pk == author.pk:
                if trades._policy(author) != "none":
                    return {"state": "active", "card": market.snapshot(card), "nick": author.nick}
            else:
                try:
                    owner = trades.target(player, author.nick)
                    if owner.pk == author.pk:
                        return {"state": "active", "card": market.snapshot(card), "nick": author.nick}
                except GameError:
                    pass
    elif channel_name == "auctions":
        try:
            row = auctions.detail(player, key)
            state = "active" if row["active"] else "closed"
            return {"state": state, "card": row["card"], "amount": row["amount"] or row["minimum"], "id": row["id"], "ends": row["ends"]}
        except GameError:
            pass
    return {"state": "unavailable"}


def _serialize(queryset, messages, member):
    targets = {msg.reply_to_id for msg in messages if msg.reply_to_id}
    replies = {msg.pk: _summary(msg) for msg in queryset.filter(pk__in=targets).select_related("author")}
    references = {}
    values = []
    for msg in messages:
        ref = None
        if msg.market_ref:
            key = (msg.channel, msg.market_ref, msg.author_id)
            if key not in references:
                references[key] = _reference(member.player, msg.channel, msg.market_ref, msg.author)
            ref = references[key]
        values.append(dict(_summary(msg), mine=msg.author_id == member.player_id,
                           created=msg.created.isoformat(), reply=replies.get(msg.reply_to_id), market=ref))
    return values


def _activity_queries(base, member):
    own = base.filter(author_id=member.player_id)
    other = base.exclude(author_id=member.player_id)
    return other.filter(mentions__recipient_id=member.player_id), other.filter(reply_to__in=own)


def _activity_count(queries, member):
    muted = member.muted_players.values("target_id")
    quiet = [*member.market_muted, *([GENERAL] if member.muted else [])]
    ids = [qs.filter(pk__gt=member.seen_activity).exclude(author_id__in=muted).exclude(channel__in=quiet).values("pk") for qs in queries]
    return ids[0].union(ids[1]).count()


def status(player):
    member = membership(player)
    return {"available": bool(member), "unread": _activity_count(_activity_queries(visible_messages(member), member), member) if member else 0}


def feed(member, *, before=None, after=None, check=(), channel_name=GENERAL):
    all_visible = visible_messages(member)
    base = all_visible.filter(channel=channel_name)
    page = base.select_related("author")
    if before is not None:
        page = page.filter(pk__lt=before)
    if after is not None:
        messages = list(page.filter(pk__gt=after).order_by("pk")[:PAGE_SIZE])
        more = False
    else:
        rows = list(page.order_by("-pk")[:PAGE_SIZE + 1])
        messages = list(reversed(rows[:PAGE_SIZE]))
        more = len(rows) > PAGE_SIZE
    room = channel()
    pinned = base.filter(pk=room.pinned_id).select_related("author").first() if room and room.pinned_id else None
    checked = list(base.filter(pk__in=check).select_related("author").order_by("pk"))
    return {"messages": _serialize(base, messages, member), "checked": _serialize(base, checked, member),
            "has_older": more, "paused": bool(room and room.paused), "suspended": member.suspended,
            "pinned": _summary(pinned) if pinned else None, "muted": member.muted if channel_name == GENERAL else channel_name in member.market_muted,
            "muted_players": list(member.muted_players.values_list("target__nick", flat=True)),
            "unread": _activity_count(_activity_queries(all_visible, member), member)}


def activity(member):
    base = visible_messages(member)
    mentions, replies = _activity_queries(base, member)
    events = {}
    for name, queryset in (("mentions", mentions), ("replies", replies)):
        events[name] = _serialize(base, list(queryset.select_related("author").order_by("-pk")[:PAGE_SIZE]), member)
    return {**events, "unread": _activity_count((mentions, replies), member)}


@transaction.atomic
def send(member, *, body, nonce, reply_to=None, channel_name=GENERAL, reference=None):
    try:
        nonce = UUID(nonce)
    except (ValueError, TypeError, AttributeError) as exc:
        raise GameError("Identificador de mensagem inválido.") from exc
    if reference is not None and channel_name not in MARKET_CHANNELS:
        raise GameError("Publique referências nos canais do Mercado.")
    if reference is not None and isinstance(body, str) and not body.strip():
        body = "Carta para troca" if channel_name == "trades" else "Anúncio de leilão"
    body = _content(body)
    if reply_to is not None and (type(reply_to) is not int or not 0 < reply_to <= 2**63 - 1):
        raise GameError("Mensagem de origem inválida.")
    player = Player.objects.select_for_update(no_key=True).get(pk=member.player_id)
    room = _locked_channel()
    member = membership(player)
    if not member or not player.user.is_active:
        raise GameError("Chat indisponível para sua conta.")
    previous = ChatMessage.objects.filter(author=player, nonce=nonce).first()
    if previous:
        return {"id": previous.pk}
    if member.suspended or room.paused:
        raise GameError("Envio de mensagens temporariamente indisponível.")
    if not player.nick:
        raise GameError("Escolha um nick no Perfil antes de escrever.")
    now = timezone.now()
    recent = ChatMessage.objects.filter(author=player, created__gt=now - timedelta(minutes=1))
    if recent.filter(created__gt=now - MIN_INTERVAL).exists() or recent.count() >= MAX_PER_MINUTE:
        raise GameError("Aguarde 10 segundos entre mensagens.")
    origin = visible_messages(member).filter(pk=reply_to, channel=channel_name).first() if reply_to else None
    if reply_to and not origin:
        raise GameError("A mensagem de origem está indisponível.")
    if reference is not None and _reference(player, channel_name, reference, player)["state"] != "active":
        raise GameError("Referência indisponível para compartilhar.")
    message = ChatMessage.objects.create(author=player, nonce=nonce, body=body, reply_to=origin, created=now,
                                         channel=channel_name, market_ref=reference)
    keys = {name.lower() for name in MENTION.findall(body)}
    recipients = _invited_players(member).filter(nick_key__in=keys).values_list("pk", flat=True)
    ChatMention.objects.bulk_create([ChatMention(message=message, recipient_id=pk) for pk in recipients])
    return {"id": message.pk}


@transaction.atomic
def report(member, message_id, category):
    if category not in ChatReport.Category.values:
        raise GameError("Escolha uma categoria de denúncia.")
    _locked_channel()
    message = visible_messages(member).exclude(author_id=member.player_id).filter(pk=message_id).first()
    if not message:
        raise GameError("Mensagem indisponível para denúncia.")
    ChatReport.objects.get_or_create(message=message, reporter=member.player, defaults={"category": category})
    return {"ok": True}


def mark_read(member, through):
    seen = visible_messages(member).filter(pk__lte=through).aggregate(last=Max("pk"))["last"] or 0
    ChatMember.objects.filter(pk=member.pk, seen_activity__lt=seen).update(seen_activity=seen)
    return {"ok": True}


def silence(member, value, message_id=None, channel_name=GENERAL):
    if not isinstance(value, bool):
        raise GameError("Escolha se deseja silenciar ou reativar os avisos.")
    if message_id is None:
        if channel_name == GENERAL:
            ChatMember.objects.filter(pk=member.pk).update(muted=value)
        else:
            with transaction.atomic():
                current = ChatMember.objects.select_for_update().get(pk=member.pk)
                quiet = set(current.market_muted)
                quiet.add(channel_name) if value else quiet.discard(channel_name)
                current.market_muted = sorted(quiet)
                current.save(update_fields=["market_muted"])
    else:
        target = visible_messages(member).exclude(author_id=member.player_id).filter(pk=message_id).values_list("author_id", flat=True).first()
        if not target:
            raise GameError("Mensagem indisponível.")
        if value:
            ChatMute.objects.get_or_create(member=member, target_id=target)
        else:
            ChatMute.objects.filter(member=member, target_id=target).delete()
    return {"ok": True}


@transaction.atomic
def purge():
    now = timezone.now()
    messages = ChatMessage.objects.filter(created__lte=now - MESSAGE_AGE).delete()[1].get("game.ChatMessage", 0)
    reports = ChatReport.objects.filter(created__lte=now - AUDIT_AGE).delete()[0]
    logs = ChatModerationLog.objects.filter(created__lte=now - AUDIT_AGE).delete()[0]
    return {"messages": messages, "reports": reports, "logs": logs}


MEMBERSHIP_ACTIONS = {"invite": ("invited", True), "revoke": ("invited", False),
                      "suspend": ("suspended", True), "resume": ("suspended", False)}
ROOM_ACTIONS = ("pause", "open", "pin", "unpin")
CASE_ACTIONS = ("dismiss", "hide")


class CaseAlreadyReviewed(GameError):
    pass


def moderation_access(user):
    view = user.has_perm("game.view_chatreport")
    return {"view": view, "review": view and user.has_perm("game.change_chatreport")}


@transaction.atomic
def moderate(action, *, subject=None, actor, reason):
    actor, reason = actor.strip(), reason.strip()
    if not actor or not reason or len(actor) > 150 or len(reason) > 200:
        raise GameError("Informe o operador e o motivo da ação.")
    if action in MEMBERSHIP_ACTIONS:
        player = Player.objects.select_for_update(no_key=True, of=("self",)).filter(pk=subject, user__is_active=True).first()
        if not player or not player.nick:
            raise GameError("Jogador ativo com nick não encontrado.")
        _locked_channel()
        field, value = MEMBERSHIP_ACTIONS[action]
        ChatMember.objects.update_or_create(player=player, defaults={field: value},
                                            create_defaults={"invited": action == "invite", field: value})
    elif action in ROOM_ACTIONS:
        room = _locked_channel()
        if action == "pin":
            message = retained_messages().filter(pk=subject, hidden=False).first()
            if not message:
                raise GameError("Mensagem indisponível.")
            room.pinned = message
            room.save(update_fields=["pinned"])
        elif action == "unpin":
            room.pinned = None
            room.save(update_fields=["pinned"])
        else:
            room.paused = action == "pause"
            room.save(update_fields=["paused"])
    elif action in CASE_ACTIONS:
        room = _locked_channel()
        case = ChatReport.objects.select_for_update().filter(pk=subject, status=ChatReport.Status.PENDING).first()
        if not case:
            raise CaseAlreadyReviewed("Denúncia pendente não encontrada.")
        if action == "hide":
            if not retained_messages().filter(pk=case.message_id, hidden=False).update(hidden=True, body=""):
                raise GameError("Conteúdo indisponível. Encerre a denúncia pela opção de dispensar.")
            if room.pinned_id == case.message_id:
                room.pinned = None
                room.save(update_fields=["pinned"])
            related = ChatReport.objects.filter(message_id=case.message_id, status=ChatReport.Status.PENDING)
            subjects = list(related.values_list("pk", flat=True))
            related.update(status=ChatReport.Status.RESOLVED)
            ChatModerationLog.objects.bulk_create([
                ChatModerationLog(actor=actor, action=action, subject_id=key, reason=reason)
                for key in subjects
            ])
            return
        else:
            case.status = ChatReport.Status.DISMISSED
            case.save(update_fields=["status"])
    else:
        raise GameError("Ação de moderação inválida.")
    ChatModerationLog.objects.create(actor=actor, action=action, subject_id=subject, reason=reason)


def case_text(case):
    return retained_messages().filter(pk=case.message_id, hidden=False).values_list("body", flat=True).first()
