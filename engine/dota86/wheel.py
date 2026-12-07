"""Roleta (SPEC-DOTA86-047): números, sorteio, janela de giros e pool da semana.

Giro é sempre grátis e igual para todos; nada aqui recebe moeda nem olha o plano do jogador. Quem chama informa a hora
local do jogo, cria as cartas, abre os baús e paga os Fragmentos. Chances são ponto de partida, sem calibração.
"""
from __future__ import annotations

import random
from datetime import date, datetime, timedelta

from . import economy as E
from . import rules as R
from .catalog import Catalog

SPINS_PER_WINDOW = 5
SPINS_CAP = 10                      # a janela atual mais uma guardada
WINDOW_HOURS = E.SINGLES_RESET_HOURS

# Chances por giro em centésimos de ponto percentual (somam 10.000).
WEIGHT_TOTAL = 10_000
PRIZES = {
    "fragments_10": 2500,
    "fragments_25": 2000,
    "fragments_50": 1500,
    "pack_pros": 500,
    "pack_heroes": 500,
    "pack_items": 500,
    "pack_position": 500,
    "weekly": 500,
    "chest_1": 500,
    "chest_2": 500,
    "vip": 500,
}
FRAGMENT_PRIZES = {"fragments_10": 10, "fragments_25": 25, "fragments_50": 50}
CHEST_PRIZES = {"chest_1": 1, "chest_2": 2}
PACK_PRIZES = {"pack_pros": "pros", "pack_heroes": "heroes", "pack_items": "items", "pack_position": "position"}  # um por tema

VIP_DAYS = E.VIP_MONTH_DAYS
VIP_COOLDOWN_DAYS = 90
DIAMOND_PRIZE = 3                   # no lugar do mês de Dotinha+, mesma chance e espera (PLAN-DOTA86-073 D2)

WEEKLY_POOL = (("pro", 2), ("hero", 2), ("team", 1), ("item", 1))
WEEKLY_RARITY_ODDS = {"rare": 0.85, "epic": 0.13, "legendary": 0.02}
WEEKLY_ITEM_RARITY = "rare"         # item forte continua raro (PLAN-DOTA86-024 §1.1)


def window_index(now: datetime) -> int:
    """Número da janela de 8 h em que cai `now` (hora local do jogo); cresce de 1 em 1 através dos dias."""
    return now.date().toordinal() * (24 // WINDOW_HOURS) + now.hour // WINDOW_HOURS


def accrue(spins: int, last_window: int | None, window: int) -> int:
    """Giros disponíveis na janela `window`, a partir do saldo gravado na janela `last_window` (None: nunca girou)."""
    if last_window is None:
        return SPINS_PER_WINDOW
    elapsed = window - last_window
    if elapsed <= 0:
        return spins
    return min(SPINS_CAP, spins + SPINS_PER_WINDOW * elapsed)


def vip_allowed(amador_closed: bool, last_won: date | None, today: date) -> bool:
    if not amador_closed:
        return False
    return last_won is None or (today - last_won).days >= VIP_COOLDOWN_DAYS


def weights(vip_ok: bool) -> dict[str, int]:
    """A tabela que vale para este jogador: é a mesma que a tela mostra."""
    table = dict(PRIZES)
    if not vip_ok:
        others = (*PACK_PRIZES, "weekly", *CHEST_PRIZES)
        share, remainder = divmod(table.pop("vip"), len(others))
        for index, prize in enumerate(others):
            table[prize] += share + (index < remainder)
    return table


def week_start(day: date) -> date:
    """A segunda-feira da semana de `day`."""
    return day - timedelta(days=day.weekday())


def weekly_pool(catalog: Catalog, day: date) -> list[tuple[str, str]]:
    """[(tipo, id)] do pool da semana de `day`: o mesmo para todos, de segunda a domingo."""
    rng = random.Random(f"dota86-wheel:{week_start(day).isoformat()}")
    ids = {
        "pro": sorted(catalog.pros),
        "hero": sorted(catalog.heroes),
        "team": sorted(catalog.teams),
        "item": sorted(i for i, item in catalog.items.items() if item.tier == "complete"),
    }
    return [(kind, card_id) for kind, n in WEEKLY_POOL for card_id in rng.sample(ids[kind], n)]


def weekly_card(pool: list[tuple[str, str]], rng: random.Random) -> tuple[str, str, str]:
    kind, card_id = rng.choice(pool)
    if kind == "item":
        return kind, card_id, WEEKLY_ITEM_RARITY
    return kind, card_id, rng.choices(list(WEEKLY_RARITY_ODDS), list(WEEKLY_RARITY_ODDS.values()))[0]


def spin(rng: random.Random, vip_ok: bool, pool: list[tuple[str, str]]) -> dict:
    """Um giro. `pool` é o da semana (automático ou trocado pelo admin).

    Devolve {"prize": id} mais o que o prêmio precisa: "fragments", "chests", "theme" e "position", "card" ou "days".
    """
    table = weights(vip_ok)
    prize = rng.choices(list(table), list(table.values()))[0]
    out: dict = {"prize": prize}
    if prize in FRAGMENT_PRIZES:
        out["fragments"] = FRAGMENT_PRIZES[prize]
    elif prize in CHEST_PRIZES:
        out["chests"] = CHEST_PRIZES[prize]
    elif prize in PACK_PRIZES:
        out["theme"] = PACK_PRIZES[prize]
        out["position"] = rng.choice(R.POSITIONS) if out["theme"] == "position" else None
    elif prize == "weekly":
        out["card"] = weekly_card(pool, rng)
    else:
        out["days"] = VIP_DAYS
    return out
