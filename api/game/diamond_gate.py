"""Porta de entrada dos Diamantes (PLAN-DOTA86-073 §4).

Uma porta faz um só trabalho: cotar, confirmar, receber o recibo e creditar. Lojas, preços, saldo e histórico não
sabem qual porta foi usada. `DOTA86_DIAMOND_SOURCE` diz qual está aberta (vazio = nenhuma) e
`DOTA86_DIAMOND_ACCEPT_TEST` diz se o saldo de teste vale neste ambiente.

Fechar a porta impede cotação e cobrança novas. A entrega do que já foi cobrado continua.
"""
from django.conf import settings

from . import vip_shop

# `entry` é a origem gravada no extrato de Diamantes.
GATES = {"marizetes": {"entry": "marizetes_conversion"}}


def is_open() -> bool:
    # Sem a Loja VIP aberta não há onde gastar: a porta continua fechada.
    return settings.DIAMOND_SOURCE in GATES and vip_shop.enabled()


def offered() -> bool:
    """A tela só mostra a conversão quando a porta está aberta e há carteira para cobrar."""
    return is_open() and bool(settings.WALLET_ENABLED)


def accepts(funding) -> bool:
    """Atestado de origem que a Central manda na cotação, no recibo e no evento."""
    return funding == "paid" or (funding == "sandbox" and settings.DIAMOND_ACCEPT_TEST)
