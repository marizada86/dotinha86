"""Worker de entrega das compras com Marizetes: busca a fila do central, aplica e confirma.

    python manage.py reconcile_wallet              # uma rodada
    python manage.py reconcile_wallet --every 5    # em laço, a cada 5 s (serviço `worker` do Compose)
"""
import time

from django.core.management.base import BaseCommand

from game import wallet as W


class Command(BaseCommand):
    help = "Entrega as compras com Marizetes pendentes na fila do central"

    def add_arguments(self, parser):
        parser.add_argument("--every", type=float, default=0, help="segundos entre rodadas (0 = uma rodada)")

    def handle(self, *args, every=0, **kwargs):
        if not W.enabled():
            self.stdout.write("carteira desligada (DOTA86_WALLET_ENABLED != 1)")
            return
        while True:
            try:
                result = W.reconcile()
                if result["processed"] or result["pending_retry"]:
                    self.stdout.write(str(result))
            except W.WalletError as e:
                self.stderr.write(f"carteira indisponível: {e.code}")
            if not every:
                return
            time.sleep(every)
