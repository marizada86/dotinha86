"""Compra de uma fila, compartilhada entre as partidas e a previsão."""
from .builds import price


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
