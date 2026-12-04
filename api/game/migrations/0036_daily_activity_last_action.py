from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0035_notice_link")]

    operations = [
        migrations.AddField(model_name="dailyactivity", name="last_action_at",
                            field=models.DateTimeField(blank=True, null=True)),
    ]
