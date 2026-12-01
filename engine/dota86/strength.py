"""Índice de força de um deck (SPEC-DOTA86-008, M2): base do matchmaking do PvP.

O deck joga contra os 20 bots do circuito PvE (fixos, poder crescente) com seeds fixas. O índice é a
soma das taxas de vitória por etapa (0–20): "vence, em média, X das 20 etapas". É determinístico (mesmo
deck → mesmo índice) e mede vitória real, não soma de PW (o poder efetivo prevê mal; SPEC-DOTA86-005 §7).
Sem desgaste: o índice mede o deck como salvo.
"""
from __future__ import annotations

import math

from . import pve
from .catalog import Catalog
from .match import play_match
from .model import Lineup

INDEX_SEEDS = 20            # partidas por etapa (400 no total; ~0,25 s no Python local)
INDEX_SEED_BASE = 8_600_000
LOGISTIC_SCALE = 1.0        # vitória esperada = 1 / (1 + exp(-(iA − iB) / escala)); ajustada pelo pvp_sim


def stage_win_rates(catalog: Catalog, lineup: Lineup, seeds: int = INDEX_SEEDS,
                    seed_base: int = INDEX_SEED_BASE) -> list[float]:
    """Taxa de vitória do deck contra cada etapa 1..20 (seeds fixas por etapa)."""
    out = []
    for n in range(1, pve.STAGE_COUNT + 1):
        bot = pve.stage_bot(catalog, n)
        wins = sum(play_match(catalog, lineup, bot, seed=seed_base + 1000 * n + k).winner == "A"
                   for k in range(seeds))
        out.append(wins / seeds)
    return out


def strength_index(catalog: Catalog, lineup: Lineup, seeds: int = INDEX_SEEDS,
                   seed_base: int = INDEX_SEED_BASE) -> float:
    return round(sum(stage_win_rates(catalog, lineup, seeds, seed_base)), 2)


def expected_win(index_a: float, index_b: float, scale: float = LOGISTIC_SCALE) -> float:
    """Vitória esperada de A contra B pela diferença de índice."""
    z = max(-60.0, min(60.0, (index_a - index_b) / scale))
    return 1.0 / (1.0 + math.exp(-z))
