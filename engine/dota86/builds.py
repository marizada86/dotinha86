"""Regras de build do combate novo (SPEC-DOTA86-075-A). Só valem com `catalog.combat_v2`.

A build de um herói é a sequência de compra: Início, depois Mid, depois Late. Um item que fere uma regra é
ignorado (não é comprado, não conta e não gasta durabilidade); os demais seguem valendo.
"""
from __future__ import annotations

from . import rules as R

NOT_ROLE = "fora da função"
REPEATED = "item repetido"
SECOND_BOOT = "segunda bota"
SECOND_BLINK = "segunda Blink"


def problems(catalog, position: int, item_ids) -> list[str | None]:
    """Para cada item da sequência, o motivo de ele não valer (None = vale). O primeiro a chegar fica."""
    if not catalog.combat_v2:
        return [None] * len(item_ids)
    out, kept = [], set()
    for item_id in item_ids:
        reason = None
        if position not in catalog.items[item_id].positions:
            reason = NOT_ROLE
        elif item_id in kept:
            reason = REPEATED
        elif item_id in R.BOOT_UPGRADES and kept & R.BOOT_UPGRADES:
            reason = SECOND_BOOT
        elif item_id == R.BASIC_BOOT and kept & R.BOOT_UPGRADES:
            reason = SECOND_BOOT
        elif item_id in R.BLINK_UPGRADES and kept & R.BLINK_UPGRADES:
            reason = SECOND_BLINK
        elif item_id == R.BASIC_BLINK and kept & R.BLINK_UPGRADES:
            reason = SECOND_BLINK
        out.append(reason)
        if reason is None:
            kept.add(item_id)
    return out


def slot_problems(catalog, slot) -> dict[str, dict[int, str]]:
    """Os itens do slot que ferem as regras: fila → {índice: motivo}."""
    entries = [(queue, i, inst.item_id) for queue in R.BUILD_LISTS for i, inst in enumerate(getattr(slot, queue))]
    out = {queue: {} for queue in R.BUILD_LISTS}
    for (queue, i, _), reason in zip(entries, problems(catalog, slot.position, [e[2] for e in entries])):
        if reason:
            out[queue][i] = reason
    return out


NOT_SELLABLE = "só itens iniciais podem ser vendidos"
NOT_IN_BUILD = "o item não está na build"
SELL_BEFORE_BUY = "a venda vem antes da compra do item"
SOLD_TWICE = "o item já foi vendido"
SOLD_REPLACED = "a evolução já tomou o lugar do item"
SOLD_EXPIRED = "o consumível já acabou aos 12 min"


def sale_problems(catalog, slot) -> list[str | None]:
    """Para cada venda marcada no slot, o motivo de ela não valer (None = vale)."""
    if not catalog.combat_v2:
        return [None] * len(slot.sales)
    ignored = slot_problems(catalog, slot)
    order = [(queue, inst.item_id) for queue in R.BUILD_LISTS for i, inst in enumerate(getattr(slot, queue))
             if i not in ignored[queue]]
    at = {item: n for n, (_, item) in enumerate(order)}
    out, gone = [], set()
    for sold, target in slot.sales:
        reason = None
        if sold not in at or target not in at:
            reason = NOT_IN_BUILD
        elif catalog.items[sold].tier != "initial":
            reason = NOT_SELLABLE
        elif at[sold] >= at[target]:
            reason = SELL_BEFORE_BUY
        elif sold in gone:
            reason = SOLD_TWICE
        elif any(sold in R.UPGRADES.get(item, ()) for _, item in order[at[sold] + 1:at[target] + 1]):
            reason = SOLD_REPLACED
        elif sold in R.CONSUMABLES and order[at[sold]][0] == "starting" and order[at[target]][0] != "starting":
            reason = SOLD_EXPIRED
        out.append(reason)
        if reason is None:
            gone.add(sold)
    return out


def room_sales(catalog, slot) -> list[tuple[str, str]]:
    """As vendas que fazem a build caber nos 6 espaços (montador e bots): antes de cada compra sem espaço, sai o
    inicial mais barato, e a bota só quando não há outro."""
    if not catalog.combat_v2:
        return []
    boots = R.BOOT_UPGRADES | {R.BASIC_BOOT}
    ignored = slot_problems(catalog, slot)
    held, sales = [], []
    for queue in R.BUILD_LISTS:
        if queue != R.BUILD_LISTS[0]:
            held = [x for x in held if x not in R.CONSUMABLES]
        for index, inst in enumerate(getattr(slot, queue)):
            if index in ignored[queue] or inst.durability <= 0:
                continue
            for base in price(catalog, inst.item_id, held)[1]:
                held.remove(base)
            if len(held) >= R.MAX_ITEMS:
                spare = [x for x in held if catalog.items[x].tier == "initial"]
                if not spare:
                    return sales
                out = min(spare, key=lambda x: (x in boots, catalog.items[x].cost, x))
                held.remove(out)
                sales.append((out, inst.item_id))
            held.append(inst.item_id)
    return sales


def sales_by_target(catalog, slot) -> dict[str, tuple[str, ...]]:
    """As vendas que valem: item comprado → itens vendidos junto da compra."""
    out: dict[str, list[str]] = {}
    for (sold, target), why in zip(slot.sales, sale_problems(catalog, slot)):
        if why is None:
            out.setdefault(target, []).append(sold)
    return {k: tuple(v) for k, v in out.items()}


def price(catalog, item_id: str, held=()) -> tuple[int, tuple[str, ...]]:
    """Quanto custa agora e quais itens o novo substitui: a evolução cobra só a diferença (D3)."""
    cost = catalog.items[item_id].cost
    if not catalog.combat_v2:
        return cost, ()
    consumed = tuple(base for base in R.UPGRADES.get(item_id, ()) if base in held)
    return max(0, cost - sum(catalog.items[base].cost for base in consumed)), consumed


def replaced(instances) -> set[int]:
    """`id()` das cartas que saíram do inventário porque uma evolução posterior as substituiu."""
    held: dict[str, object] = {}
    gone: set[int] = set()
    for inst in instances:
        if inst.durability <= 0:
            continue                      # quebrado não é comprado: não substitui nada
        for base in R.UPGRADES.get(inst.item_id, ()):
            if base in held:
                gone.add(id(held.pop(base)))
        held[inst.item_id] = inst
    return gone


def compatible(catalog, position: int, chosen, candidate: str) -> bool:
    """Serve ao montador e aos bots: o candidato vale junto dos já escolhidos e não é par de evolução deles."""
    if not catalog.combat_v2:
        return True
    if any(candidate in R.UPGRADES.get(x, ()) or x in R.UPGRADES.get(candidate, ()) for x in chosen):
        return False
    items = sorted([*chosen, candidate], key=lambda i: (catalog.items[i].tier != "initial", catalog.items[i].cost, i))
    return not any(problems(catalog, position, items))
