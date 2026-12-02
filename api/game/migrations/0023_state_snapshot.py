"""Métricas (D5): estado congelado por dia. Tabela nova, só aditiva e reversível."""
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0022_deck_created_daily_activity")]

    operations = [
        migrations.CreateModel(
            name="StateSnapshot",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("day", models.DateField(unique=True)),
                ("data", models.JSONField()),
                ("taken_at", models.DateTimeField(default=django.utils.timezone.now)),
            ],
        ),
    ]
