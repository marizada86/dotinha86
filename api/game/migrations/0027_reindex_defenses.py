from django.db import migrations


def reindex(apps, schema_editor):
    """Partida por lutas ligada (SPEC-DOTA86-031): o índice das defesas gravadas muda de escala."""
    from game.pvp import reindex_defenses
    from game.models import DefenseDeck
    if DefenseDeck.objects.exists() or apps.get_model("game", "Rating").objects.exists():
        reindex_defenses()


class Migration(migrations.Migration):

    dependencies = [("game", "0026_deck_slots_auto_repair")]

    operations = [migrations.RunPython(reindex, migrations.RunPython.noop)]
