"""Libera o Pacote Fundador depois de conferir o pagamento NO EXTRATO do banco (PLAN-DOTA86-033).

    python manage.py grant_founder <nick> --note "Pix de 03/12, fulano"
    python manage.py grant_founder <nick> --revoke --note "reembolso"
    python manage.py grant_founder <nick> --dismiss --note "playtester"     # tira o aviso sem liberar
"""
from django.core.management.base import BaseCommand, CommandError

from ... import founder as F
from ...models import Player


class Command(BaseCommand):
    help = "Libera (ou revoga) o Pacote Fundador pelo nick."

    def add_arguments(self, parser):
        parser.add_argument("nick")
        only = parser.add_mutually_exclusive_group()
        only.add_argument("--revoke", action="store_true")
        only.add_argument("--dismiss", action="store_true")
        parser.add_argument("--note", default="")

    def handle(self, *args, nick, revoke, dismiss, note, **opts):
        p = Player.objects.filter(nick_key=nick.lower()).first() \
            or Player.objects.filter(user__username=nick, user__federated__isnull=True).first()
        if p is None:
            raise CommandError(f"nenhuma conta com o nick {nick}")
        if dismiss:
            done = F.dismiss(p.pk, note)
            self.stdout.write(f"{nick}: {'aviso descartado' if done else 'nada a fazer (sem aviso pendente)'}")
            return
        done = (F.revoke if revoke else F.grant)(p.pk, note)
        if not done:
            self.stdout.write(f"{nick}: nada a fazer (já {'não ' if revoke else ''}é Fundador)")
        else:
            self.stdout.write(f"{nick}: Pacote Fundador {'revogado' if revoke else 'liberado'}")
