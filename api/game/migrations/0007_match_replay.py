from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0006_vip")]

    operations = [
        migrations.AddField(model_name="match", name="replay", field=models.JSONField(blank=True, default=dict)),
    ]
