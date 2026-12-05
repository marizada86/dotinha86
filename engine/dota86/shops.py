"""Compra de uma fila, compartilhada entre as partidas e a previsão."""


def buy_queue(catalog, queue, start, gold):
    bought, skipped = [], []
    index = start
    while index < len(queue):
        item = queue[index]
        cost = catalog.items[item.item_id].cost
        if item.durability <= 0:
            skipped.append(index)
        elif gold >= cost:
            gold -= cost
            bought.append(index)
        else:
            break
        index += 1
    return gold, index, bought, skipped
