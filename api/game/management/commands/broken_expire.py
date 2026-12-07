"""Apaga os itens quebrados há mais de 24 h sem conserto (PLAN-DOTA86-063) e registra no Ledger.

    python manage.py broken_expire                # uma rodada
    python manage.py broken_expire --every 900    # em laço, a cada 15 min (serviço `janitor` do Compose)
"""
import logging
import time

from django.core.management.base import BaseCommand
from django.db import close_old_connections

from ...services import expire_broken

log = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Apaga os itens quebrados há mais de 24 h sem conserto e registra no Ledger."

    def add_arguments(self, parser):
        parser.add_argument("--every", type=float, default=0, help="segundos entre rodadas (0 = uma rodada)")

    def handle(self, *args, every=0, **kwargs):
        while True:
            try:
                if every:
                    close_old_connections()             # em laço: o banco pode ter reiniciado entre as rodadas
                count = expire_broken()
                if count or not every:
                    self.stdout.write(f"Itens apagados: {count}")
            except Exception:
                if not every:
                    raise
                log.exception("broken_expire falhou; tenta na próxima rodada")
            if not every:
                return
            time.sleep(every)
