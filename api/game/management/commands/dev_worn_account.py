"""Conta de desenvolvimento "gasta" para conferir o Capítulo 3 do guia (SPEC-DOTA86-011 G4).

    docker compose exec api python manage.py dev_worn_account guia_g4_desktop guia_g4_mobile

Cria cada conta como um jogador que já passou do Amador: pacote inicial aberto, deck salvo, itens do deck
desgastados, um par de cartas iguais para fundir, Fragmentos e Pontos. Só roda com DEBUG e só cria contas novas
(nunca mexe numa conta que já existe).
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from dota86 import pve

from ... import services as S
from ...models import Card


class Command(BaseCommand):
    help = "Cria contas de dev gastas (itens desgastados, par para fundir, Fragmentos) para o percurso do guia."

    def add_arguments(self, parser):
        parser.add_argument("usernames", nargs="+")
        parser.add_argument("--fragments", type=int, default=600)
        parser.add_argument("--points", type=int, default=400)

    def handle(self, *args, usernames, fragments, points, **opts):
        if not settings.DEBUG:
            raise CommandError("só com DEBUG (conta de desenvolvimento)")
        User = get_user_model()
        for name in usernames:
            if User.objects.filter(username=name).exists():
                raise CommandError(f"{name} já existe: use um nome novo")
            p = S.ensure_player(User.objects.create(username=name))
            for _ in range(p.starter_chests_left):
                S.open_chest(p.pk, "starter")
            # pacote aleatório (PLAN-DOTA86-013): tapa os buracos como o jogador faria com as dicas do colecionador
            from dota86 import collector
            cat = S.catalog()
            rows = [(c.kind, c.card_id, c.rarity, c.durability, c.durability_max) for c in p.cards.all()]
            for g in collector.deck_gaps(cat, rows):
                pos, have = g["pos"], set(p.cards.filter(kind="hero").values_list("card_id", flat=True))
                if g["need"] == "pro":
                    S._new_card(p, "pro", sorted(x.id for x in cat.pros.values() if x.position == pos)[0], "common")
                elif g["need"] == "hero":
                    S._new_card(p, "hero", sorted(h.id for h in cat.heroes.values()
                                                  if pos in h.positions and h.id not in have)[0], "common")
                else:
                    S._new_card(p, "item", sorted(i for i, it in cat.items.items() if it.tier == "complete"
                                                  and it.required_rarity == "common")[0], "common")
            fill = S.autofill_deck(p)
            deck = S.save_deck(p.pk, "gasto", fill["tactic"], fill["team_card"], fill["slots"])
            worn = Card.objects.filter(owner=p, kind="item", pk__in=deck.card_ids())
            for c in worn:
                c.durability = 1
                c.save(update_fields=["durability"])
            pro = next(iter(sorted(S.catalog().pros)))
            S._new_card(p, "pro", pro, "common")
            S._new_card(p, "pro", pro, "common")
            p.refresh_from_db()
            p.fragments, p.points = fragments, points
            p.pve_cleared = len(pve.CIRCUITS[0].stages)
            p.guide = {"dismissed": ["invite"]}
            p.save()
            self.stdout.write(f"{name}: {worn.count()} itens desgastados, par de {pro}, "
                              f"{fragments} Fragmentos, {points} Pontos")
