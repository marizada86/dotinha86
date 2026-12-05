from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0044_alter_card_card_id")]

    operations = [
        migrations.CreateModel(
            name="PilotOperation",
            fields=[
                ("task", models.CharField(max_length=24, primary_key=True, serialize=False)),
                ("last_attempt", models.DateTimeField(blank=True, null=True)),
                ("last_success", models.DateTimeField(blank=True, null=True)),
                ("last_failure", models.DateTimeField(blank=True, null=True)),
                ("result", models.JSONField(blank=True, default=dict)),
            ],
        ),
    ]
