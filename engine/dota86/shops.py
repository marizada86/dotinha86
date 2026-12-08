"""Compra de uma fila, compartilhada entre as partidas e a previsão."""
from . import rules as R
from .builds import price


def next_purchase(catalog, item_id, held, sales):
    """Combate novo: o que acontece ao comprar `item_id` agora. `sales`: item comprado → itens vendidos para isso.

    Devolve (preço, substituídos, vendidos, ouro das vendas, cabe nos 6 espaços). Nada é alterado aqui."""
    cost, consumed = price(catalog, item_id, held)
    sold = tuple(x for x in sales.get(item_id, ()) if x in held and x not in consumed)
    value = sum(catalog.items[x].sell or 0 for x in sold)
    return cost, consumed, sold, value, len(held) - len(consumed) - len(sold) + 1 <= R.MAX_ITEMS


def buy_queue(catalog, queue, start, gold, ignored=(), held=None):
    """`ignored`: índices que ferem as regras de build (não são comprados nem contam como quebrados).
    `held`: itens no inventário, atualizado aqui; é o que faz a evolução cobrar só a diferença."""
    bought, skipped = [], []
    index = start
    while index < len(queue):
        item = queue[index]
        if index in ignored:
            index += 1
            continue
        cost, consumed = price(catalog, item.item_id, held or ())
        if item.durability <= 0:
            skipped.append(index)
        elif gold >= cost:
            gold -= cost
            bought.append(index)
            if held is not None:
                for base in consumed:
                    held.remove(base)
                held.append(item.item_id)
        else:
            break
        index += 1
    return gold, index, bought, skipped
