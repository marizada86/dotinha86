"""Sorte acumulada (PLAN-DOTA86-019 B-002): dois contadores por conta; migração só aditiva, contas existentes começam em zero."""
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0016_card_locked")]

    operations = [
        migrations.AddField(
            model_name="player",
            name="pity_epic",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="player",
            name="pity_legendary",
            field=models.PositiveIntegerField(default=0),
        ),
    ]
