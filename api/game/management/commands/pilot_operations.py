from time import sleep

from django.core.management.base import BaseCommand, CommandError

from ... import pilot_operations


class Command(BaseCommand):
    help = "Executa a liquidação do Mercado e o expurgo diário do Chat do piloto."

    def add_arguments(self, parser):
        parser.add_argument("--once", action="store_true", help="Executa apenas um ciclo.")

    def handle(self, *args, once, **options):
        while True:
            results = pilot_operations.run_cycle()
            if once:
                if False in results.values():
                    raise CommandError("Uma rotina do piloto falhou. Confira o painel de Operação.")
                self.stdout.write("Ciclo de operação do piloto concluído.")
                return
            sleep(pilot_operations.TICK_SECONDS)
