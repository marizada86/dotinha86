"""Pacote inicial e baús temáticos (PLAN-DOTA86-012). Constantes em economy.py; aqui só o sorteio.

Tudo devolve [(tipo, id, raridade)] com tipo em pro | hero | team | item; quem chama cria as cartas.
"""
from __future__ import annotations

import random

from . import economy as E
from . import rules as R
from .catalog import Catalog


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


def draw_chest_bonus(pool: dict[str, list[str]], rng: random.Random, rate: float | None = None) -> tuple[str, str, str] | None:
    """Uma rolagem por baú elegível, com as chances de raridade condicionadas a Rara ou melhor."""
    rate = E.CHEST_BONUS_RATE if rate is None else rate
    if rng.random() >= rate:
        return None
    kind = E.draw_non_item_kind(rng)
    card_id = rng.choice(pool[kind])
    odds = E.rarity_odds(kind)
    weighted = {rarity: chance for rarity, chance in odds.items() if rarity != "common"}
    return kind, card_id, rng.choices(list(weighted), list(weighted.values()))[0]


def _fill_distinct(catalog: Catalog, rng: random.Random, out: list, owned: list, distinct: dict, floor: dict) -> None:
    """Troca, no baú `out`, itens, repetidas ou sobras por pro/herói Comum até `distinct` cartas diferentes."""
    from .collector import _hero_matching

    def kept(cards):
        """O que a troca não pode diminuir: posições do piso e cartas diferentes até o mínimo."""
        pros = {catalog.pros[c[1]].position for c in cards if c[0] == "pro"}
        heroes = _hero_matching(catalog, {c[1] for c in cards if c[0] == "hero"})
        return (min(len(pros), floor.get("pro", 0)), min(len(heroes), floor.get("hero", 0)),
                *(min(len({c[1] for c in cards if c[0] == k}), distinct.get(k, 0)) for k in ("pro", "hero")))

    for kind, pool in (("pro", catalog.pros), ("hero", catalog.heroes)):
        while True:
            cards = owned + out
            held = {c[1] for c in cards if c[0] == kind}
            if len(held) >= distinct.get(kind, 0):
                break
            slots = [n for n, c in enumerate(out) if c[0] not in ("pro", "hero")] or [
                n for n in range(len(out)) if kept(owned + out[:n] + out[n + 1:]) == kept(cards)]
            if not slots:
                break
            out[rng.choice(slots)] = (kind, rng.choice(sorted(x for x in pool if x not in held)), "common")


def starter_chest(catalog: Catalog, rng: random.Random, index: int, owned=(),
                  floor: dict | None = None, distinct: dict | None = None) -> list[tuple[str, str, str]]:
    """Baú inicial nº `index` (0–4): CHEST_CARDS cartas aleatórias com as chances normais (PLAN-DOTA86-013 D1).

    Piso invisível no último baú: se a coleção (`owned`, cartas (tipo, id, ...) já do jogador) mais este baú não
    tem pros de `floor["pro"]` posições diferentes e heróis aptos (sem repetir) a `floor["hero"]` posições,
    cartas que não são pro nem herói, ou cartas redundantes, viram pro/herói Comum de uma posição que falta.
    Depois, do mesmo jeito, completa `distinct` pros e heróis diferentes (em qualquer posição); o penúltimo baú
    garante antes `distinct` menos 2.
    """
    from .collector import _hero_matching
    out = random_cards(catalog, rng, E.CHEST_CARDS)
    out = [(k, cid, E.clamp_starter_item(k, rar)) for k, cid, rar in out]      # teto de raridade dos itens do pacote inicial
    floor = E.STARTER_FLOOR if floor is None else floor
    distinct = E.STARTER_DISTINCT if distinct is None else distinct
    owned = list(owned)
    if index != E.STARTER_CHESTS - 1:
        if index == E.STARTER_CHESTS - 2:     # metade do mínimo já aqui: o último pode vir sem carta para trocar
            _fill_distinct(catalog, rng, out, owned, {k: v - 2 for k, v in distinct.items()}, floor)
        return out

    def coverage(cards):
        pros = {catalog.pros[c[1]].position for c in cards if c[0] == "pro"}
        heroes = _hero_matching(catalog, {c[1] for c in cards if c[0] == "hero"})
        return pros, heroes

    def spare(pros, heroes):
        slots = [n for n, c in enumerate(out) if c[0] not in ("pro", "hero")]
        if slots:
            return slots
        for n in range(len(out)):
            remaining_pros, remaining_heroes = coverage(owned + out[:n] + out[n + 1:])
            if remaining_pros == pros and len(remaining_heroes) == len(heroes):
                slots.append(n)
        return slots

    while True:
        covered, matched = coverage(owned + out)
        if len(covered) >= floor.get("pro", 0):
            break
        slots = spare(covered, matched)
        if not slots:
            break
        pos = rng.choice([p for p in R.POSITIONS if p not in covered])
        out[rng.choice(slots)] = ("pro", rng.choice(sorted(x.id for x in catalog.pros.values() if x.position == pos)), "common")
    while True:
        cards = owned + out
        covered, matched = coverage(cards)
        if len(matched) >= floor.get("hero", 0):
            break
        slots = spare(covered, matched)
        if not slots:
            break
        held = {c[1] for c in cards if c[0] == "hero"}
        pos = rng.choice([p for p in R.POSITIONS if p not in matched])
        out[rng.choice(slots)] = ("hero", rng.choice(sorted(h.id for h in catalog.heroes.values()
                                                              if pos in h.positions and h.id not in held)), "common")

    _fill_distinct(catalog, rng, out, owned, distinct, floor)
    return out


def starter_chests(catalog: Catalog, rng: random.Random, floor: dict | None = None) -> list[list[tuple[str, str, str]]]:
    """Os 5 baús do pacote inicial, na ordem em que o jogador abre (conta nova, sem outras cartas)."""
    boxes: list[list[tuple[str, str, str]]] = []
    for i in range(E.STARTER_CHESTS):
        boxes.append(starter_chest(catalog, rng, i, [c for b in boxes for c in b], floor))
    return boxes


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
    cards = []
    for _ in range(E.THEMED_CHEST_CARDS):
        kind, cid = rng.choice(pool)
        cards.append((kind, cid, E.draw_rarity(rng, kind)))                    # itens usam a tabela de itens
    return cards
