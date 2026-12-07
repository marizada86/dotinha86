"""Roleta no servidor (SPEC-DOTA86-047, B-002): saldo de giros, sorteio e pagamento. Regras e chances no motor
(`dota86.wheel`). Giro é grátis e igual para todos; o servidor sorteia e a tela só mostra.

Tudo do giro sai num lançamento `wheel_spin` do Ledger, que também guarda a chave da requisição: repetir a mesma chave
devolve o mesmo prêmio sem pagar de novo. Prêmios da roleta não gastam o limite diário de baús, não contam na sorte
acumulada nem no total de baús abertos das Melhorias.
"""
from __future__ import annotations

import re
from datetime import datetime, time, timedelta
from uuid import NAMESPACE_URL, uuid5

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from dota86 import chests
from dota86 import economy as E
from dota86 import pve
from dota86 import wheel as W

from . import diamonds as D
from . import services as S
from . import vip_shop as VS
from .models import Card, Ledger, Player, WheelPool, WheelState

ACTION = "wheel_spin"
REQUEST_ID = re.compile(r"^[A-Za-z0-9-]{8,64}$")
AMATEUR_STAGES = len(pve.CIRCUITS[0].stages)


def enabled() -> bool:
    return bool(settings.DOTA86_WHEEL_ON)


def pays_diamonds() -> bool:
    return bool(settings.WHEEL_DIAMONDS) and VS.enabled()


def _locked_out(p: Player) -> bool:
    return p.starter_chests_left > 0               # abre depois do pacote inicial


def _available(state: WheelState | None, window: int) -> int:
    if state is None:
        return W.accrue(0, None, window)
    return W.accrue(state.spins, state.window, window)


def _next_window_at(now: datetime) -> str:
    start = datetime.combine(now.date(), time.min)
    return timezone.make_aware(start + timedelta(hours=(now.hour // W.WINDOW_HOURS + 1) * W.WINDOW_HOURS)).isoformat()


def weekly_pool(day) -> list[tuple[str, str]]:
    """O pool da semana: o que o admin trocou, ou o automático do motor."""
    override = WheelPool.objects.filter(week=W.week_start(day)).first()
    if override:
        return [(kind, card_id) for kind, card_id in override.cards]
    return W.weekly_pool(S.catalog(), day)


def _vip(p: Player, state: WheelState | None, today) -> dict:
    won = timezone.localdate(state.vip_won_at) if state and state.vip_won_at else None
    closed = p.pve_cleared >= AMATEUR_STAGES or (p.career_progress or {}).get("amateur_complete", False)
    ok = W.vip_allowed(closed, won, today)
    reason = None if ok else "amateur" if not closed else "cooldown"
    # a espera é uma só: quem ganhou o mês de Dotinha+ há menos de 90 dias também espera pelos Diamantes
    return {"eligible": ok, "reason": reason, "days": W.VIP_DAYS, "cooldown_days": W.VIP_COOLDOWN_DAYS,
            "diamonds": W.DIAMOND_PRIZE if pays_diamonds() else None,
            "again_on": (won + timedelta(days=W.VIP_COOLDOWN_DAYS)).isoformat() if reason == "cooldown" else None}


def summary(p: Player) -> dict | None:
    """Para o menu (`/api/me`): None com a Roleta desligada, sem tocar nas tabelas dela."""
    if not enabled():
        return None
    if _locked_out(p):
        return {"spins": 0, "locked": True}
    window = W.window_index(timezone.localtime())
    return {"spins": _available(WheelState.objects.filter(player=p).first(), window), "locked": False}


def _last(p: Player) -> dict | None:
    """O último prêmio, para a tela (sem a chave do pedido nem os ids das cartas)."""
    entry = Ledger.progress(p).filter(action=ACTION).order_by("-pk").first()
    if not entry:
        return None
    detail = {k: v for k, v in entry.detail.items() if k not in ("request", "cards", "chests", "batch")}
    return {**detail, "at": entry.created.isoformat()}


def state(p: Player) -> dict:
    now = timezone.localtime()
    saved = WheelState.objects.filter(player=p).first()
    vip = _vip(p, saved, now.date())
    monday = W.week_start(now.date())
    return {
        "locked": _locked_out(p),
        "spins": 0 if _locked_out(p) else _available(saved, W.window_index(now)),
        "per_window": W.SPINS_PER_WINDOW, "cap": W.SPINS_CAP, "window_hours": W.WINDOW_HOURS,
        "next_window_at": _next_window_at(now),
        "odds": [{"id": prize, "chance": weight * 100 / W.WEIGHT_TOTAL}
                 for prize, weight in W.weights(vip["eligible"]).items()],
        "vip": vip,
        "last": _last(p),
        "pool": {"cards": [{"kind": k, "card_id": c} for k, c in weekly_pool(now.date())],
                 "ends_at": timezone.make_aware(datetime.combine(monday + timedelta(days=7), time.min)).isoformat(),
                 "rarity_odds": W.WEEKLY_RARITY_ODDS, "item_rarity": W.WEEKLY_ITEM_RARITY},
    }


def _shop_chest() -> list[tuple[str, str, str]]:
    """O baú comum da Loja, com a carta extra, sem sorte acumulada."""
    cat = S.catalog()
    cards = chests.random_cards(cat, S._rng, E.SHOP_CHEST_CARDS)
    bonus = chests.draw_chest_bonus(chests.pools(cat), S._rng)
    return [*cards, bonus] if bonus else cards


@transaction.atomic
def spin(player_id: int, request_id, batch: str | None = None) -> dict:
    """Um giro. Devolve o detalhe gravado no Ledger (prêmio e ids das cartas criadas)."""
    if not isinstance(request_id, str) or not REQUEST_ID.match(request_id):
        raise S.GameError("Pedido de giro inválido")
    p = S._locked(player_id)                      # a linha travada serializa os giros da conta
    done = Ledger.progress(p).filter(action=ACTION, detail__request=request_id).first()
    if done:
        return done.detail
    if _locked_out(p):
        raise S.GameError("Abra o pacote inicial antes de girar a roleta")
    now = timezone.localtime()
    window = W.window_index(now)
    saved = WheelState.objects.filter(player=p).first()
    available = _available(saved, window)
    if available <= 0:
        raise S.GameError("Sem giros agora")
    saved = saved or WheelState(player=p)
    saved.spins, saved.window = available - 1, window

    out = W.spin(S._rng, _vip(p, saved, now.date())["eligible"], weekly_pool(now.date()))
    detail = {"request": request_id, "prize": out["prize"]}
    if batch:
        detail["batch"] = batch
    fragments = out.get("fragments", 0)
    if fragments:
        detail["amount"] = fragments                       # `fragments` é o nome da coluna do lançamento
    elif "chests" in out:
        detail["chests"] = [[c.pk for c in S._give(p, _shop_chest())] for _ in range(out["chests"])]
    elif "theme" in out:
        detail.update(theme=out["theme"], position=out["position"])
        cards = chests.themed_chest(S.catalog(), S._rng, out["theme"], out["position"])
        detail["cards"] = [c.pk for c in S._give(p, cards)]
    elif "card" in out:
        detail["cards"] = [c.pk for c in S._give(p, [out["card"]])]
    elif pays_diamonds():
        D.record(p, D.Kind.CREDIT, W.DIAMOND_PRIZE, source="wheel",
                 reference=uuid5(NAMESPACE_URL, f"dotinha86/wheel/{p.pk}/{request_id}"), sandbox=VS.sandbox())
        saved.vip_won_at = timezone.now()
        detail["diamonds"] = W.DIAMOND_PRIZE
    else:
        start = max(timezone.now(), p.subscriber_until or timezone.now())
        p.subscriber_until = start + timedelta(days=out["days"])
        saved.vip_won_at = timezone.now()
        detail.update(days=out["days"], subscriber_until=p.subscriber_until.isoformat())
    saved.save()
    S._move(p, ACTION, fragments=fragments, **detail)       # grava o jogador (inclusive o prazo do Dotinha+)
    return detail


@transaction.atomic
def spin_all(player_id: int, request_id) -> list[dict]:
    """Motor da roleta (SPEC-DOTA86-049): gasta todos os giros guardados, um lançamento por giro. Tudo ou nada; repetir
    a chave devolve o mesmo grupo sem pagar de novo."""
    if not isinstance(request_id, str) or not REQUEST_ID.match(request_id) or len(request_id) > 60:
        raise S.GameError("Pedido de giro inválido")
    p = S._locked(player_id)
    done = list(Ledger.progress(p).filter(action=ACTION, detail__batch=request_id).order_by("pk"))
    if done:
        return [entry.detail for entry in done]
    S.require_perk(p, "wheel_multi")
    if _locked_out(p):
        raise S.GameError("Abra o pacote inicial antes de girar a roleta")
    available = _available(WheelState.objects.filter(player=p).first(), W.window_index(timezone.localtime()))
    if available <= 0:
        raise S.GameError("Sem giros agora")
    return [spin(player_id, f"{request_id}-{n}", batch=request_id) for n in range(available)]


def result_json(p: Player, detail: dict, card_json) -> dict:
    """O prêmio para a tela, com as cartas como estão hoje (uma já desmontada não volta na repetição)."""
    ids = [*detail.get("cards", []), *(i for group in detail.get("chests", []) for i in group)]
    by_id = {c.pk: c for c in Card.objects.filter(owner=p, pk__in=ids)}
    out = {k: v for k, v in detail.items() if k not in ("request", "cards", "chests", "batch")}
    if "cards" in detail:
        out["cards"] = [card_json(by_id[i]) for i in detail["cards"] if i in by_id]
    if "chests" in detail:
        out["chests"] = [[card_json(by_id[i]) for i in group if i in by_id] for group in detail["chests"]]
    return out
