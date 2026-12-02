"""Lista os pedidos de personagem aprovados para a próxima temporada de catálogo (PLAN-DOTA86-019 B-007).

    python manage.py catalog_requests [--json] [--season "Temporada 2"]

Só lê: não grava nada no catálogo. Quem vai rodar `tools/catalog_beta.py` usa esta lista como pauta.
"""
import json

from django.core.management.base import BaseCommand

from game.models import CharacterRequest


class Command(BaseCommand):
    help = "Imprime os pedidos de personagem aprovados (tipo, nome, referência, apoios)."

    def add_arguments(self, parser):
        parser.add_argument("--json", action="store_true", help="saída em JSON")
        parser.add_argument("--season", default="", help="só os aprovados para esta temporada")

    def handle(self, *args, **opts):
        qs = CharacterRequest.objects.filter(status="approved").order_by("season", "-votes", "name")
        if opts["season"]:
            qs = qs.filter(season=opts["season"])
        rows = [{"kind": r.kind, "name": r.name, "ref": r.ref, "note": r.note, "votes": r.votes, "season": r.season}
                for r in qs]
        if opts["json"]:
            self.stdout.write(json.dumps(rows, ensure_ascii=False, indent=1))
            return
        if not rows:
            self.stdout.write("Nenhum pedido aprovado.")
        for r in rows:
            self.stdout.write(f"[{r['season']}] {r['kind']:5} {r['name']}  (+{r['votes']})  {r['ref'] or '-'}")
