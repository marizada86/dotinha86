"""Trava de segurança por carta (PLAN-DOTA86-019 S-003): migração só aditiva; toda carta existente nasce destravada."""
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0015_card_durability_max")]

    operations = [
        migrations.AddField(
            model_name="card",
            name="locked",
            field=models.BooleanField(default=False),
        ),
    ]
