import os
import sys
import threading

from django.apps import AppConfig


def _serving() -> bool:
    """Só o processo que atende requisições aquece caches: o filho do `runserver` (RUN_MAIN) ou um servidor de
    produção com DOTA86_WARM_CACHES=1. Nunca testes, migrações, shell ou o worker da carteira."""
    if os.environ.get("DOTA86_WARM_CACHES") == "1":
        return True
    return "runserver" in sys.argv and os.environ.get("RUN_MAIN") == "true"


class GameConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "game"
    verbose_name = "Dotinha86"

    def ready(self):
        from django.conf import settings

        if settings.DOTA86_MATCH_ENGINE in ("duels", "fights"):   # só com DEBUG (settings.py)
            from dota86 import rules
            rules.MATCH_ENGINE = settings.DOTA86_MATCH_ENGINE
        if settings.DOTA86_COMBAT_V2:      # antes do primeiro catálogo carregado (services.catalog)
            from dota86 import rules
            rules.COMBAT_V2 = True

        if not _serving():
            return

        def warm():
            # índice de força dos bots (pvp.bot_indexes): ~7 s na primeira vez; depois lê o arquivo do cache
            try:
                from . import pvp
                pvp.bot_indexes()
            except Exception:       # aquecer é só otimização: a primeira lista do PvP refaz a conta se preciso
                pass

        threading.Thread(target=warm, name="dota86-warm", daemon=True).start()
