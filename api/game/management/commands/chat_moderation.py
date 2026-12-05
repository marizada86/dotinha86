"""Operação privada do piloto de chat, pelo contêiner da API."""
from django.core.management.base import BaseCommand, CommandError

from ... import chat
from ...models import ChatReport, Player
from ...services import GameError


class Command(BaseCommand):
    help = "Gerencia o piloto, a fila privada e a retenção do Chat Geral."

    def add_arguments(self, parser):
        parser.add_argument("action", choices=("queue", "purge", *chat.MEMBERSHIP_ACTIONS, *chat.ROOM_ACTIONS, *chat.CASE_ACTIONS))
        parser.add_argument("subject", nargs="?", help="Nick para contas, ID para mensagem ou denúncia.")
        parser.add_argument("--actor", default="", help="Nome do operador responsável.")
        parser.add_argument("--reason", default="", help="Motivo registrado na auditoria.")

    def handle(self, *args, action, subject, actor, reason, **options):
        if action == "queue":
            cases = ChatReport.objects.filter(status=ChatReport.Status.PENDING).order_by("created", "pk")[:50]
            for case in cases:
                content = chat.case_text(case) or "Conteúdo indisponível"
                self.stdout.write(f"#{case.pk} · {case.get_category_display()} · {content}")
            return
        if action == "purge":
            result = chat.purge()
            self.stdout.write(" · ".join(f"{key}: {value}" for key, value in result.items()))
            return
        if action in chat.MEMBERSHIP_ACTIONS:
            if not subject:
                raise CommandError("Informe o nick do jogador.")
            key = Player.objects.filter(nick_key=subject.strip().lower()).exclude(nick_key="").values_list("pk", flat=True).first()
            if not key:
                raise CommandError("Jogador não encontrado.")
        elif action in (*chat.CASE_ACTIONS, "pin"):
            if not subject or len(subject) > 19 or not subject.isdecimal() or not 0 < int(subject) <= 2**63 - 1:
                raise CommandError("Informe o ID da mensagem ou denúncia.")
            key = int(subject)
        else:
            key = None
        try:
            chat.moderate(action, subject=key, actor=actor, reason=reason)
        except GameError as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(self.style.SUCCESS("Ação registrada."))
