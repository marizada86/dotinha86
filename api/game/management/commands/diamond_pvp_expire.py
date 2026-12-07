from django.core.management.base import BaseCommand

from ...diamond_pvp import settle_due


class Command(BaseCommand):
    help = "Encerra duelos sintéticos vencidos ou sem um participante e libera as reservas."

    def handle(self, *args, **options):
        self.stdout.write(f"Duelos encerrados: {settle_due()}")
