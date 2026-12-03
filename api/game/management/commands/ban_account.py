"""Bloqueia (ou desbloqueia) uma conta no Dota86. Tem volta: nada é apagado.

    python manage.py ban_account <nick> --note "motivo"
    python manage.py ban_account <nick> --unban --note "motivo"
    python manage.py ban_account --id 7 --note "motivo"          # conta sem nick ("Jogador 7")

A conta bloqueada não entra, a sessão aberta cai, e ela sai do ranking e do sorteio de adversários. O motivo fica só no
registro (Ledger), nunca é mostrado a ninguém no jogo."""
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from ...account_delete import _offers
from ...models import Ledger, Player


class Command(BaseCommand):
    help = "Bloqueia ou desbloqueia uma conta (reversível)."

    def add_arguments(self, parser):
        parser.add_argument("nick", nargs="?")
        parser.add_argument("--id", type=int)
        parser.add_argument("--unban", action="store_true")
        parser.add_argument("--note", default="")

    @transaction.atomic
    def handle(self, *args, nick, id, unban, note, **opts):
        if bool(nick) == (id is not None):
            raise CommandError("informe o nick ou --id (um dos dois)")
        p = Player.objects.filter(pk=id).first() if id is not None else (
            Player.objects.filter(nick_key=nick.lower()).first()
            or Player.objects.filter(user__username=nick, user__federated__isnull=True).first())
        if p is None:
            raise CommandError("conta não encontrada")
        user = p.user
        if user.username.startswith("removido_"):
            raise CommandError("conta anonimizada: não há o que bloquear ou desbloquear")
        if user.is_active == unban:
            self.stdout.write(f"jogador {p.pk}: nada a fazer (já está {'liberado' if unban else 'bloqueado'})")
            return
        user.is_active = unban
        user.save(update_fields=["is_active"])
        if not unban:                           # sai das listas de oponentes que já estavam montadas
            for r, kept in list(_offers(p)):
                r.offer = {**r.offer, "opponents": kept}
                r.save(update_fields=["offer"])
        Ledger.objects.create(player=p, action="mod_unban" if unban else "mod_ban", points_after=p.points,
                              fragments_after=p.fragments, detail={"note": note[:200]})
        self.stdout.write(f"jogador {p.pk}: {'desbloqueado' if unban else 'bloqueado'}")
