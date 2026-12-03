"""Libera uma Melhoria sem custo (PLAN-DOTA86-024 Q21: contas de dev e de teste que já existem recebem todas).

    docker compose exec api python manage.py grant_perk open_all nome1 nome2
    docker compose exec api python manage.py grant_perk open_all --dev-accounts   # contas sem vínculo com o central
"""
from django.core.management.base import BaseCommand, CommandError

from dota86 import perks as P

from ...models import Player


class Command(BaseCommand):
    help = "Libera uma Melhoria para contas escolhidas."

    def add_arguments(self, parser):
        parser.add_argument("perk")
        parser.add_argument("usernames", nargs="*")
        parser.add_argument("--dev-accounts", action="store_true")

    def handle(self, *args, perk, usernames, dev_accounts, **opts):
        if perk not in P.PERKS:
            raise CommandError(f"Melhoria inexistente: {perk}")
        if bool(usernames) == dev_accounts:
            raise CommandError("informe os usuários ou --dev-accounts")
        qs = Player.objects.filter(user__federated__isnull=True) if dev_accounts \
            else Player.objects.filter(user__username__in=usernames)
        n = 0
        for p in qs:
            if perk == "deck_slots":                      # cada chamada dá uma vaga
                p.deck_slots = min((p.deck_slots or 1) + 1, P.DECK_SLOTS_MAX)
                p.save(update_fields=["deck_slots"])
                n += 1
            elif perk not in (p.perks or []):
                p.perks = [*(p.perks or []), perk]
                p.save(update_fields=["perks"])
                n += 1
        self.stdout.write(f"{perk}: liberada para {n} conta(s)")
