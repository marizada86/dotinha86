from django.core.management.base import BaseCommand

from ...services import expire_broken


class Command(BaseCommand):
    help = "Apaga os itens quebrados há mais de 24 h sem conserto (PLAN-DOTA86-063) e registra no Ledger."

    def handle(self, *args, **options):
        self.stdout.write(f"Itens apagados: {expire_broken()}")
