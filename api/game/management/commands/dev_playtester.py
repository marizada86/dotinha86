"""Conta de desenvolvimento já marcada como playtester, para conferir o modo playtester (SPEC-DOTA86-012 PT3).

    docker compose exec api python manage.py dev_playtester pt_desktop pt_mobile

É o mesmo que criar a conta pelo login de dev e marcar `playtester` no admin. Só roda com DEBUG e só cria contas
novas (nunca mexe numa conta que já existe). Em produção, a permissão vem só do central (PLAN-DOTA86-011 §1).
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from ... import services as S


class Command(BaseCommand):
    help = "Cria contas de dev novas já marcadas como playtester (só com DEBUG)."

    def add_arguments(self, parser):
        parser.add_argument("usernames", nargs="+")

    def handle(self, *args, usernames, **opts):
        if not settings.DEBUG:
            raise CommandError("só com DEBUG (conta de desenvolvimento)")
        User = get_user_model()
        for name in usernames:
            if User.objects.filter(username=name).exists():
                raise CommandError(f"{name} já existe: use um nome novo")
        for name in usernames:
            p = S.ensure_player(User.objects.create(username=name))
            p.playtester = True
            p.save(update_fields=["playtester"])
            self.stdout.write(f"{name}: playtester")
