# PLAN-DOTA86-063 Lote A: item quebrado não se equipa e some em 24 h se não for consertado.
from django.db import migrations, models
from django.utils import timezone


def start_clock(apps, schema_editor):
    """Itens já quebrados saem dos decks e ganham 24 h a partir daqui (D1): ninguém perde item por uma regra nova."""
    Card, Deck = apps.get_model("game", "Card"), apps.get_model("game", "Deck")
    broken = list(Card.objects.filter(kind="item", durability=0).values_list("pk", flat=True))
    if not broken:
        return
    Card.objects.filter(pk__in=broken).update(broken_at=timezone.now())
    gone = set(broken)
    for deck in Deck.objects.all():
        changed = False
        for slot in deck.slots:
            for queue in ("starting", "mid_items", "items"):
                kept = [pk for pk in slot.get(queue, []) if pk not in gone]
                if len(kept) != len(slot.get(queue, [])):
                    slot[queue], changed = kept, True
        if changed:
            deck.save(update_fields=["slots"])


class Migration(migrations.Migration):

    dependencies = [
        ("game", "0051_diamond_duel"),
    ]

    operations = [
        migrations.AddField(
            model_name="card",
            name="broken_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(start_clock, migrations.RunPython.noop),
    ]
