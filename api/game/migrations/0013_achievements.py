import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Conquistas e títulos, K1 (PLAN-DOTA86-013 D8–D11). Contas antigas ganham as conquistas na 1ª leitura
    (game.achievements.evaluate, chamado em /api/me), sem RunPython preso ao código de hoje (D3)."""
    dependencies = [("game", "0012_sandboxdeck")]

    operations = [
        migrations.AddField(model_name="player", name="title",
                            field=models.CharField(blank=True, default="", max_length=40)),
        migrations.CreateModel(
            name="Achievement",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("achievement_id", models.CharField(max_length=40)),
                ("unlocked_at", models.DateTimeField(auto_now_add=True)),
                ("seen", models.BooleanField(default=False)),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,
                                             related_name="achievements", to="game.player")),
            ],
            options={"constraints": [models.UniqueConstraint(fields=("player", "achievement_id"),
                                                             name="unique_achievement")]},
        ),
    ]
