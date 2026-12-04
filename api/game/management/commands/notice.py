"""Escreve, lista e encerra avisos do Início (SPEC-DOTA86-039). No servidor o admin do Django não fica exposto.

    python manage.py notice add "Título" "Texto" --kind manutencao --days 3 --pin --vip
    python manage.py notice add "Título" "Texto" --pin --link "#/guia" --link-label "Abrir o Guia"
    python manage.py notice list
    python manage.py notice end <id>
"""
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from ...models import Notice


class Command(BaseCommand):
    help = "Avisos do Início: add, list, end."

    def add_arguments(self, parser):
        sub = parser.add_subparsers(dest="action", required=True)
        add = sub.add_parser("add")
        add.add_argument("title")
        add.add_argument("text")
        add.add_argument("--kind", default="aviso", choices=[k for k, _ in Notice.KINDS])
        add.add_argument("--days", type=int, help="some do Início depois de N dias (sem isto, fica até `end`)")
        add.add_argument("--pin", action="store_true")
        add.add_argument("--link", default="", help="#/... ou https://marizverso.com/...")
        add.add_argument("--link-label", default="")
        add.add_argument("--vip", action="store_true", help="só para Dotinha+")
        sub.add_parser("list")
        sub.add_parser("end").add_argument("id", type=int)

    def handle(self, *args, action, **o):
        now = timezone.now()
        if action == "add":
            if o["days"] is not None and o["days"] < 1:
                raise CommandError("--days precisa ser 1 ou mais")
            n = Notice(title=o["title"].strip(), text=o["text"].strip(), kind=o["kind"], pinned=o["pin"],
                       link=o["link"], link_label=o["link_label"].strip(),
                       audience="vip" if o["vip"] else "all", starts=now,
                       ends=now + timedelta(days=o["days"]) if o["days"] else None)
            try:
                n.full_clean()
            except ValidationError as e:
                raise CommandError(str(e.message_dict)) from e
            n.save()
            self.stdout.write(f"aviso {n.pk} publicado")
        elif action == "end":
            if not Notice.objects.filter(pk=o["id"]).update(ends=now):
                raise CommandError(f"aviso {o['id']} não existe")
            self.stdout.write(f"aviso {o['id']} encerrado")
        else:
            for n in Notice.objects.order_by("-starts", "-pk"):
                state = "encerrado" if n.ends and n.ends <= now else "no ar"
                self.stdout.write(f"{n.pk}\t{state}\t{n.kind}\t{n.audience}\t{n.title}")
