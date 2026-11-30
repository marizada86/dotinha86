"""Parâmetros de economia do Dota86 (PLAN-DOTA86-003). Balancear aqui; o M1 reaproveita.

Moedas: Pontos (loja de colecionáveis, vêm do combate) e Fragmentos (loja de combate, vêm de
desmontar cartas e de desempenho). Marizetes (dinheiro real) nunca compram Pontos nem Fragmentos.
Valores calibrados pelo simulador de economia (ECON-r1, 2026-11-30).
"""

# --- Pontos (loja de colecionáveis) --------------------------------------
POINTS_WIN = 30
POINTS_LOSS = 10                    # derrota rende ~1/3
DAILY_FULL_REWARD_MATCHES = 10      # depois disso, recompensa reduzida
AFTER_CAP_MULT = 0.25

CHEST_PRICE = 60                    # Pontos
CHEST_CARDS = 5
DAILY_CHESTS = {"free": 5, "subscriber": 5}        # limite de baús comprados por dia
# "Mais aberturas diárias" do assinante (PLAN-001 §6) = baús grátis por dia, sem Pontos.
DAILY_FREE_CHESTS = {"free": 1, "subscriber": 2}
STARTER_CHESTS = 3                  # baús iniciais gratuitos

# Carta avulsa (PLAN-003 §4.1): cópia Comum de uma carta escolhida, na loja de colecionáveis.
SINGLE_CARD_PRICE = 40              # Pontos
DAILY_SINGLE_CARDS = 4

CARD_TYPE_WEIGHTS = {               # o que sai em cada carta do baú
    "item_complete": 0.35,
    "item_initial": 0.25,
    "hero": 0.18,
    "pro": 0.17,
    "team": 0.05,
}
RARITY_ODDS = {"common": 0.70, "rare": 0.22, "epic": 0.07, "legendary": 0.01}

# --- Fragmentos (loja de combate) ---------------------------------------
FRAGMENTS_WIN = 4                   # desempenho: vitória
FRAGMENTS_THRONE_BONUS = 2          # desempenho: vitória por trono antes do late
DISMANTLE = {"common": 10, "rare": 30, "epic": 90, "legendary": 270}
FUSION_COPIES = 2                   # cópias iguais da mesma raridade para subir um degrau
FUSION_COST = {"rare": 10, "epic": 30, "legendary": 90}   # Fragmentos para fundir NESTA raridade
REPAIR_FRAGMENTS_PER_POINT = 5      # reparo por Fragmentos (a queima continua sendo a via barata)
