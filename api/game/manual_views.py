"""Manual do jogo (PLAN-DOTA86-016, SPEC-DOTA86-014 MAN0): os números que o Manual cita, lidos do motor."""
from __future__ import annotations

from django.conf import settings
from django.views.decorators.http import require_GET

from dota86 import manual
from dota86 import rules as R

from . import community as CM
from . import diamond_gate
from . import founder
from . import market_feed as MF
from . import posts as PS
from . import trades
from . import sponsorship as SPN
from . import wheel as WH
from .views import api


@require_GET
@api
def manual_numbers(request, p):
    numbers = manual.numbers()
    # PLAN-DOTA86-033: o parágrafo promete o pacote, então fica de fora enquanto só playtesters veem (eles não recebem)
    if founder.sees(p) and settings.DOTA86_FOUNDER_AUDIENCE == "all":
        numbers.update(founder_on=1, founder_days=founder.VIP_DAYS)
    if R.COMBAT_V2:                        # a seção do combate novo só entra com a chave ligada (PLAN-DOTA86-075)
        numbers["combat_v2_on"] = 1
    if WH.enabled():                       # a seção da Roleta só entra com ela ligada
        numbers["wheel_on"] = 1
        if WH.pays_diamonds():
            numbers["wheel_diamonds"] = 1
    if diamond_gate.is_open():             # com a porta dos Diamantes aberta, o Manual deixa de vender em Marizetes
        numbers["diamonds_only"] = 1
    if SPN.enabled():                      # idem o Patrocínio
        numbers["sponsorship_on"] = 1
    if CM.enabled():                       # idem a Comunidade
        numbers["community_on"] = 1
    if PS.enabled():                       # idem o Mural, com os limites lidos do código
        numbers.update(PS.manual_numbers())
    if MF.enabled() and settings.DOTA86_MARKET_ENABLED:      # idem o Feed de drops do Mercado
        numbers.update(feed_on=1, feed_days=MF.RETENTION.days, feed_proposal_hours=int(trades.LIFETIME.total_seconds() // 3600))
    return {"numbers": numbers}
