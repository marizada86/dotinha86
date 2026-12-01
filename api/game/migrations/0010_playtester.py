from django.db import migrations, models


class Migration(migrations.Migration):
    """Modo playtester, PT0 (PLAN-DOTA86-011, SPEC-DOTA86-012)."""
    dependencies = [("game", "0009_player_guide")]

    operations = [
        migrations.AddField(model_name="player", name="playtester", field=models.BooleanField(default=False)),
        migrations.AddField(model_name="player", name="playtester_checked",
                            field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="match", name="casual", field=models.BooleanField(default=False)),
        migrations.AddField(model_name="match", name="trace", field=models.JSONField(blank=True, default=list)),
    ]
