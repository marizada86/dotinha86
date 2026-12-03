"""Índice de força de um deck (SPEC-DOTA86-008, M2): base do matchmaking do PvP.

O deck joga contra os 25 bots do circuito PvE (fixos, poder crescente) com seeds fixas. O índice é a
soma das taxas de vitória por etapa (0–25): "vence, em média, X das 25 etapas". É determinístico (mesmo
deck → mesmo índice) e mede vitória real, não soma de PW (o poder efetivo prevê mal; SPEC-DOTA86-005 §7).
Sem desgaste: o índice mede o deck como salvo.
"""
from __future__ import annotations

import math

from . import economy as E
from . import pve
from . import rules as R
from .catalog import Catalog
from .match import play_match
from .model import Lineup

INDEX_SEEDS = 20            # partidas por etapa (400 no total; ~0,25 s no Python local)
INDEX_SEEDS_FIGHTS = 10     # partida por lutas: metade do custo, mesma previsão (LUTAS-r2)
INDEX_SEED_BASE = 8_600_000
LOGISTIC_SCALE = 2.2        # vitória esperada = 1 / (1 + exp(-(iA − iB) / escala)); partida por lutas (SPEC-DOTA86-040)

# Busca de oponente (SPEC-DOTA86-008 §10): faixa de índice que abre aos poucos; depois, bots do circuito.
BAND_START = 1.5
BAND_STEP = 0.5
BAND_MAX = 3.0
LIST_SIZE = 3
NEAREST_POOL = 6            # sorteia a lista entre os 6 mais próximos dentro da faixa

# Ranking (§3): pontuação tipo Elo; patentes por faixa (nomes provisórios).
RATING_START = 1000
RATING_K = 32
RANKS = ((0, "Arauto"), (900, "Guardião"), (1000, "Cruzado"), (1100, "Arconte"),
         (1200, "Lenda"), (1300, "Ancestral"), (1400, "Divino"), (1500, "Imortal"))


def stage_win_rates(catalog: Catalog, lineup: Lineup, seeds: int | None = None,
                    seed_base: int = INDEX_SEED_BASE) -> list[float]:
    """Taxa de vitória do deck contra cada etapa 1..25 (seeds fixas por etapa)."""
    if seeds is None:
        seeds = INDEX_SEEDS_FIGHTS if R.MATCH_ENGINE == "fights" else INDEX_SEEDS
    out = []
    for n in range(1, pve.STAGE_COUNT + 1):
        bot = pve.stage_bot(catalog, n)
        wins = sum(play_match(catalog, lineup, bot, seed=seed_base + 1000 * n + k).winner == "A"
                   for k in range(seeds))
        out.append(wins / seeds)
    return out


def strength_index(catalog: Catalog, lineup: Lineup, seeds: int | None = None,
                   seed_base: int = INDEX_SEED_BASE) -> float:
    return round(sum(stage_win_rates(catalog, lineup, seeds, seed_base)), 2)


def expected_win(index_a: float, index_b: float, scale: float = LOGISTIC_SCALE) -> float:
    """Vitória esperada de A contra B pela diferença de índice."""
    z = max(-60.0, min(60.0, (index_a - index_b) / scale))
    return 1.0 / (1.0 + math.exp(-z))


def find_opponents(my_index: float, candidates: list[tuple[object, float]], rng) -> dict:
    """Lista de até LIST_SIZE oponentes pelo índice de força.

    `candidates`: (id, índice) dos decks de defesa disponíveis (sem o do próprio jogador).
    Retorna {"opponents": [ids], "band": faixa usada, "bots": quantos bots completam a lista}.
    Oponentes humanos achados dentro de BAND_MAX contam para o ranking; bots, não.
    """
    band = BAND_START
    while True:
        inside = [(abs(idx - my_index), cid) for cid, idx in candidates if abs(idx - my_index) <= band]
        if len(inside) >= LIST_SIZE or band >= BAND_MAX:
            break
        band = min(BAND_MAX, band + BAND_STEP)
    nearest = [cid for _, cid in sorted(inside, key=lambda x: x[0])[:NEAREST_POOL]]
    chosen = nearest if len(nearest) <= LIST_SIZE else rng.sample(nearest, LIST_SIZE)
    return {"opponents": chosen, "band": band, "bots": LIST_SIZE - len(chosen)}


def rating_update(rating: float, my_index: float, opp_index: float, won: bool, k: float = RATING_K) -> float:
    """Nova pontuação depois de uma partida ranqueada (vitória esperada pela diferença de índice)."""
    return round(rating + k * ((1.0 if won else 0.0) - expected_win(my_index, opp_index)), 1)


def rank_name(rating: float) -> str:
    name = RANKS[0][1]
    for floor, label in RANKS:
        if rating >= floor:
            name = label
    return name

# --- MMR (SPEC-DOTA86-019, M5.1): ainda não usado pela API ----------------------------------------------

def mmr_update(mmr: int, opp_mmr: int, won: bool, calibrating: bool = False) -> int:
    """Novo MMR de quem desafiou (a defesa não muda). Passo limitado, dobrado na calibração, e nunca abaixo de zero."""
    expected = 1.0 / (1.0 + 10 ** ((opp_mmr - mmr) / E.MMR_SCALE))
    step = round(E.MMR_BASE * abs((1.0 if won else 0.0) - expected))
    step = max(E.MMR_MIN_STEP, min(E.MMR_MAX_STEP, step))
    if calibrating:
        step *= E.MMR_CALIBRATION_MULT
    return max(0, mmr + (step if won else -step))


def medal(mmr: int) -> tuple[str, int]:
    """(medalha, estrelas 1–5); Imortal não tem estrelas (0)."""
    floor, name, star = next(m for m in reversed(E.MMR_MEDALS) if mmr >= m[0])
    return name, min(E.MMR_STARS, 1 + (mmr - floor) // star) if star else 0


def draw_opponent(my_index: float, my_mmr: int, candidates: list[tuple[object, float, int]], rng,
                  mmr_range: int | None = None):
    """Oponente sorteado da Ranked (SPEC-DOTA86-019, dono, 2026-12-02). `candidates`: (id, índice, mmr).

    "Mesmo nível" = deck a até MMR_INDEX_BAND de índice **e** MMR a até MMR_MATCH_RANGE. Entre os que servem, sorteia um
    dos MMR_NEAREST_POOL de MMR mais próximo. Ninguém serve: None (quem chama usa um bot: ver `mmr_vs_bot`).
    """
    limit = E.MMR_MATCH_RANGE if mmr_range is None else mmr_range
    inside = [(abs(mmr - my_mmr), rng.random(), cid) for cid, idx, mmr in candidates
              if abs(idx - my_index) <= E.MMR_INDEX_BAND and abs(mmr - my_mmr) <= limit]
    if not inside:
        return None
    return rng.choice(sorted(inside, key=lambda x: x[:2])[:E.MMR_NEAREST_POOL])[2]


def mmr_vs_bot(mmr: int, won: bool) -> int:
    """Partida contra bot: passo fixo e pequeno, sem olhar a força nem a calibração; nunca abaixo de zero."""
    return max(0, mmr + (E.MMR_BOT_WIN if won else -E.MMR_BOT_LOSS))
