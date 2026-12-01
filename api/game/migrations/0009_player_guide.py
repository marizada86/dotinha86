from django.db import migrations, models


class Migration(migrations.Migration):
    """Estado mínimo do Guia (PLAN-DOTA86-010 Q3, SPEC-DOTA86-011 G2): tarefas vistas e convites dispensados."""
    dependencies = [("game", "0008_player_starter_chests_left")]

    operations = [
        migrations.AddField(model_name="player", name="guide", field=models.JSONField(blank=True, default=dict)),
    ]
