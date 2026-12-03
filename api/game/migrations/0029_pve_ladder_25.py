"""Escada de 25 etapas (SPEC-DOTA86-033, E4): quem passou do Amador soma as 5 etapas da Qualificatória Aberta,
sem prêmio retroativo. Partidas antigas guardam o número de etapa da escada de 20."""
from django.db import migrations
from django.db.models import F


def forward(apps, schema_editor):
    apps.get_model("game", "Player").objects.filter(pve_cleared__gt=5).update(pve_cleared=F("pve_cleared") + 5)


def backward(apps, schema_editor):
    Player = apps.get_model("game", "Player")
    # esta ordem importa: ao contrário, quem volta de 11–15 para 6–10 cairia para 5
    Player.objects.filter(pve_cleared__gt=5, pve_cleared__lte=10).update(pve_cleared=5)
    Player.objects.filter(pve_cleared__gt=10).update(pve_cleared=F("pve_cleared") - 5)


class Migration(migrations.Migration):
    dependencies = [("game", "0028_player_founder_since")]
    operations = [migrations.RunPython(forward, backward)]
