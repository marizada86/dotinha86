"""Libera o Pacote Fundador depois de conferir o pagamento NO EXTRATO do banco (PLAN-DOTA86-033).

    python manage.py grant_founder <nick> --note "Pix de 03/12, fulano"
    python manage.py grant_founder <nick> --revoke --note "reembolso"
"""
from django.core.management.base import BaseCommand, CommandError

from ... import founder as F
from ...models import Player


class Command(BaseCommand):
    help = "Libera (ou revoga) o Pacote Fundador pelo nick."

    def add_arguments(self, parser):
        parser.add_argument("nick")
        parser.add_argument("--revoke", action="store_true")
        parser.add_argument("--note", default="")

    def handle(self, *args, nick, revoke, note, **opts):
        p = Player.objects.filter(nick_key=nick.lower()).first() \
            or Player.objects.filter(user__username=nick, user__federated__isnull=True).first()
        if p is None:
            raise CommandError(f"nenhuma conta com o nick {nick}")
        done = (F.revoke if revoke else F.grant)(p.pk, note)
        if not done:
            self.stdout.write(f"{nick}: nada a fazer (já {'não ' if revoke else ''}é Fundador)")
        else:
            self.stdout.write(f"{nick}: Pacote Fundador {'revogado' if revoke else 'liberado'}")
