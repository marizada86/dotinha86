from django.db import migrations, models


class Migration(migrations.Migration):
    """Pacote inicial de baús para abrir (PLAN-DOTA86-012). Contas antigas ficam com 0 (D2)."""
    dependencies = [("game", "0007_match_replay")]

    operations = [
        migrations.AddField(model_name="player", name="starter_chests_left",
                            field=models.PositiveSmallIntegerField(default=0)),
    ]
