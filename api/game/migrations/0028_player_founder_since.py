from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [("game", "0027_reindex_defenses")]

    operations = [migrations.AddField(model_name="player", name="founder_since",
                                      field=models.DateTimeField(blank=True, null=True))]
