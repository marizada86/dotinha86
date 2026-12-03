"""Melhorias (PLAN-DOTA86-028 B-003): pré-requisito, compra, posse."""
import json

from django.core.management import call_command
from django.test import Client, TestCase

from dota86 import perks as P

from . import services as S
from .models import Ledger
from .tests import make_player

NEED, COST = P.PERKS["open_all"]["need"]["count"], P.PERKS["open_all"]["fragments"]


def opened(p, n):
    for _ in range(n):
        Ledger.objects.create(player=p, action="chest_free", points_after=0, fragments_after=0)


class PerksTest(TestCase):
    def test_new_account_has_none_and_cannot_buy_without_use(self):
        p = make_player(fragments=COST)
        self.assertEqual(S.owned_perks(p), [])
        opened(p, NEED - 1)
        with self.assertRaisesMessage(S.GameError, "Faltam 1 baús"):
            S.buy_perk(p.pk, "open_all")
        p.refresh_from_db()
        self.assertEqual((p.fragments, S.owned_perks(p)), (COST, []))

    def test_buy_charges_once(self):
        p = make_player(fragments=COST + 5)
        opened(p, NEED - 2)
        Ledger.objects.create(player=p, action="pve_circuit_clear", points_after=0, fragments_after=0, detail={"chests": 2})
        S.buy_perk(p.pk, "open_all")
        with self.assertRaisesMessage(S.GameError, "já tem"):
            S.buy_perk(p.pk, "open_all")
        p.refresh_from_db()
        self.assertEqual((p.fragments, p.perks), (5, ["open_all"]))
        self.assertEqual(Ledger.objects.filter(player=p, action="perk_buy").count(), 1)

    def test_short_of_fragments_and_unknown(self):
        p = make_player(fragments=COST - 1)
        opened(p, NEED)
        for perk in ("open_all", "nada", None, ["open_all"]):
            with self.assertRaises(S.GameError):
                S.buy_perk(p.pk, perk)
        p.refresh_from_db()
        self.assertEqual((p.fragments, p.perks), (COST - 1, []))

    def test_playtester_and_grant_command(self):
        self.assertEqual(S.owned_perks(make_player("pt", playtester=True)), ["open_all"])
        p = make_player("dev")
        call_command("grant_perk", "open_all", "dev", stdout=open("/dev/null", "w"))
        p.refresh_from_db()
        self.assertEqual(S.owned_perks(p), ["open_all"])

    def test_endpoints(self):
        p = make_player(fragments=COST)
        opened(p, NEED)
        c = Client()
        c.force_login(p.user)
        self.assertEqual(c.get("/api/me").json()["perks"], [])
        self.assertFalse(c.get("/api/perks").json()[0]["owned"])
        r = c.post("/api/perks/buy", json.dumps({"id": "open_all"}), content_type="application/json")
        self.assertTrue(r.json()[0]["owned"])
        self.assertEqual(c.get("/api/me").json()["perks"], ["open_all"])
