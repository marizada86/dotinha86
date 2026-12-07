"""Exclusão dos dados de uma conta no Dota86 (SPEC-DOTA86-044). A conta Marizverso é do site; aqui é só o jogo.

Sem compra (nem Diamante comprado) nem Fundador: apaga o usuário e tudo em cascata. Com registro financeiro: anonimiza (sem nick, e-mail, nome de
usuário nem vínculo) e guarda só as compras e os lançamentos do Fundador. Nos dois casos o nome dela sai das partidas e
das listas de oponentes dos outros."""
from __future__ import annotations

from django.db import transaction
from django.db.models import Q

from . import auctions, diamond_gate
from .models import (Achievement, Auction, AuctionBid, CharacterRequest, DailyActivity, Deck, DefenseDeck, DiamondEntry,
                     FederatedIdentity, ItemDiscovery,
                     ChatMember, ChatMention, ChatMessage, ChatMute, ChatReport, Friendship, Match, NoticeRead,
                     Player, PlayerBlock, PlaytestBatch, PollVote, Post, PostLike, PostReport, PostSuspension,
                     ProfilePreference, Rating,
                     RequestVote, SandboxDeck, SetClaim, Trade)

REMOVED = "Jogador removido"
MONEY_ACTIONS = Q(action__startswith="founder_") | Q(action__startswith="marizetes_")


def bought_diamonds(p: Player) -> bool:
    """Diamante que entrou por uma porta de compra; o ganho no jogo (Roleta, missões) não é registro financeiro."""
    entries = [gate["entry"] for gate in diamond_gate.GATES.values()]
    return DiamondEntry.objects.filter(account__player=p, account__sandbox=False, source__in=entries).exists()


def has_money(p: Player) -> bool:
    return bool(p.founder_since or p.founder_reported or p.wallet_intents.exists()
                or p.ledger.filter(MONEY_ACTIONS).exists() or bought_diamonds(p))


def _faced(p: Player):
    """Partidas dos outros em que o nome dela ficou gravado como adversário."""
    return Match.objects.filter(mode="pvp", replay__pvp__defender=p.pk).exclude(owner=p)


def _offers(p: Player):
    for r in Rating.objects.exclude(player=p).exclude(offer={}):
        kept = [o for o in r.offer.get("opponents", []) if not (o.get("kind") == "human" and o.get("id") == p.pk)]
        if len(kept) != len(r.offer.get("opponents", [])):
            yield r, kept


def preview(p: Player) -> dict:
    """O que a exclusão tocaria (só contagens, sem dado pessoal)."""
    return {"jogador": p.pk, "modo": "anonimizar" if has_money(p) else "apagar", "cartas": p.cards.count(),
            "decks": p.decks.count(), "partidas": p.matches.count(), "lancamentos": p.ledger.count(),
            "compras": p.wallet_intents.count(), "partidas_alheias": _faced(p).count(),
            "listas_alheias": sum(1 for _ in _offers(p)), "pedidos": p.char_requests.count()}


@transaction.atomic
def delete(player_id: int) -> dict:
    auctions.lock_room()
    auctions.close_for_account(player_id)
    p = Player.objects.select_for_update().get(pk=player_id)
    done = preview(p)
    _faced(p).update(opponent=REMOVED)
    for r, kept in list(_offers(p)):
        r.offer = {**r.offer, "opponents": kept}
        r.save(update_fields=["offer"])
    user = p.user
    if done["modo"] == "apagar":
        user.delete()                               # o resto sai em cascata
        return done
    for model, field in ((Match, "owner"), (DefenseDeck, "player"), (Deck, "owner"), (SandboxDeck, "owner"),
                         (PlaytestBatch, "owner"), (Rating, "player"), (Achievement, "player"),
                         (ItemDiscovery, "player"), (SetClaim, "player"), (RequestVote, "player"),
                         (CharacterRequest, "requester"), (NoticeRead, "player"), (DailyActivity, "player"),
                         (PollVote, "player"), (Post, "author"), (PostLike, "player"),
                         (PostSuspension, "player")):
        model.objects.filter(**{field: p}).delete()
    Friendship.objects.filter(Q(first=p) | Q(second=p)).delete()
    PlayerBlock.objects.filter(Q(blocker=p) | Q(blocked=p)).delete()
    ProfilePreference.objects.filter(player=p).delete()
    ChatMessage.objects.filter(author=p).delete()
    ChatMember.objects.filter(player=p).delete()
    ChatMention.objects.filter(recipient=p).delete()
    ChatMute.objects.filter(target=p).delete()
    ChatReport.objects.filter(reporter=p).update(reporter=None)
    PostReport.objects.filter(reporter=p).update(reporter=None)
    Trade.objects.filter(sender=p).update(sender=None)
    Trade.objects.filter(recipient=p).update(recipient=None)
    Auction.objects.filter(seller=p).update(seller=None)
    Auction.objects.filter(leader=p).update(leader=None)
    AuctionBid.objects.filter(bidder=p).update(bidder=None)
    p.cards.all().delete()
    p.ledger.exclude(MONEY_ACTIONS).delete()
    FederatedIdentity.objects.filter(user=user).delete()
    p.nick, p.nick_history, p.nick_changed, p.title = "", [], None, ""
    p.subscriber, p.subscriber_until, p.perks, p.playtester = False, None, [], False
    p.save(update_fields=["nick", "nick_key", "nick_history", "nick_changed", "title", "subscriber",
                          "subscriber_until", "perks", "playtester"])
    user.username, user.email, user.first_name, user.last_name = f"removido_{p.pk}", "", "", ""
    user.is_active, user.last_login = False, None
    user.set_unusable_password()
    user.save()
    return done
