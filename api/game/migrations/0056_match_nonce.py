# PLAN-DOTA86-062 Lote D: chave de idempotência do POST de partida.
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("game", "0055_duel_replay"),
    ]

    operations = [
        migrations.AddField(
            model_name="match",
            name="nonce",
            field=models.CharField(blank=True, db_default="", default="", max_length=40),
        ),
        migrations.AddConstraint(
            model_name="match",
            constraint=models.UniqueConstraint(condition=models.Q(("nonce", ""), _negated=True), fields=("owner", "nonce"), name="unique_match_nonce"),
        ),
    ]
