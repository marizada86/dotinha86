from django.db import migrations, models
from django.db.models import Q


def initialize_ledger_generation(apps, schema_editor):
    Ledger = apps.get_model("game", "Ledger")
    alias = schema_editor.connection.alias
    Ledger.objects.using(alias).filter(generation__isnull=True).update(generation=0)


class Migration(migrations.Migration):
    dependencies = [("game", "0042_player_career_progress")]

    operations = [
        migrations.AddField(
            model_name="player",
            name="progress_generation",
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name="ledger",
            name="generation",
            field=models.PositiveIntegerField(blank=True, default=None, null=True),
        ),
        migrations.AddField(
            model_name="ledger",
            name="operation_id",
            field=models.UUIDField(blank=True, editable=False, null=True),
        ),
        migrations.AddIndex(
            model_name="ledger",
            index=models.Index(fields=["player", "generation", "action"], name="ledger_player_gen_action"),
        ),
        migrations.AddConstraint(
            model_name="ledger",
            constraint=models.UniqueConstraint(condition=Q(operation_id__isnull=False), fields=("player", "operation_id"), name="ledger_player_operation_unique"),
        ),
        migrations.RunPython(initialize_ledger_generation, migrations.RunPython.noop),
    ]
