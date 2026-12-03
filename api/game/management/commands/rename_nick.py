"""Troca ou tira o nick de uma conta, para moderação (em produção o admin do Django não é exposto).

    python manage.py rename_nick <nick atual> <nick novo> --note "motivo"
    python manage.py rename_nick <nick atual> --clear --note "ofensivo"     # a pessoa escolhe outro ao entrar

O nick novo passa pelas mesmas regras de formato, reserva e bloqueio. Não gasta a troca de 30 dias da pessoa."""
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from ... import nick as N
from ...models import Player
from ...services import GameError


class Command(BaseCommand):
    help = "Moderação: troca ou tira o nick de uma conta."

    def add_arguments(self, parser):
        parser.add_argument("current")
        parser.add_argument("new", nargs="?")
        parser.add_argument("--clear", action="store_true")
        parser.add_argument("--note", default="")

    def handle(self, *args, current, new, clear, note, **opts):
        if bool(new) == clear:
            raise CommandError("informe o nick novo ou use --clear (um dos dois)")
        p = Player.objects.filter(nick_key=current.lower()).first()
        if p is None:
            raise CommandError(f"nenhuma conta com o nick {current}")
        if new:
            try:
                new = N.validate(new)
            except GameError as e:
                raise CommandError(str(e)) from e
            if N.is_taken(new, p.pk):
                raise CommandError("esse nick já está em uso")
        now = timezone.now()
        entry = {"nick": new or "", "at": now.isoformat(), "by": "moderacao", "note": note[:200]}
        p.nick = new or ""
        p.nick_changed = None                   # a pessoa pode escolher outro na hora
        p.nick_history = [*(p.nick_history or []), entry][-N.HISTORY_MAX:]
        p.save(update_fields=["nick", "nick_key", "nick_changed", "nick_history"])
        self.stdout.write(f"{current}: " + (f"agora é {new}" if new else "ficou sem nick"))
