"""Manual do jogo (PLAN-DOTA86-016, SPEC-DOTA86-014 MAN0): os números que o Manual cita, lidos do motor."""
from __future__ import annotations

from django.views.decorators.http import require_GET

from dota86 import manual

from .views import api


@require_GET
@api
def manual_numbers(request, p):
    return {"numbers": manual.numbers()}
