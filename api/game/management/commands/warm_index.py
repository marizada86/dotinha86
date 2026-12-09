from django.core.management.base import BaseCommand

from ... import pvp


class Command(BaseCommand):
    help = ("Calcula o índice de força dos bots do circuito e grava o cache (rode no deploy, antes de subir o servidor: "
            "com o combate novo a conta leva alguns minutos). Com --reindex, recalcula também as defesas gravadas.")

    def add_arguments(self, parser):
        parser.add_argument("--reindex", action="store_true", help="recalcula o índice das defesas e descarta as listas")

    def handle(self, *args, **options):
        bots = pvp.bot_indexes()
        self.stdout.write(f"Índice dos bots: {len(bots)} etapas, de {min(bots.values()):.2f} a {max(bots.values()):.2f}")
        if options["reindex"]:
            self.stdout.write(f"Defesas recalculadas: {pvp.reindex_defenses()}")
