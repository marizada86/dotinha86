from django.db import migrations, models


def keep_existing(apps, schema_editor):
    """Quem já tem decks mantém todos (as vagas começam no que já existe)."""
    Player = apps.get_model("game", "Player")
    for p in Player.objects.annotate(n=models.Count("decks")).filter(n__gt=0).iterator():
        Player.objects.filter(pk=p.pk).update(deck_slots=p.n, decks_saved=p.n)


class Migration(migrations.Migration):

    dependencies = [('game', '0025_player_perks')]

    operations = [
        migrations.AddField(model_name='player', name='deck_slots',
                            field=models.PositiveSmallIntegerField(blank=True, null=True)),
        migrations.AddField(model_name='player', name='decks_saved',
                            field=models.PositiveIntegerField(db_default=0, default=0)),
        migrations.AddField(model_name='player', name='auto_repair',
                            field=models.JSONField(blank=True, null=True)),
        migrations.RunPython(keep_existing, migrations.RunPython.noop),
    ]
