import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Sandbox de decks do playtester, PT2 (PLAN-DOTA86-011 §2, SPEC-DOTA86-012)."""
    dependencies = [("game", "0011_pvp")]

    operations = [
        migrations.CreateModel(
            name="SandboxDeck",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=60)),
                ("deck", models.JSONField()),
                ("updated", models.DateTimeField(auto_now=True)),
                ("owner", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="sandbox_decks",
                                            to="game.player")),
            ],
        ),
    ]
