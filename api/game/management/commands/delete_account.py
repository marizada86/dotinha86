"""Apaga os dados de uma conta no Dota86, a pedido da pessoa (SPEC-DOTA86-044). NÃO TEM VOLTA.

    python manage.py delete_account <nick>                      # só mostra o que faria
    python manage.py delete_account <nick> --confirm <nick>     # faz

Confira antes que o pedido é da própria pessoa. Faça backup, e repita a exclusão se um backup antigo for restaurado."""
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from ... import account_delete as AD
from ...models import Player


class Command(BaseCommand):
    help = "Apaga (ou anonimiza) os dados de uma conta. Sem --confirm só mostra."

    def add_arguments(self, parser):
        parser.add_argument("nick")
        parser.add_argument("--confirm", help="repita o nick para apagar de verdade")

    def handle(self, *args, nick, confirm, **opts):
        p = Player.objects.filter(nick_key=nick.lower()).first() \
            or Player.objects.filter(user__username=nick, user__federated__isnull=True).first()
        if p is None:
            raise CommandError(f"nenhuma conta com o nick {nick}")
        if confirm is not None and confirm != nick:
            raise CommandError("o --confirm precisa repetir exatamente o nick; nada foi apagado")
        done = AD.delete(p.pk) if confirm else AD.preview(p)
        for k, v in done.items():
            self.stdout.write(f"  {k}: {v}")
        if confirm:
            self.stdout.write(f"{timezone.now():%Y-%m-%d %H:%M} · jogador {done['jogador']}: "
                              f"{'anonimizado' if done['modo'] == 'anonimizar' else 'apagado'}")
        else:
            self.stdout.write(f"NADA foi apagado. Para apagar: delete_account {nick} --confirm {nick}")
