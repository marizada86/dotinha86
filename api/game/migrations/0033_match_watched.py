from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0032_notices")]

    operations = [
        migrations.AddField(
            model_name="match",
            name="watched",
            field=models.BooleanField(db_default=False, default=False),
        ),
    ]
