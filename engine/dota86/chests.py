"""Pacote inicial e baús temáticos (PLAN-DOTA86-012). Constantes em economy.py; aqui só o sorteio.

Tudo devolve [(tipo, id, raridade)] com tipo em pro | hero | team | item; quem chama cria as cartas.
"""
from __future__ import annotations

import random

from . import economy as E
from . import rules as R
from .catalog import Catalog
from .pve import _cheap_pools


def pools(catalog: Catalog) -> dict[str, list[str]]:
    """Os mesmos grupos de CARD_TYPE_WEIGHTS, em ordem estável."""
    return {
        "item_complete": sorted(i for i, it in catalog.items.items() if it.tier == "complete"),
        "item_initial": sorted(i for i, it in catalog.items.items() if it.tier == "initial"),
        "hero": sorted(catalog.heroes), "pro": sorted(catalog.pros), "team": sorted(catalog.teams),
    }


def _kind(key: str) -> str:
    return "item" if key.startswith("item") else key


def random_cards(catalog: Catalog, rng: random.Random, n: int) -> list[tuple[str, str, str]]:
    pl = pools(catalog)
    return [(_kind(key), rng.choice(pl[key]), rar) for key, rar in E.draw_chest_slots(rng, n)]


def starter_chest(catalog: Catalog, rng: random.Random, index: int) -> list[tuple[str, str, str]]:
    """Baú inicial nº `index` (0–4). Garantias em Comum (PLAN-001 §8.1) e o resto com as chances normais.

    0 Pros: um pro por posição · 1 Heróis: um herói apto a cada posição, sem repetir ·
    2 Itens iniciais: itens iniciais baratos · 3 Itens e time: itens completos de requisito Comum e 1 time ·
    4 Surpresa: tudo aleatório.
    """
    theme = E.STARTER_CHEST_THEMES[index]
    out: list[tuple[str, str, str]] = []
    if theme == "pros":
        for pos in R.POSITIONS:
            out.append(("pro", rng.choice(sorted(x.id for x in catalog.pros.values() if x.position == pos)), "common"))
    elif theme == "heroes":
        taken: set[str] = set()
        for pos in R.POSITIONS:
            h = rng.choice(sorted(h.id for h in catalog.heroes.values() if pos in h.positions and h.id not in taken))
            taken.add(h)
            out.append(("hero", h, "common"))
    elif theme == "initial_items":
        initial, _ = _cheap_pools(catalog)
        out += [("item", i, "common") for i in rng.choices(initial, k=E.STARTER_INITIAL_ITEMS)]
    elif theme == "items_team":
        _, complete = _cheap_pools(catalog)
        out += [("item", i, "common") for i in rng.sample(complete, E.STARTER_COMPLETE_ITEMS)]
        out.append(("team", rng.choice(sorted(catalog.teams)), "common"))
    return out + random_cards(catalog, rng, E.CHEST_CARDS - len(out))


def starter_chests(catalog: Catalog, rng: random.Random) -> list[list[tuple[str, str, str]]]:
    """Os 5 baús do pacote inicial, na ordem em que o jogador abre."""
    return [starter_chest(catalog, rng, i) for i in range(E.STARTER_CHESTS)]


def themed_pool(catalog: Catalog, theme: str, position: int | None = None) -> list[tuple[str, str]]:
    """Cartas que podem sair no baú temático. Posição só vale (e é obrigatória) no Baú de Posição."""
    if theme not in E.THEMED_CHESTS:
        raise ValueError(f"baú temático desconhecido: {theme}")
    if theme == "position":
        if position not in R.POSITIONS:
            raise ValueError("o Baú de Posição precisa de uma posição de 1 a 5")
        return ([("pro", p.id) for p in sorted(catalog.pros.values(), key=lambda x: x.id) if p.position == position]
                + [("hero", h.id) for h in sorted(catalog.heroes.values(), key=lambda x: x.id) if position in h.positions])
    if position is not None:
        raise ValueError("só o Baú de Posição aceita posição")
    pl = pools(catalog)
    return [(_kind(key), cid) for key in E.THEMED_CHESTS[theme]["types"] for cid in pl[key]]


def themed_chest(catalog: Catalog, rng: random.Random, theme: str,
                 position: int | None = None) -> list[tuple[str, str, str]]:
    """Baú temático: THEMED_CHEST_CARDS cartas do tema, raridade com as chances normais."""
    pool = themed_pool(catalog, theme, position)
    return [(*rng.choice(pool), E.draw_rarity(rng)) for _ in range(E.THEMED_CHEST_CARDS)]
