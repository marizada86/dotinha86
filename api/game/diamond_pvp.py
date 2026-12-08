"""Ensaio independente do Competitivo. A carteira usada aqui é sempre sintética."""
import logging
from datetime import timedelta
from secrets import randbelow
from uuid import UUID

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from dota86 import strength
from dota86.match import play_match
from dota86.replay_view import swap_sides
from dota86.snapshot import lineup_from_json, lineup_to_json

from . import diamonds as D
from . import market, services as S, vip_shop as VS
from .models import ChatMember, DiamondDuel, Player

logger = logging.getLogger(__name__)
Status = DiamondDuel.Status
OPEN = (Status.INVITED, Status.READY, Status.RUNNING)
ACTIONS = {
    Status.INVITED: ("accept", "decline", "cancel"),
    Status.READY: ("start", "cancel"),
    Status.RUNNING: ("resolve",),      # só duelos herdados: o início agora liquida (PLAN-DOTA86-062 Lote B)
}
STAKE_STEP = 5
STAKE_MAX = 25
INVITE_TTL = timedelta(minutes=15)
READY_TTL = timedelta(minutes=5)
SOURCE = "pvp_sandbox"


def enabled():
    return (settings.PVP_DIAMONDS_SANDBOX and VS.sandbox() and not settings.FEDERATION_ENABLED
            and not settings.WALLET_ENABLED)


def _eligible(player):
    return (player.user.is_active and bool(player.nick) and ChatMember.objects.filter(
        player=player, invited=True, suspended=False, muted=False).exists())


def available_to(player):
    return enabled() and _eligible(player)


def _invitation_allowed(players):
    sender, recipient = players
    return _eligible(sender) and _eligible(recipient) and not market.blocked(sender.pk, recipient.pk)


def _involving(*ids):
    return Q(sender_id__in=ids) | Q(recipient_id__in=ids)


def _terms(stake):
    total = stake * 2
    fee = total // 10
    return {"stake": stake, "total": total, "fee": fee, "prize": total - fee}


def _payload(duel, viewer):
    return {"id": str(duel.pk), **_terms(duel.stake), "status": duel.status, "expires": duel.expires.isoformat(),
            "sender": duel.sender.nick if duel.sender else "", "recipient": duel.recipient.nick if duel.recipient else "",
            "sent_by_you": duel.sender_id == viewer.pk, "winner": duel.winner, "reason": duel.reason,
            "power_gap": round(abs(duel.power_a - duel.power_b), 2) if duel.power_b is not None else None,
            "battle": bool(duel.replay)}


def state(player):
    if not enabled() or not player.user.is_active:
        return {"enabled": False}
    recent = (DiamondDuel.objects.filter(_involving(player.pk)).select_related("sender", "recipient")
              .order_by("-created")[:30])
    wallet = D.summary(player, sandbox=True)
    return {"enabled": True, "can_invite": _eligible(player), "available": wallet["available"],
            "reserved": wallet["reserved"], "terms": {"options": [_terms(stake) for stake in
                                                                 range(STAKE_STEP, STAKE_MAX + 1, STAKE_STEP)],
                                                      "invite_minutes": int(INVITE_TTL.total_seconds()) // 60},
            "duels": [_payload(duel, player) for duel in recent]}


def _lineup(player, deck_id):
    deck = player.decks.filter(pk=deck_id).first()
    if not deck:
        raise S.GameError("Escolha um deck salvo.")
    S.require_out_of_defense(player, deck.card_ids())
    lineup, _ = S._lineup(player, deck.tactic, deck.team_card_id, deck.slots)
    cards = sorted(i for i in deck.card_ids() if i is not None)       # para reconferir a defesa no início
    return {**lineup_to_json(lineup), "cards": cards}, strength.strength_index(S.catalog(), lineup)


@transaction.atomic
def invite(player, nick, deck, stake, nonce, *, confirmed=False):
    if not available_to(player):
        raise S.GameError("Convites de teste indisponíveis.")
    if type(stake) is not int or not STAKE_STEP <= stake <= STAKE_MAX or stake % STAKE_STEP:
        raise S.GameError("Escolha um múltiplo de 5 entre 5 e 25 Diamantes.")
    if type(deck) is not int or deck <= 0 or not isinstance(nick, str) or confirmed is not True:
        raise S.GameError("Informe o nick e o deck salvo e confirme os termos.")
    nonce = UUID(str(nonce))
    recipient_id = Player.objects.filter(nick_key=nick.strip().lower()).exclude(pk=player.pk).values_list("pk", flat=True).first()
    if not recipient_id:
        raise S.GameError("Convite indisponível para este jogador.")
    players = market.lock_players(player.pk, recipient_id)
    if len(players) != 2 or not _invitation_allowed((players[player.pk], players[recipient_id])):
        raise S.GameError("Convite indisponível para este jogador.")
    prior = DiamondDuel.objects.filter(sender_id=player.pk, nonce=nonce).first()
    if prior:
        if (prior.recipient_id, prior.sender_deck, prior.stake) != (recipient_id, deck, stake):
            raise S.GameError("Referência já usada para outro convite.")
        return _payload(prior, player)
    now = timezone.now()
    if DiamondDuel.objects.filter(sender_id=player.pk, created__gt=now - INVITE_TTL).count() >= 3:
        raise S.GameError("Limite de 3 convites em 15 minutos.")
    pair = Q(sender_id=player.pk, recipient_id=recipient_id) | Q(sender_id=recipient_id, recipient_id=player.pk)
    if DiamondDuel.objects.filter(pair, status__in=OPEN, expires__gt=now).exists():
        raise S.GameError("Já existe um duelo aberto entre vocês.")
    snapshot, power = _lineup(players[player.pk], deck)
    row = DiamondDuel.objects.create(sender_id=player.pk, recipient_id=recipient_id, stake=stake, nonce=nonce,
                                    sender_deck=deck, lineup_a=snapshot, power_a=power, expires=now + INVITE_TTL)
    return _payload(row, player)


def _wallet(player, kind, amount, duel):
    D.record(player, kind, amount, source=SOURCE, reference=duel.pk, sandbox=True)


def _finish(duel, players, now, reason, winner=""):
    if duel.status in (Status.READY, Status.RUNNING):
        for player in players.values():
            _wallet(player, D.Kind.CAPTURE if winner else D.Kind.RELEASE, duel.stake, duel)
    if winner:
        player_id = duel.sender_id if winner == "A" else duel.recipient_id
        _wallet(players[player_id], D.Kind.CREDIT, _terms(duel.stake)["prize"], duel)
    duel.status = Status.SETTLED if winner else Status.RETURNED
    duel.winner, duel.reason, duel.closed_at = winner, reason, now
    duel.save(update_fields=("status", "winner", "reason", "closed_at", "replay"))


def _locked(duel_id, viewer=None):
    qs = DiamondDuel.objects.filter(pk=duel_id)
    if viewer is not None:
        qs = qs.filter(_involving(viewer.pk))
    sides = qs.values_list("sender_id", "recipient_id").first()
    if sides is None:
        raise S.GameError("Duelo indisponível.")
    players = market.lock_players(*(pk for pk in sides if pk is not None))
    duel = qs.select_for_update().first()
    if duel is None:
        raise S.GameError("Duelo indisponível.")
    return duel, players


def _play(duel, players):
    """Roda o motor com a semente guardada e liquida. Só uma falha técnica (o motor não responde) devolve as reservas
    como `no_result`: abandonar a tela nunca chega aqui, porque o resultado sai no início."""
    try:
        result = play_match(S.catalog(), lineup_from_json(duel.lineup_a), lineup_from_json(duel.lineup_b), seed=duel.seed)
    except Exception:
        logger.exception("Duelo %s: falha técnica ao jogar", duel.pk)
        return _finish(duel, players, timezone.now(), "no_result")
    finished = timezone.now()
    replay = getattr(result, "replay", None)
    duel.replay = replay() if callable(replay) else {}
    if result.reason == "tie_default":
        _finish(duel, players, finished, "draw")
    elif result.winner not in ("A", "B") or result.reason not in ("throne", "bar", "pw"):
        _finish(duel, players, finished, "invalid")
    else:
        _finish(duel, players, finished, result.reason, result.winner)


def _settle_running(duel, players, now):
    """Duelo `RUNNING` (herdado de antes do Lote B, ou sem uma das contas): liquida na hora, sem devolver reservas."""
    if len(players) != 2:
        _finish(duel, players, now, "account_removed")
    else:
        _play(duel, players)


def _expiry(duel, players, now):
    if len(players) != 2:
        return "account_removed"
    if now >= duel.expires and duel.status != Status.RUNNING:
        return "expired"
    if not _invitation_allowed(tuple(players.values())):
        return "restricted"
    return None


@transaction.atomic
def respond(player, duel_id, action, *, deck=None, stake=None, confirmed=False):
    if not enabled() or not player.user.is_active:
        raise S.GameError("Ensaio indisponível.")
    duel, players = _locked(duel_id, player)
    now = timezone.now()
    if duel.status not in OPEN:
        return _payload(duel, player)
    if duel.status == Status.RUNNING:
        _settle_running(duel, players, now)
        return _payload(duel, player)
    reason = _expiry(duel, players, now)
    if reason:
        _finish(duel, players, now, reason)
        return _payload(duel, player)
    if action == "sync":
        return _payload(duel, player)
    sender = player.pk == duel.sender_id
    if action == "accept" and duel.status in (Status.READY, Status.RUNNING):
        if not sender and confirmed is True and stake == duel.stake and deck == duel.recipient_deck:
            return _payload(duel, player)
    if action not in ACTIONS[duel.status]:
        raise S.GameError("Ação indisponível neste ponto do duelo.")
    if (action == "decline" and sender) or (action == "cancel" and duel.status == Status.INVITED and not sender):
        raise S.GameError("Ação indisponível para este jogador.")
    if action == "accept":
        if sender or confirmed is not True or type(stake) is not int or stake != duel.stake or type(deck) is not int:
            raise S.GameError("Confirme a participação e escolha um deck salvo.")
        if DiamondDuel.objects.filter(_involving(*players), status__in=(Status.READY, Status.RUNNING)).exists():
            raise S.GameError("Um dos jogadores ainda tem um duelo reservado. Atualize a lista ou aguarde o encerramento.")
        duel.lineup_b, duel.power_b = _lineup(players[player.pk], deck)
        for side in players.values():
            _wallet(side, D.Kind.RESERVE, duel.stake, duel)
        duel.status, duel.accepted_at, duel.recipient_deck = Status.READY, now, deck
        duel.expires = now + READY_TTL
        duel.save(update_fields=("status", "accepted_at", "recipient_deck", "lineup_b", "power_b", "expires"))
    elif action == "start":
        # quem colocou na defesa uma carta da formação depois de aceitar não luta com ela (PLAN-DOTA86-067)
        for side, lineup in ((duel.sender_id, duel.lineup_a), (duel.recipient_id, duel.lineup_b)):
            S.require_out_of_defense(players[side], lineup.get("cards", []))
        # o resultado sai agora, na mesma transação: fechar a tela, recarregar ou perder a resposta não o desfaz
        duel.status, duel.started_at, duel.seed = Status.RUNNING, now, randbelow(1 << 31)
        duel.save(update_fields=("status", "started_at", "seed"))
        _play(duel, players)
    else:
        _finish(duel, players, now, action)
    return _payload(duel, player)


@transaction.atomic
def _close_due(duel_id):
    duel, players = _locked(duel_id)
    now = timezone.now()
    if duel.status == Status.RUNNING:
        _settle_running(duel, players, now)
        return True
    reason = _expiry(duel, players, now)
    if reason and duel.status in OPEN:
        _finish(duel, players, now, reason)
        return True
    return False


def settle_due(player=None):
    if not enabled():
        return 0
    due = DiamondDuel.objects.filter(status__in=OPEN).filter(
        Q(expires__lte=timezone.now()) | Q(sender__isnull=True) | Q(recipient__isnull=True) | Q(status=Status.RUNNING))
    if player is not None:
        due = due.filter(_involving(player.pk))
    return sum(_close_due(pk) for pk in list(due.order_by("expires").values_list("pk", flat=True)[:100]))


def battle(player, duel_id):
    """Batalha de um duelo já liquidado, no formato da janela de batalha, vista de quem pede (`Você` = o jogador).
    O convidado recebe o replay com os lados trocados. Só os dois participantes, e só depois do resultado."""
    if not enabled() or not player.user.is_active:
        raise S.GameError("Ensaio indisponível.")
    duel = DiamondDuel.objects.filter(pk=duel_id).filter(_involving(player.pk)).select_related("sender", "recipient").first()
    if duel is None or duel.status in OPEN or not duel.replay:
        raise S.GameError("Batalha indisponível.")
    sender = player.pk == duel.sender_id
    other = duel.recipient if sender else duel.sender
    replay = duel.replay if sender else swap_sides(duel.replay)
    mine = "A" if sender else "B"
    terms = _terms(duel.stake)
    settled = duel.status == Status.SETTLED
    won = settled and duel.winner == mine
    delta = terms["prize"] - duel.stake if won else (-duel.stake if settled else 0)
    return {"id": f"duel:{duel.pk}", "duel": str(duel.pk), "mode": "duel", "opponent": other.nick if other else "Conta indisponível",
            "stage": None, "seed": duel.seed, "won": bool(won), "reason": replay.get("reason") or duel.reason,
            "ended_phase": replay.get("ended_phase", ""), "log": [], "replay": replay, "casual": False, "trace": [],
            "created": (duel.closed_at or duel.created).isoformat(),
            "rewards": {"duel": {**terms, "settled": settled, "won": bool(won), "delta": delta, "reason": duel.reason},
                        "points": 0, "fragments": 0, "pro_xp": 0, "full_reward": True, "worn_cards": []}}
