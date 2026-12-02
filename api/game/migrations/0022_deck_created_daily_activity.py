"""Métricas (D1 e D3): `Deck.created` e `DailyActivity`. Só aditiva e reversível; contas e cartas ficam como estão.

Os decks que já existem recebem `created = updated` (a data mais antiga que se sabe); os novos usam `timezone.now`."""
import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models
from django.db.models import F


def backfill_deck_created(apps, schema_editor):
    apps.get_model("game", "Deck").objects.filter(created__isnull=True).update(created=F("updated"))


class Migration(migrations.Migration):
    dependencies = [("game", "0021_player_patch_seen")]

    operations = [
        migrations.AddField("deck", "created", models.DateTimeField(blank=True, null=True)),
        migrations.RunPython(backfill_deck_created, migrations.RunPython.noop),
        migrations.AlterField("deck", "created",
                              models.DateTimeField(blank=True, default=django.utils.timezone.now, null=True)),
        migrations.CreateModel(
            name="DailyActivity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("day", models.DateField()),
                ("first_at", models.DateTimeField()),
                ("last_at", models.DateTimeField()),
                ("actions", models.PositiveIntegerField(default=0)),
                ("sessions", models.PositiveSmallIntegerField(default=1)),
                ("active_seconds", models.PositiveIntegerField(default=0)),
                ("player", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="activity",
                                             to="game.player")),
            ],
            options={
                "indexes": [models.Index(fields=["day"], name="game_dailya_day_83cf66_idx")],
                "constraints": [models.UniqueConstraint(fields=("player", "day"), name="unique_daily_activity")],
            },
        ),
    ]
