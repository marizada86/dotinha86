"""Lojas da preparação (PLAN-DOTA86-060 B-018): o servidor concorda com o que o front vende em cada fila."""
import json

from django.test import Client, TestCase

from dota86 import rules as R
from dota86.catalog import item_fits_build_list

from . import services as S
from .tests import full_deck_cards, give, make_player

CAT = S.catalog()


class QueueRuleTests(TestCase):
    def test_the_server_takes_every_item_a_shop_sells_and_refuses_the_rest(self):
        p = make_player()
        cards = {item.id: give(p, "item", item.id) for item in CAT.items.values()}
        for queue in R.BUILD_LISTS:
            for item in CAT.items.values():
                slots = [{"position": 1, queue: [cards[item.id].pk]}]
                if item_fits_build_list(item, queue):
                    S._draft(p, None, slots, partial=True)
                else:
                    with self.assertRaises(S.GameError, msg=f"{queue}:{item.id}"):
                        S._draft(p, None, slots, partial=True)

    def test_a_card_for_sale_on_the_market_is_refused_and_shown_as_reserved(self):
        p = make_player()
        free, listed = give(p, "item", "tango"), give(p, "item", "iron_branch")
        listed.market_reserved = True
        listed.save()
        c = Client()
        c.force_login(p.user)
        rows = {row["id"]: row for row in c.get("/api/collection").json()}
        self.assertFalse(rows[free.pk]["reserved"])
        self.assertTrue(rows[listed.pk]["reserved"])
        S._draft(p, None, [{"position": 1, "starting": [free.pk]}], partial=True)
        with self.assertRaises(S.GameError):
            S._draft(p, None, [{"position": 1, "starting": [listed.pk]}], partial=True)

    def test_the_preview_forecast_agrees_with_what_the_shop_queued(self):
        """Início: o que cabe no ouro de partida aparece como compra do Início na previsão."""
        p = make_player()
        team, slots = full_deck_cards(p)
        hero_slot = slots[0]
        wraith = give(p, "item", "wraith_band")
        c = Client()
        c.force_login(p.user)
        body = {"tactic": "balanced", "team_card": team, "slots": [{**s, "starting": [wraith.pk] if s is hero_slot else []} for s in slots]}
        r = c.post("/api/decks/preview", json.dumps(body), content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)
        build = r.json()["build"]
        first = next(iter(build.values()))
        self.assertEqual(first["starting"][0]["loja"], "inicial")
