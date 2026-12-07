"""Saldo do jogo e lançamentos auditáveis. O saldo sintético tem carteira própria. A entrada de Diamantes
comprados passa pela porta (`diamond_gate`)."""
from django.db import transaction

from .models import DiamondAccount, DiamondEntry
from .services import GameError

Kind = DiamondEntry.Kind
MAX_CONVERSION = 32767  # WalletIntent.quantity é um PositiveSmallIntegerField.
MAX_BALANCE = 2**53 - 1  # Inteiro exato também no cliente JavaScript.
PRODUCT = "dota86_diamonds"
DELTAS = {
    Kind.CREDIT: (1, 0), Kind.SPEND: (-1, 0), Kind.RESERVE: (0, 1),
    Kind.RELEASE: (0, -1), Kind.CAPTURE: (-1, -1), Kind.REFUND: (1, 0),
}


def summary(player, *, sandbox=False):
    account = DiamondAccount.objects.filter(player=player, sandbox=sandbox).first()
    if account is None:
        return {"balance": 0, "reserved": 0, "available": 0, "history": []}
    history = list(account.entries.order_by("-pk")[:40].values(
        "kind", "source", "reference", "amount", "balance_after", "reserved_after", "created",
    ))
    return {"balance": account.balance, "reserved": account.reserved,
            "available": account.balance - account.reserved, "history": history}


@transaction.atomic
def record(player, kind, amount, *, source, reference, sandbox):
    """Uma referência por operação. Retentativas precisam usar os mesmos dados."""
    if type(amount) is not int or not 0 < amount <= MAX_BALANCE:
        raise GameError("Quantidade de Diamantes inválida.")
    if kind not in DELTAS or not source or len(source) > 32:
        raise GameError("Operação de Diamantes inválida.")
    account, _ = DiamondAccount.objects.select_for_update().get_or_create(player=player, sandbox=sandbox)
    related = {entry.kind: entry for entry in account.entries.filter(source=source, reference=reference)}
    prior = related.get(kind)
    if prior:
        if prior.amount != amount:
            raise GameError("Quantidade divergente para a mesma operação.")
        return prior
    if kind in (Kind.RELEASE, Kind.CAPTURE):
        reservation = related.get(Kind.RESERVE)
        if not reservation or reservation.amount != amount or {Kind.CAPTURE, Kind.RELEASE}.intersection(related):
            raise GameError("Reserva de Diamantes indisponível.")
    if kind == Kind.REFUND:
        charge = related.get(Kind.SPEND) or related.get(Kind.CAPTURE)
        if not charge or charge.amount != amount:
            raise GameError("Cobrança de Diamantes indisponível para estorno.")
    if kind in (Kind.SPEND, Kind.RESERVE) and {Kind.SPEND, Kind.RESERVE}.intersection(related):
        raise GameError("Já existe uma cobrança com essa referência.")
    balance_delta, reserve_delta = DELTAS[kind]
    balance = account.balance + balance_delta * amount
    reserved = account.reserved + reserve_delta * amount
    if not 0 <= reserved <= balance <= MAX_BALANCE:
        raise GameError("Saldo de Diamantes insuficiente ou fora do limite.")
    account.balance, account.reserved = balance, reserved
    account.save(update_fields=("balance", "reserved"))
    return account.entries.create(kind=kind, source=source, reference=reference, amount=amount,
                                  balance_after=balance, reserved_after=reserved)
