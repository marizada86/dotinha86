"""Último patch visto pelo jogador (PLAN-DOTA86-024 F0): uma coluna nova; migração só aditiva."""
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0020_player_nick")]

    operations = [
        migrations.AddField("player", "patch_seen", models.CharField(blank=True, default="", max_length=32)),
    ]
