import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """PvP assíncrono, M2.2 (SPEC-DOTA86-008 §12): deck de defesa congelado e ranking."""
    dependencies = [("game", "0010_playtester")]

    operations = [
        migrations.CreateModel(
            name="DefenseDeck",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("snapshot", models.JSONField()),
                ("snapshot_hash", models.CharField(max_length=64)),
                ("index", models.FloatField()),
                ("updated", models.DateTimeField(auto_now=True)),
                ("last_challenged", models.DateTimeField(blank=True, null=True)),
                ("deck", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                                           related_name="+", to="game.deck")),
                ("player", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="defense",
                                                to="game.player")),
            ],
        ),
        migrations.CreateModel(
            name="Rating",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("rating", models.FloatField(default=1000.0)),
                ("wins", models.PositiveIntegerField(default=0)),
                ("losses", models.PositiveIntegerField(default=0)),
                ("defense_wins", models.PositiveIntegerField(default=0)),
                ("defense_losses", models.PositiveIntegerField(default=0)),
                ("defense_paid_today", models.PositiveSmallIntegerField(default=0)),
                ("day", models.DateField(blank=True, null=True)),
                ("offer", models.JSONField(blank=True, default=dict)),
                ("offer_at", models.DateTimeField(blank=True, null=True)),
                ("player", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="rating",
                                                to="game.player")),
            ],
        ),
    ]
