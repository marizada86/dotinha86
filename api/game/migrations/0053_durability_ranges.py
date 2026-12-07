# Novas faixas de durabilidade dos itens (comum 2-6, rara 5-8, épica 7-10, lendária 9-12).
from django.db import migrations

# Copiado de propósito: a migração não pode mudar se rules.py mudar.
OLD = {"common": (2, 4), "rare": (3, 5), "epic": (4, 6), "legendary": (5, 7)}
NEW = {"common": (2, 6), "rare": (5, 8), "epic": (7, 10), "legendary": (9, 12)}


def _map_max(rarity, old_max):
    """Mantém a posição sorteada na faixa: piso→piso, topo→topo, meio→meio (arredonda para cima)."""
    olo, ohi = OLD[rarity]
    nlo, nhi = NEW[rarity]
    pos = (min(max(old_max, olo), ohi) - olo) / (ohi - olo)
    return int(nlo + pos * (nhi - nlo) + 0.5)


def widen(apps, schema_editor):
    """Cada carta ganha o máximo equivalente na faixa nova e mantém o mesmo desgaste (pontos perdidos).
    Item quebrado (0) continua quebrado."""
    Card = apps.get_model("game", "Card")
    for card in Card.objects.filter(kind="item").exclude(durability_max=None):
        old_max = card.durability_max
        new_max = _map_max(card.rarity, old_max)
        wear = max(0, old_max - card.durability)
        card.durability = 0 if card.durability == 0 else max(1, new_max - wear)
        card.durability_max = new_max
        card.save(update_fields=["durability", "durability_max"])


class Migration(migrations.Migration):
    dependencies = [("game", "0052_broken_items")]
    operations = [migrations.RunPython(widen, migrations.RunPython.noop)]
