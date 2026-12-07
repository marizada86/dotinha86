"""Conferência dos Diamantes (PLAN-DOTA86-060 B-011): saldos, lançamentos e recibos em JSON.

Sem nick, e-mail, identificador da conta central, impressão digital ou credencial: a conta aparece só pelo número
interno do jogo. Só lê. Uso: python manage.py diamond_export > diamantes.json
"""
import json

from django.core.management.base import BaseCommand
from django.core.serializers.json import DjangoJSONEncoder

from ... import diamonds
from ...models import DiamondAccount, WalletIntent

RECEIPT = ("id", "price", "currency", "funding")


def export() -> dict:
    accounts = []
    for account in DiamondAccount.objects.order_by("player_id", "sandbox"):
        entries = list(account.entries.order_by("pk").values(
            "kind", "source", "reference", "amount", "balance_after", "reserved_after", "created"))
        balance = sum(diamonds.DELTAS[e["kind"]][0] * e["amount"] for e in entries)
        reserved = sum(diamonds.DELTAS[e["kind"]][1] * e["amount"] for e in entries)
        accounts.append({"player": account.player_id, "sandbox": account.sandbox, "balance": account.balance,
                         "reserved": account.reserved,
                         "matches_entries": (balance, reserved) == (account.balance, account.reserved),
                         "entries": entries})
    conversions = [
        {"intent": intent.pk, "player": intent.player_id, "state": intent.state, "quantity": intent.quantity,
         "price": intent.price, "purchase": intent.central_purchase_id, "created": intent.created,
         "receipt": {k: intent.receipt[k] for k in RECEIPT if k in intent.receipt} if intent.receipt else None}
        for intent in WalletIntent.objects.filter(product=diamonds.PRODUCT).order_by("created", "pk")
    ]
    return {"accounts": accounts, "conversions": conversions}


class Command(BaseCommand):
    help = "Exporta saldos, lançamentos e recibos de Diamantes para conferência."

    def handle(self, *args, **options):
        self.stdout.write(json.dumps(export(), cls=DjangoJSONEncoder, ensure_ascii=False, indent=1))
