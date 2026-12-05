"""Liquida anúncios pelo relógio do servidor, mesmo com os jogadores desconectados."""
from time import sleep

from django.core.management.base import BaseCommand, CommandError

from ...pilot_operations import settle_market


class Command(BaseCommand):
    help = "Liquida leilões vencidos e expurga históricos de negociação vencidos."

    def add_arguments(self, parser):
        parser.add_argument("--every", type=int, default=0, help="Intervalo do worker, em segundos. Zero executa uma vez.")

    def handle(self, *args, every, **options):
        if every < 0 or (every and every < 5):
            raise CommandError("Informe zero ou um intervalo de pelo menos cinco segundos.")
        while True:
            count = settle_market()["settled"]
            if count or not every:
                self.stdout.write(f"Leilões encerrados: {count}")
            if not every:
                return
            sleep(every)
