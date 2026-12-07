"""Patrocínio (PLAN-DOTA86-064, B-001): renda passiva das cartas de time e de pro-player.

Cada carta de time ou pro que a conta tem (cópias repetidas também rendem) soma à taxa diária da conta; a taxa passa por faixas
decrescentes e é paga em 4 janelas por dia, resgatadas à mão, com UMA janela atrasada guardada. Só Pontos: nada aqui toca
Fragmentos, Diamantes ou Marizetes. Valores provisórios, sem calibração (decisão do dono).

Tudo é inteiro, em centésimos de Ponto (cP). A API informa as cartas e a hora local do jogo, grava o estado devolvido e faz o
lançamento no Ledger. Este módulo não conhece banco, relógio nem o plano do jogador (Dotinha+ é igual ao gratuito).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Iterable

CP = 100                                    # centésimos de Ponto por Ponto

# Taxa por carta, em cP por dia (~1,6% do valor de desmontar no pro: 10/30/90/270). Time = 2× pro.
PRO_RATE = {"common": 16, "rare": 50, "epic": 140, "legendary": 430}
TEAM_FACTOR = 2
RATES = {"pro": PRO_RATE, "team": {r: v * TEAM_FACTOR for r, v in PRO_RATE.items()}}

# Faixas decrescentes ("imposto de renda"), como no cartinha, com régua fixa (sem mediana de jogadores).
RULER = 20 * CP                             # 20 Pontos por dia
BAND_EDGES_X100 = (50, 75, 100, 125, 150, 200, 250, 300, 400, 500)     # limites, em % da régua
BAND_PERCENT = (100, 90, 80, 60, 50, 40, 30, 20, 8, 4, 2)               # quanto rende cada ponto dentro de cada faixa
BAND_EDGES = tuple(RULER * e // 100 for e in BAND_EDGES_X100)

# Janelas do dia (hora local do jogo) e quantas esperam resgate: a atual mais uma guardada.
WINDOW_STARTS = (0, 8, 14, 20)
WINDOWS_PER_DAY = len(WINDOW_STARTS)
MAX_PENDING = 2


def card_rate(kind: str, rarity: str) -> int:
    """cP por dia de uma carta; 0 para o que não é time nem pro (herói, item) ou raridade desconhecida."""
    return RATES.get(kind, {}).get(rarity, 0)


def account_rate(cards: Iterable[tuple[str, str]]) -> int:
    """Taxa bruta da conta, em cP por dia. `cards`: (tipo, raridade) de TODAS as cartas; cada cópia soma."""
    return sum(card_rate(kind, rarity) for kind, rarity in cards)


def daily_income(rate: int) -> int:
    """cP por dia que a taxa bruta `rate` paga depois das faixas. Cada faixa vale só para a parte que cai nela."""
    total, low = 0, 0
    for edge, percent in zip((*BAND_EDGES, None), BAND_PERCENT):
        part = (rate if edge is None else min(rate, edge)) - low
        if part <= 0:
            break
        total += part * percent
        low = edge
    return total // 100


def window_index(now: datetime) -> int:
    """Número da janela em que cai `now` (hora local do jogo); cresce de 1 em 1 através dos dias."""
    slot = sum(1 for start in WINDOW_STARTS if now.hour >= start) - 1
    return now.date().toordinal() * WINDOWS_PER_DAY + slot


def window_start_hour(index: int) -> int:
    return WINDOW_STARTS[index % WINDOWS_PER_DAY]


def pending_windows(last_window: int | None, window: int) -> int:
    """Janelas que um resgate agora pagaria. Quem nunca resgatou tem a janela atual; depois, as que caíram desde o último
    resgate, no máximo `MAX_PENDING` (a atual mais uma guardada: o resto se perde)."""
    if last_window is None:
        return 1
    return max(0, min(MAX_PENDING, window - last_window))


@dataclass(frozen=True)
class State:
    """O que a API grava por conta."""
    window: int                             # janela do último resgate
    rate: int                               # taxa bruta (cP/dia) naquele resgate
    carry: int = 0                          # resto, em quartos de cP (0..399): cada janela paga 1/4 da renda do dia


@dataclass(frozen=True)
class Claim:
    points: int                             # Pontos inteiros a creditar
    windows: int                            # janelas pagas
    rate: int                               # taxa bruta que valeu (a menor entre o resgate anterior e o atual)
    daily: int                              # cP por dia que essa taxa paga
    state: State                            # estado novo (igual ao anterior se não houve janela)


def claim(state: State | None, rate_now: int, window: int) -> Claim:
    """Resgate na janela `window` com a taxa bruta `rate_now`. Puro: não grava nada.

    Anti-exploit (D5): vale a MENOR taxa entre o último resgate e o atual. Carta comprada, forjada ou fundida antes do resgate
    só conta no seguinte; carta vendida já reduz este. Na 1ª vez não há resgate anterior, então vale a taxa atual."""
    last_window = state.window if state else None
    n = pending_windows(last_window, window)
    rate = rate_now if state is None else min(state.rate, rate_now)
    if n == 0:
        return Claim(0, 0, rate, daily_income(rate), state)
    daily = daily_income(rate)
    quarters = daily * n + (state.carry if state else 0)
    points, carry = divmod(quarters, WINDOWS_PER_DAY * CP)
    return Claim(points, n, rate, daily, State(window, rate_now, carry))
