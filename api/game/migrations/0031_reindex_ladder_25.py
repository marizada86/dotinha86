from django.db import migrations


def reindex(apps, schema_editor):
    """Bots da escada de 25 etapas calibrados (SPEC-DOTA86-040): o índice é medido contra eles, então o das defesas
    gravadas muda. Descarta também as listas de oponentes, que guardam o índice antigo."""
    from game.pvp import reindex_defenses
    from game.models import DefenseDeck
    if DefenseDeck.objects.exists() or apps.get_model("game", "Rating").objects.exists():
        reindex_defenses()


class Migration(migrations.Migration):

    dependencies = [("game", "0030_player_founder_reported")]

    operations = [migrations.RunPython(reindex, migrations.RunPython.noop)]
