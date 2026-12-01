"""Durabilidade máxima por carta (PLAN-DOTA86-017). Cartas antigas ficam com o valor fixo de antes (Q5)."""
from django.db import migrations, models

# Valor antigo por raridade = meio da faixa nova. Copiado aqui de propósito: a migração não pode mudar se rules.py mudar.
OLD_MAX = {"common": 3, "rare": 4, "epic": 5, "legendary": 6}


def backfill(apps, schema_editor):
    Card = apps.get_model("game", "Card")
    for rarity, mx in OLD_MAX.items():
        Card.objects.filter(kind="item", rarity=rarity).update(durability_max=mx)


class Migration(migrations.Migration):
    dependencies = [("game", "0014_playtestbatch")]

    operations = [
        migrations.AddField(
            model_name="card",
            name="durability_max",
            field=models.PositiveSmallIntegerField(blank=True, null=True),
        ),
        migrations.RunPython(backfill, migrations.RunPython.noop),
    ]
