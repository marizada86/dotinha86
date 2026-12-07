from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("game", "0046_accountrolechange")]

    operations = [
        migrations.AddField(
            model_name="player",
            name="favorite_items",
            field=models.JSONField(blank=True, db_default=[], default=list),
        ),
    ]
