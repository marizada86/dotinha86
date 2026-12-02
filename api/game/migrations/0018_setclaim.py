"""Prêmio único das coleções completas (PLAN-DOTA86-019 B-003): tabela nova, migração só aditiva."""
import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0017_player_pity")]

    operations = [
        migrations.CreateModel(
            name="SetClaim",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("set_id", models.CharField(max_length=40)),
                ("size", models.PositiveSmallIntegerField()),
                ("points", models.PositiveIntegerField(default=0)),
                ("fragments", models.PositiveIntegerField(default=0)),
                ("claimed", models.DateTimeField(auto_now_add=True)),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="set_claims",
                                             to="game.player")),
            ],
        ),
        migrations.AddConstraint(
            model_name="setclaim",
            constraint=models.UniqueConstraint(fields=("player", "set_id"), name="unique_set_claim"),
        ),
    ]
