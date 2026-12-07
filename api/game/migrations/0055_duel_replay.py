# PLAN-DOTA86-062 Lote C: o duelo guarda o replay da partida para a janela de batalha.
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("game", "0054_sponsorship"),
    ]

    operations = [
        migrations.AddField(
            model_name="diamondduel",
            name="replay",
            field=models.JSONField(blank=True, default=dict),
        ),
    ]
