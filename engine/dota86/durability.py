"""Durabilidade e queima de cartas (SPEC-DOTA86-002 G8–G9; máximo por carta: PLAN-DOTA86-017)."""
from __future__ import annotations

from . import rules as R
from .model import ItemInstance, Lineup


def max_durability(inst: ItemInstance) -> int:
    return inst.max_durability


def mid_max(rarity: str) -> int:
    """Máximo fixo (meio da faixa): Forja, kit inicial, tutorial, bots."""
    return R.RARITY_DURABILITY[rarity]


def roll_max(rarity: str, rng, floor: int | None = None) -> int:
    """Sorteia o máximo na faixa da raridade (baixo/meio/alto com DURABILITY_ROLL_WEIGHTS).

    `floor` (fusão): o resultado nunca fica abaixo dele, limitado ao topo da faixa.
    """
    lo, hi = R.RARITY_DURABILITY_RANGE[rarity]
    values = list(range(lo, hi + 1))
    weights = list(R.DURABILITY_ROLL_WEIGHTS)
    assert len(weights) == len(values), "pesos e faixa precisam ter o mesmo tamanho"
    v = rng.choices(values, weights)[0]
    if floor is not None:
        v = max(v, min(floor, hi))
    return v


def consume_after_match(lineup: Lineup, bought: dict) -> None:
    """Toda partida gasta durabilidade, mas só dos itens comprados nela (iniciais e completos).

    `bought` vem de MatchResult.bought[lado]: posição → {"starting": [índices], "items": [índices]}.
    """
    for slot in lineup.slots:
        b = bought.get(slot.position, {})
        for lst in ("starting", "items"):
            queue = getattr(slot, lst)
            for idx in b.get(lst, []):
                inst = queue[idx]
                inst.durability = max(0, inst.durability - R.DURABILITY_PER_MATCH)


def burn_repair(target: ItemInstance, burned: ItemInstance) -> int:
    """Queima `burned`: ela doa a durabilidade que ainda tem a `target`, sem passar do máximo.

    Retorna quanto foi reparado. A carta queimada sai da coleção (responsabilidade de quem chama).
    """
    if target is burned:
        raise ValueError("uma carta não pode reparar a si mesma")
    cap = max_durability(target)
    new = min(cap, target.durability + burned.durability)
    repaired = new - target.durability
    target.durability = new
    burned.durability = 0
    return repaired
