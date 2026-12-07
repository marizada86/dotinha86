"""Testes do M1 (SPEC-DOTA86-004 C2 e SPEC-DOTA86-005)."""
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from threading import Barrier
from unittest import mock

from django.contrib.auth import get_user_model
from django.db import close_old_connections
from django.test import Client, TestCase, TransactionTestCase, override_settings, skipUnlessDBFeature
from django.utils import timezone

from dota86 import economy as E
from dota86 import pve
from dota86 import rules as R
from dota86.builders import best_items, best_starting

from . import services as S
from .models import Card, Deck, Ledger, Match, Player


def make_player(name="ana", **kw):
    """Conta nova sem o kit do colecionador (PLAN-013 D2), salvo quando `points`/`fragments` vêm em kw."""
    user = get_user_model().objects.create(username=name)
    p = S.ensure_player(user)
    kw.setdefault("points", 0)
    kw.setdefault("fragments", 0)
    kw.setdefault("deck_slots", 10)
    for k, v in kw.items():
        setattr(p, k, v)
    p.save()
    return p


def open_pack(p, complete=True):
    """Abre o pacote inicial inteiro (a conta nasce sem cartas) e, com `complete`, tapa os buracos do deck como o
    jogador faria seguindo as dicas do colecionador (PLAN-DOTA86-013: o pacote aleatório não fecha o deck sozinho)."""
    for _ in range(p.starter_chests_left):
        S.open_chest(p.pk, "starter")
    if complete:
        fill_gaps(p)
    p.refresh_from_db()
    return p


def fill_gaps(p):
    from dota86 import collector
    cat = S.catalog()
    rows = [(c.kind, c.card_id, c.rarity, c.durability, c.durability_max) for c in p.cards.all()]
    for g in collector.deck_gaps(cat, rows):
        pos = g["pos"]
        if g["need"] == "pro":
            give(p, "pro", sorted(x.id for x in cat.pros.values() if x.position == pos)[0])
        elif g["need"] == "hero":
            have = set(p.cards.filter(kind="hero").values_list("card_id", flat=True))
            give(p, "hero", sorted(h.id for h in cat.heroes.values() if pos in h.positions and h.id not in have)[0])
        else:
            give(p, "item", sorted(i for i, it in cat.items.items() if it.tier == "complete"
                                   and it.required_rarity == "common")[0])


def give(p, kind, card_id, rarity="common", **kw):
    """Carta de teste. Item nasce com o máximo no meio da faixa (determinístico) salvo `durability_max=`."""
    dmax = kw.pop("durability_max", R.RARITY_DURABILITY[rarity]) if kind == "item" else None
    c = S._new_card(p, kind, card_id, rarity, durability_max=dmax)
    if kind == "item" and "durability" not in kw:
        kw["durability"] = dmax
    for k, v in kw.items():
        setattr(c, k, v)
    c.save()
    return c


def full_deck_cards(p, team="og_ti8", rarity=None):
    """Cria as cartas de um deck completo do time e devolve (team_card, slots)."""
    cat = S.catalog()
    slots, taken = [], set()
    for pos in R.POSITIONS:
        pro = next(x for x in cat.pros.values() if x.team == team and x.position == pos)
        hero = next(h for h in pro.signature_pool if pos in cat.heroes[h].positions and h not in taken)
        taken.add(hero)
        pc = give(p, "pro", pro.id, rarity or pro.required_rarity)
        hc = give(p, "hero", hero, rarity or cat.heroes[hero].required_rarity)
        st = [give(p, "item", i, rarity or cat.items[i].required_rarity).pk for i in best_starting(cat, hero)]
        it = [give(p, "item", i, rarity or cat.items[i].required_rarity).pk for i in best_items(cat, hero)]
        slots.append({"position": pos, "pro": pc.pk, "hero": hc.pk, "starting": st, "items": it})
    tc = give(p, "team", team, rarity or cat.teams[team].required_rarity)
    return tc.pk, slots


class StarterAndChestTests(TestCase):
    def test_new_account_starts_empty_with_starter_pack(self):
        """PLAN-DOTA86-012 D1: conta nasce sem cartas, com 5 baús para abrir."""
        p = make_player()
        self.assertEqual(p.cards.count(), 0)
        self.assertEqual(p.starter_chests_left, E.STARTER_CHESTS)
        self.assertTrue(Ledger.objects.filter(player=p, action="starter_pack").exists())

    def test_open_starter_chests_one_by_one(self):
        p = make_player()
        for i in range(E.STARTER_CHESTS):
            cards = S.open_chest(p.pk, "starter")
            self.assertEqual(len(cards), E.CHEST_CARDS)
        p.refresh_from_db()
        self.assertEqual(p.starter_chests_left, 0)
        self.assertEqual(p.cards.count(), E.STARTER_CHESTS * E.CHEST_CARDS)
        self.assertEqual(p.points, 0)                       # grátis (make_player zera o kit)
        self.assertEqual(p.chests_bought, 0)                # não gasta o limite diário
        self.assertEqual(Ledger.objects.filter(player=p, action="chest_starter").count(), E.STARTER_CHESTS)
        with self.assertRaises(S.GameError):
            S.open_chest(p.pk, "starter")

    def test_new_account_gets_collector_kit(self):
        """PLAN-DOTA86-013 D2: kit do dia 1 em Pontos e Fragmentos, registrado no Ledger."""
        p = S.ensure_player(get_user_model().objects.create(username="kit"))
        self.assertEqual((p.points, p.fragments), (E.STARTER_KIT_POINTS, E.STARTER_KIT_FRAGMENTS))
        self.assertTrue(Ledger.objects.filter(player=p, action="starter_kit",
                                              points_delta=E.STARTER_KIT_POINTS).exists())

    def test_starter_floor_covers_positions(self):
        """D1: baús aleatórios; o piso garante pros de 3 posições e heróis aptos a 3 posições."""
        from dota86 import collector
        cat = S.catalog()
        for n in range(6):
            p = open_pack(make_player(f"piso{n}"), complete=False)
            pros = {cat.pros[i].position for i in p.cards.filter(kind="pro").values_list("card_id", flat=True)}
            heroes = set(p.cards.filter(kind="hero").values_list("card_id", flat=True))
            self.assertGreaterEqual(len(pros), E.STARTER_FLOOR["pro"])
            self.assertGreaterEqual(len(collector._hero_matching(cat, heroes)), E.STARTER_FLOOR["hero"])

    def test_starter_pack_plus_tips_builds_a_complete_deck(self):
        """E7′ na API: pacote + buracos tapados pelas dicas: o Preencher monta o deck completo e ele salva."""
        from dota86 import collector
        from . import achievements as AC
        for n in range(6):
            p = open_pack(make_player(f"novo{n}"))
            c = Client()
            c.force_login(p.user)
            r = c.post("/api/decks/autofill", "{}", content_type="application/json")
            self.assertEqual(r.status_code, 200, r.content)
            f = r.json()
            d = S.save_deck(p.pk, "auto", f["tactic"], f["team_card"], f["slots"])
            lu, _ = S._lineup(p, d.tactic, d.team_card_id, d.slots)
            self.assertTrue(collector.lineup_complete(S.catalog(), lu))
            self.assertIn("deck-completo", AC.evaluate(p))

    def test_themed_chest(self):
        p = make_player(points=E.THEMED_CHEST_PRICE * 2)
        cards = S.open_chest(p.pk, "themed", "heroes")
        self.assertEqual(len(cards), E.THEMED_CHEST_CARDS)
        self.assertTrue(all(c.kind == "hero" for c in cards))
        p.refresh_from_db()
        self.assertEqual(p.points, E.THEMED_CHEST_PRICE)
        self.assertEqual(p.chests_bought, 1)                # mesmo limite diário dos baús
        cards = S.open_chest(p.pk, "themed", "position", 3)
        cat = S.catalog()
        for c in cards:
            if c.kind == "pro":
                self.assertEqual(cat.pros[c.card_id].position, 3)
            else:
                self.assertIn(3, cat.heroes[c.card_id].positions)

    def test_themed_chest_rejects_bad_input_without_charging(self):
        p = make_player(points=500)
        for theme, pos in (("teams", None), ("position", None), ("position", 9), ("pros", 2), (None, None)):
            with self.assertRaises(S.GameError):
                S.open_chest(p.pk, "themed", theme, pos)
        p.refresh_from_db()
        self.assertEqual((p.points, p.chests_bought), (500, 0))

    def test_themed_chest_needs_points_and_shares_daily_limit(self):
        p = make_player(points=E.THEMED_CHEST_PRICE - 1)
        with self.assertRaises(S.GameError):
            S.open_chest(p.pk, "themed", "pros")
        p = make_player("rico", points=10_000)
        for _ in range(E.DAILY_CHESTS["free"]):
            S.open_chest(p.pk, "paid")
        with self.assertRaises(S.GameError):
            S.open_chest(p.pk, "themed", "pros")

    def test_me_reports_starter_and_themed(self):
        p = make_player()
        c = Client()
        c.force_login(p.user)
        me = c.get("/api/me").json()
        self.assertEqual(me["starter"], {"left": E.STARTER_CHESTS, "total": E.STARTER_CHESTS, "next": 1})
        self.assertFalse(me["has_cards"])
        self.assertEqual(me["prices"]["themed"]["price"], E.THEMED_CHEST_PRICE)
        r = c.post("/api/shop/chest", json.dumps({"source": "themed", "theme": "position", "position": "x"}),
                   content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_free_chest_daily_limit(self):
        p = make_player()
        S.open_chest(p.pk, "free")
        with self.assertRaises(S.GameError):
            S.open_chest(p.pk, "free")
        sub = make_player("bia", subscriber=True)
        S.open_chest(sub.pk, "free")
        S.open_chest(sub.pk, "free")
        with self.assertRaises(S.GameError):
            S.open_chest(sub.pk, "free")

    @mock.patch.object(E, "CHEST_BONUS_RATE", 0)
    def test_paid_chest_costs_points_and_has_limit(self):
        p = make_player(points=E.CHEST_PRICE * 10)
        before = p.cards.count()
        for _ in range(E.DAILY_CHESTS["free"]):
            self.assertEqual(len(S.open_chest(p.pk, "paid")), E.SHOP_CHEST_CARDS)
        with self.assertRaises(S.GameError):
            S.open_chest(p.pk, "paid")
        p.refresh_from_db()
        self.assertEqual(p.points, E.CHEST_PRICE * (10 - E.DAILY_CHESTS["free"]))
        self.assertEqual(p.cards.count(), before + E.SHOP_CHEST_CARDS * E.DAILY_CHESTS["free"])
        self.assertEqual(Ledger.objects.filter(player=p, action="chest_paid").count(), E.DAILY_CHESTS["free"])

    def test_insufficient_points_changes_nothing(self):
        p = make_player(points=E.CHEST_PRICE - 1)
        with self.assertRaises(S.GameError):
            S.open_chest(p.pk, "paid")
        p.refresh_from_db()
        self.assertEqual(p.points, E.CHEST_PRICE - 1)
        self.assertEqual(p.chests_bought, 0)


class ShopTests(TestCase):
    def test_single_card(self):
        p = make_player(points=1000)
        c = S.buy_single(p.pk, "item", "butterfly")
        self.assertEqual(c.rarity, "common")
        lo, hi = R.RARITY_DURABILITY_RANGE["common"]
        self.assertTrue(lo <= c.durability_max <= hi)          # sorteada (PLAN-DOTA86-017)
        self.assertEqual(c.durability, c.durability_max)
        with self.assertRaises(S.GameError):
            S.buy_single(p.pk, "item", "nao_existe")
        for hero in list(S.catalog().heroes)[:E.DAILY_SINGLE_CARDS - 1]:
            S.buy_single(p.pk, "hero", hero)
        with self.assertRaisesMessage(S.GameError, "Limite"):
            S.buy_single(p.pk, "hero", list(S.catalog().heroes)[E.DAILY_SINGLE_CARDS])


class SinglesRuleTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user("avulso", password="x")
        self.p = Player.objects.create(user=self.user, points=100_000)

    def test_limit_renews_every_eight_hours(self):
        tz = timezone.get_current_timezone()
        at = lambda h: mock.patch("django.utils.timezone.now", return_value=datetime(2026, 12, 2, h, 30, tzinfo=tz))
        cap = E.limits(False)["singles"]
        self.assertEqual(cap, 5)
        self.assertEqual(E.limits(True)["singles"], cap)
        heroes = list(S.catalog().heroes)
        hero = heroes[0]
        with at(7):
            S.buy_single(self.p.pk, "hero", hero)
            self.p.refresh_from_db()
            balance = self.p.points
            with self.assertRaisesMessage(S.GameError, "já comprou"):
                S.buy_single(self.p.pk, "hero", hero)
            self.p.refresh_from_db()
            self.assertEqual((self.p.points, self.p.singles_bought), (balance, 1))
            self.assertEqual(self.p.cards.filter(kind="hero", card_id=hero).count(), 1)
            for other in heroes[1:cap]:
                S.buy_single(self.p.pk, "hero", other)
            with self.assertRaisesMessage(S.GameError, "Limite"):
                S.buy_single(self.p.pk, "hero", heroes[cap])
        with at(8):
            S.buy_single(self.p.pk, "hero", hero)
        self.p.refresh_from_db()
        self.assertEqual((self.p.singles_bought, self.p.singles_window), (1, 1))

    def test_career_pro_is_locked_until_the_stage_is_beaten(self):
        pro, stage = next(iter(pve.career_pros(S.catalog()).items()))
        with self.assertRaisesMessage(S.GameError, f"vença a etapa {stage}"):
            S.buy_single(self.p.pk, "pro", pro)
        self.p.refresh_from_db()
        self.assertEqual((self.p.points, self.p.singles_bought), (100_000, 0))
        Player.objects.filter(pk=self.p.pk).update(pve_cleared=stage)
        S.buy_single(self.p.pk, "pro", pro)

    def test_legacy_purchase_blocks_repeat_and_appears_in_shop(self):
        entry = Ledger.objects.create(player=self.p, action="single_card", points_after=100_000,
                                      fragments_after=0, detail={"kind": "hero", "card_id": "lion"})
        c = Client()
        c.force_login(self.user)
        with mock.patch("django.utils.timezone.now", return_value=entry.created):
            with self.assertRaisesMessage(S.GameError, "já comprou"):
                S.buy_single(self.p.pk, "hero", "lion")
            self.assertIn(["hero", "lion"], c.get("/api/me").json()["single_purchases"])


class SinglesConcurrencyTests(TransactionTestCase):
    @skipUnlessDBFeature("has_select_for_update")
    def test_concurrent_purchase_of_same_card_charges_once(self):
        p = make_player(points=1000)
        barrier = Barrier(2, timeout=8)

        def buy():
            close_old_connections()
            try:
                barrier.wait()
                S.buy_single(p.pk, "hero", "lion")
                return "ok"
            except S.GameError as error:
                return str(error)
            finally:
                close_old_connections()

        with mock.patch("django.utils.timezone.now", return_value=timezone.now()), ThreadPoolExecutor(max_workers=2) as workers:
            first, second = workers.submit(buy), workers.submit(buy)
            self.assertCountEqual([first.result(), second.result()], ["ok", "Você já comprou esta carta nesta janela"])
        p.refresh_from_db()
        self.assertEqual((p.singles_bought, p.points), (1, 1000 - E.SINGLE_CARD_PRICE))
        self.assertEqual(p.cards.filter(kind="hero", card_id="lion").count(), 1)


class CombatShopTests(TestCase):
    def test_fuse(self):
        p = make_player(fragments=100)
        a, b = give(p, "item", "butterfly"), give(p, "item", "butterfly")
        c = S.fuse(p.pk, a.pk, b.pk)
        self.assertEqual(c.rarity, "rare")
        self.assertTrue(R.RARITY_DURABILITY_RANGE["rare"][0] <= c.durability_max <= R.RARITY_DURABILITY_RANGE["rare"][1])
        self.assertEqual(c.durability, c.durability_max)
        p.refresh_from_db()
        self.assertEqual(p.fragments, 100 - E.FUSION_COST["rare"])
        self.assertFalse(Card.objects.filter(pk__in=[a.pk, b.pk]).exists())

    def test_fuse_requires_equal_cards_and_fragments(self):
        p = make_player(fragments=100)
        with self.assertRaises(S.GameError):
            S.fuse(p.pk, give(p, "item", "butterfly").pk, give(p, "item", "daedalus").pk)
        poor = make_player("bia", fragments=0)
        with self.assertRaises(S.GameError):
            S.fuse(poor.pk, give(poor, "hero", "lion").pk, give(poor, "hero", "lion").pk)

    def test_dismantle(self):
        p = make_player()
        ids = [give(p, "hero", "lion", "rare").pk, give(p, "item", "yasha", "epic").pk]
        self.assertEqual(S.dismantle(p.pk, ids), E.DISMANTLE["rare"] + E.DISMANTLE["epic"])

    # --- PLAN-DOTA86-019 S-002: fusão em lote ---------------------------------------------------------
    def test_fuse_batch_charges_once_and_fuses_every_pair(self):
        p = make_player(fragments=100)
        a1, a2 = give(p, "item", "butterfly"), give(p, "item", "butterfly")
        b1, b2 = give(p, "hero", "lion", "rare"), give(p, "hero", "lion", "rare")
        out = S.fuse_batch(p.pk, [[a1.pk, a2.pk], [b1.pk, b2.pk]])
        self.assertEqual([(c.card_id, c.rarity) for c in out], [("butterfly", "rare"), ("lion", "epic")])
        p.refresh_from_db()
        self.assertEqual(p.fragments, 100 - E.FUSION_COST["rare"] - E.FUSION_COST["epic"])
        self.assertFalse(Card.objects.filter(pk__in=[a1.pk, a2.pk, b1.pk, b2.pk]).exists())
        entries = Ledger.objects.filter(player=p, action__in=["fuse", "fuse_batch"])
        self.assertEqual(entries.count(), 1)                          # um só lançamento
        self.assertEqual(entries[0].fragments_delta, -(E.FUSION_COST["rare"] + E.FUSION_COST["epic"]))
        self.assertTrue(R.RARITY_DURABILITY_RANGE["rare"][0] <= out[0].durability_max <= R.RARITY_DURABILITY_RANGE["rare"][1])               # o item sorteia a durabilidade como na fusão simples

    def test_fuse_batch_is_all_or_nothing(self):
        p = make_player(fragments=100)
        a1, a2 = give(p, "item", "butterfly"), give(p, "item", "butterfly")
        bad1, bad2 = give(p, "hero", "lion"), give(p, "hero", "axe")            # par diferente
        with self.assertRaises(S.GameError):
            S.fuse_batch(p.pk, [[a1.pk, a2.pk], [bad1.pk, bad2.pk]])
        p.refresh_from_db()
        self.assertEqual(p.fragments, 100)
        self.assertEqual(Card.objects.filter(pk__in=[a1.pk, a2.pk, bad1.pk, bad2.pk]).count(), 4)
        self.assertFalse(Ledger.objects.filter(player=p, action="fuse_batch").exists())

    def test_fuse_batch_needs_all_the_fragments(self):
        p = make_player(fragments=E.FUSION_COST["rare"])              # dá para um par, não para dois
        a1, a2 = give(p, "hero", "lion"), give(p, "hero", "lion")
        b1, b2 = give(p, "hero", "axe"), give(p, "hero", "axe")
        with self.assertRaises(S.GameError):
            S.fuse_batch(p.pk, [[a1.pk, a2.pk], [b1.pk, b2.pk]])
        self.assertEqual(Card.objects.filter(owner=p).count(), 4)

    def test_fuse_batch_rejects_bad_requests(self):
        p = make_player(fragments=1000)
        a1, a2 = give(p, "hero", "lion"), give(p, "hero", "lion")
        for bad in ([], [[a1.pk]], [[a1.pk, a1.pk]], [[a1.pk, a2.pk], [a2.pk, a1.pk]],
                    [[a1.pk, 10 ** 9]], [[a1.pk, a2.pk]] * (E.FUSE_BATCH_MAX + 1)):
            with self.assertRaises(S.GameError):
                S.fuse_batch(p.pk, bad)
        leg1, leg2 = give(p, "hero", "lion", "legendary"), give(p, "hero", "lion", "legendary")
        with self.assertRaises(S.GameError):
            S.fuse_batch(p.pk, [[leg1.pk, leg2.pk]])
        self.assertEqual(Card.objects.filter(owner=p).count(), 4)

    # --- PLAN-DOTA86-019 S-003: trava de segurança ------------------------------------------------------
    def test_locked_card_blocks_dismantle_fuse_and_burn(self):
        p = make_player(fragments=100)
        a, b = give(p, "item", "butterfly"), give(p, "item", "butterfly")
        spare = give(p, "item", "yasha", "common", durability=2)
        self.assertEqual(S.set_lock(p.pk, [a.pk, spare.pk], True), 2)
        with self.assertRaises(S.GameError):
            S.fuse(p.pk, a.pk, b.pk)
        with self.assertRaises(S.GameError):
            S.fuse_batch(p.pk, [[a.pk, b.pk]])
        with self.assertRaises(S.GameError):
            S.dismantle(p.pk, [a.pk, b.pk])
        target = give(p, "item", "butterfly", "epic", durability=1)
        with self.assertRaises(S.GameError):
            S.burn(p.pk, target.pk, spare.pk)                               # a carta queimada está travada
        p.refresh_from_db()
        self.assertEqual(p.fragments, 100)
        self.assertEqual(Card.objects.filter(owner=p).count(), 4)

    def test_unlock_releases_the_card_and_lock_does_not_touch_decks_or_the_target_of_a_burn(self):
        p = make_player(fragments=100)
        a, b = give(p, "item", "butterfly"), give(p, "item", "butterfly")
        S.set_lock(p.pk, [a.pk, b.pk], True)
        S.set_lock(p.pk, [a.pk, b.pk], False)
        self.assertEqual(S.fuse(p.pk, a.pk, b.pk).rarity, "rare")
        target = give(p, "item", "butterfly", "epic", durability=1)
        spare = give(p, "item", "yasha", "common", durability=2)
        S.set_lock(p.pk, [target.pk], True)                                  # o alvo travado ainda pode ser reparado
        self.assertEqual(S.burn(p.pk, target.pk, spare.pk), 2)

    def test_lock_rejects_other_players_cards_and_empty_requests(self):
        p, q = make_player(), make_player("bia")
        mine, theirs = give(p, "hero", "lion"), give(q, "hero", "lion")
        for ids in ([], [theirs.pk], [mine.pk, theirs.pk], [mine.pk, mine.pk]):
            with self.assertRaises(S.GameError):
                S.set_lock(p.pk, ids, True)
        theirs.refresh_from_db()
        self.assertFalse(theirs.locked)

    def test_lock_and_batch_endpoints(self):
        p = make_player(fragments=100, perks=["fuse_batch"])
        a1, a2 = give(p, "hero", "lion"), give(p, "hero", "lion")
        c = Client()
        c.force_login(p.user)
        post = lambda url, body: c.post(url, json.dumps(body), content_type="application/json")
        r = post("/api/cards/lock", {"cards": [a1.pk], "locked": True})
        self.assertEqual((r.status_code, r.json()), (200, {"locked": True, "count": 1}))
        self.assertTrue(next(x for x in c.get("/api/collection").json() if x["id"] == a1.pk)["locked"])
        r = post("/api/combat/fuse-batch", {"pairs": [[a1.pk, a2.pk]]})
        self.assertEqual(r.status_code, 400)                                  # travada
        post("/api/cards/lock", {"cards": [a1.pk], "locked": False})
        r = post("/api/combat/fuse-batch", {"pairs": [[a1.pk, a2.pk]]})
        self.assertEqual((r.status_code, r.json()[0]["rarity"]), (200, "rare"))
        self.assertEqual(c.get("/api/me").json()["prices"]["fuse_batch_max"], E.FUSE_BATCH_MAX)

    def test_burn_donates_remaining_durability(self):
        p = make_player()
        target = give(p, "item", "butterfly", "epic", durability=1)
        burned = give(p, "item", "yasha", "common", durability=2)
        self.assertEqual(S.burn(p.pk, target.pk, burned.pk), 2)
        target.refresh_from_db()
        self.assertEqual(target.durability, 3)
        self.assertFalse(Card.objects.filter(pk=burned.pk).exists())

    def test_repair(self):
        p = make_player(fragments=100)
        c = give(p, "item", "butterfly", "rare", durability=1)
        points = c.durability_max - 1                            # a faixa de durabilidade muda com a raridade
        self.assertEqual(S.repair(p.pk, c.pk), points * E.REPAIR_FRAGMENTS_PER_POINT)
        c.refresh_from_db()
        self.assertEqual(c.durability, c.durability_max)

    def test_cards_in_deck_are_protected(self):
        p = make_player(fragments=500)
        team, slots = full_deck_cards(p)
        S.save_deck(p.pk, "principal", "balanced", team, slots)
        with self.assertRaises(S.GameError):
            S.dismantle(p.pk, [slots[0]["hero"]])


class DeckTests(TestCase):
    def test_mid_items_round_trip_with_legacy_edits_and_validate_tier(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        mid = give(p, "item", "drum_of_endurance")
        slots[0]["mid_items"] = [mid.pk]
        deck = S.save_deck(p.pk, "principal", "balanced", team, slots)
        self.assertIn(mid.pk, deck.card_ids())
        self.assertEqual(S.deck_preview(p, deck)["build"][1]["mid_items"][0]["loja"], "fim do early")
        filled = S.fill_items(p, "balanced", deck.slots)
        self.assertTrue(all(mid.pk not in row["starting"] + row["items"] for row in filled))
        del slots[0]["mid_items"]
        deck = S.save_deck(p.pk, "renomeado", "balanced", team, slots, deck.pk)
        self.assertEqual(deck.slots[0]["mid_items"], [mid.pk])
        slots[0]["mid_items"] = [slots[0]["starting"][0]]
        with self.assertRaisesMessage(S.GameError, "mesma carta"):
            S.save_deck(p.pk, "dupla", "balanced", team, slots, deck.pk)
        slots[0]["mid_items"] = [give(p, "item", "kaya_and_sange").pk]
        with self.assertRaisesMessage(S.GameError, "lugar errado"):
            S.save_deck(p.pk, "fase errada", "balanced", team, slots, deck.pk)
        slots[0]["mid_items"] = []
        deck = S.save_deck(p.pk, "limpo", "balanced", team, slots, deck.pk)
        self.assertNotIn(mid.pk, deck.card_ids())

    def test_save_and_preview(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "gank_mid", team, slots)
        pv = S.deck_preview(p, d)
        self.assertIn("poder_efetivo", pv["potenciais"])
        self.assertEqual(pv["build"][1]["starting"][0]["loja"], "inicial")
        self.assertEqual(pv["reparo"]["cost"], 0)

    def test_rejects_same_hero_twice_and_same_card_twice(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        slots[1]["hero"] = give(p, "hero", S.Card.objects.get(pk=slots[0]["hero"]).card_id).pk
        with self.assertRaises(S.GameError):
            S.save_deck(p.pk, "x", "balanced", team, slots)
        team, slots = full_deck_cards(p, "liquid_ti7")
        slots[1]["items"].append(slots[0]["items"][0])
        with self.assertRaises(S.GameError):
            S.save_deck(p.pk, "x", "balanced", team, slots)

    def test_missing_pro_says_what_is_missing(self):
        # achado do playtest de 2026-11-30: pros vazios davam "a mesma carta duas vezes"
        p = make_player()
        team, slots = full_deck_cards(p)
        slots[0]["pro"] = None
        slots[2]["hero"] = None
        with self.assertRaisesMessage(S.GameError, "faltam: Pos 1: pro-player, Pos 3: herói"):
            S.save_deck(p.pk, "x", "balanced", team, slots)

    def test_rejects_card_in_wrong_place(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        slots[0]["items"][0] = slots[0]["starting"][0]       # inicial na lista de completos
        slots[0]["starting"] = slots[0]["starting"][1:]
        with self.assertRaises(S.GameError):
            S.save_deck(p.pk, "x", "balanced", team, slots)

    def test_other_players_cards_rejected(self):
        p, q = make_player(), make_player("bia")
        team, slots = full_deck_cards(q)
        with self.assertRaises(S.GameError):
            S.save_deck(p.pk, "x", "balanced", team, slots)



class DeckDraftPreviewTests(TestCase):
    """SPEC-DOTA86-009 fase 2: POST /api/decks/preview (prévia ao vivo sem salvar)."""

    def test_rascunho_completo_igual_ao_deck_salvo(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "gank_mid", team, slots)
        saved = S.deck_preview(p, d)
        draft = S.deck_draft_preview(p, "gank_mid", team, slots)
        self.assertTrue(draft["completo"])
        self.assertEqual(draft["potenciais"], saved["potenciais"])
        self.assertEqual(draft["build"], saved["build"])
        self.assertEqual(draft["lanes"][1]["sinergia"], "assinatura")        # full_deck_cards usa heróis assinatura
        self.assertEqual(set(draft["lanes"][1]["poder"]), set(R.PHASES))

    def test_rascunho_incompleto_mostra_build_das_lanes_com_heroi(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        slots[0]["pro"] = None            # lane 1 sem pro: build continua (não depende do pro)
        slots[2]["hero"] = None           # lane 3 sem herói: sem build
        pv = S.deck_draft_preview(p, "balanced", team, slots)
        self.assertFalse(pv["completo"])
        self.assertEqual(pv["faltam"], ["Pos 1: pro-player", "Pos 3: herói"])
        self.assertIn(1, pv["build"])
        self.assertNotIn(3, pv["build"])
        self.assertEqual(pv["build"][1]["starting"][0]["loja"], "inicial")

    def test_rascunho_valida_cartas_e_nao_salva(self):
        p, q = make_player(), make_player("bia")
        team, slots = full_deck_cards(q)
        with self.assertRaises(S.GameError):
            S.deck_draft_preview(p, "balanced", team, slots)
        team, slots = full_deck_cards(p)
        slots[0]["items"].append(slots[0]["starting"][0])                # inicial na lista de completos
        with self.assertRaises(S.GameError):
            S.deck_draft_preview(p, "balanced", team, slots)
        self.assertEqual(p.decks.count(), 0)

    def test_endpoint(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        c = Client()
        c.force_login(p.user)
        r = c.post("/api/decks/preview", json.dumps({"tactic": "farm_late", "team_card": team, "slots": slots}),
                   content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["completo"])
        self.assertIn("1", r.json()["lanes"])

class PveTests(TestCase):
    def test_battle_rewards_and_wear(self):
        p = make_player(pve_cleared=6)                        # Regional já aberto: gasta durabilidade
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        m = S.battle_pve(p.pk, d.pk, 6)
        self.assertTrue(Match.objects.filter(pk=m.pk).exists())
        p.refresh_from_db()
        expected = E.POINTS_WIN if m.won else E.POINTS_LOSS
        self.assertEqual(p.points, expected)
        self.assertEqual(p.full_reward_matches, 1)
        worn = set(m.rewards["worn_cards"])
        self.assertTrue(worn)                                 # a loja inicial sempre compra
        for c in Card.objects.filter(owner=p, kind="item", pk__in=d.card_ids()):
            full = c.durability_max
            self.assertEqual(c.durability, full - 1 if c.pk in worn else full)
        self.assertTrue(any("LOJA inicial" in line for line in m.log))
        expected_word = "abates" if R.MATCH_ENGINE == "fights" else "rolagem"      # log de cada motor
        self.assertTrue(any(expected_word in line for line in m.log))

    def test_full_deck_beats_first_stage_mostly(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        wins = sum(S.battle_pve(p.pk, d.pk, 1).won for _ in range(10))
        self.assertGreaterEqual(wins, 8)

    def test_daily_cap_reduces_rewards(self):
        p = make_player(full_reward_matches=E.DAILY_FULL_REWARD_MATCHES)
        p.day = S.timezone.localdate()
        p.save()
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        m = S.battle_pve(p.pk, d.pk, 1)
        self.assertFalse(m.rewards["full_reward"])
        base = E.POINTS_WIN if m.won else E.POINTS_LOSS
        self.assertEqual(m.rewards["points"], round(base * E.AFTER_CAP_MULT))

    def test_auto_repair(self):
        p = make_player(fragments=1000, pve_cleared=6)
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        S.battle_pve(p.pk, d.pk, 6)
        q = S.auto_repair_quote(p, d)
        self.assertGreater(q["cost"], 0)
        with self.assertRaises(S.GameError):
            S.auto_repair(p.pk, d.pk, q["cost"] + 1)
        self.assertEqual(S.auto_repair(p.pk, d.pk, q["cost"]), q["cost"])
        self.assertEqual(S.auto_repair_quote(p, d)["cost"], 0)


class CircuitTests(TestCase):
    """M1.3: circuito PvE em escada (SPEC-DOTA86-005)."""

    def _deck(self, p):
        team, slots = full_deck_cards(p)
        return S.save_deck(p.pk, "principal", "balanced", team, slots)

    def _win(self, p, d, stage, tries=30):
        for _ in range(tries):
            m = S.battle_pve(p.pk, d.pk, stage)
            if m.won:
                return m
        self.fail(f"deck completo não venceu a etapa {stage} em {tries} partidas")

    def test_locked_stages(self):
        p = make_player()
        d = self._deck(p)
        for bad in (0, 2, pve.STAGE_COUNT + 1):
            with self.assertRaises(S.GameError):
                S.battle_pve(p.pk, d.pk, bad)

    def test_first_clear_once_and_unlocks_next(self):
        p = make_player()
        d = self._deck(p)
        m = self._win(p, d, 1)
        fp, ff = E.PVE_FIRST_CLEAR[1]
        self.assertEqual(m.rewards["first_clear"], {"points": fp, "fragments": ff})
        self.assertEqual(m.stage, 1)
        p.refresh_from_db()
        self.assertEqual(p.pve_cleared, 1)
        self.assertEqual(Ledger.objects.filter(player=p, action="pve_first_clear").count(), 1)
        again = self._win(p, d, 1)                           # repetir a etapa não paga de novo
        self.assertNotIn("first_clear", again.rewards)
        self.assertEqual(Ledger.objects.filter(player=p, action="pve_first_clear").count(), 1)
        S.battle_pve(p.pk, d.pk, 2)                          # a etapa 2 abriu

    def test_circuit_clear_opens_chests(self):
        p = make_player(pve_cleared=4)
        d = self._deck(p)
        before = p.cards.count()
        m = self._win(p, d, 5)
        chests, cf = E.PVE_CIRCUIT_CLEAR[1]
        cc = m.rewards["circuit_clear"]
        self.assertEqual((cc["chests"], cc["fragments"]), (chests, cf))
        self.assertEqual(len(cc["cards"]), chests * E.CHEST_CARDS)
        self.assertEqual(p.cards.count(), before + chests * E.CHEST_CARDS)
        p.refresh_from_db()
        self.assertEqual(p.pve_cleared, 5)
        self.assertTrue(Ledger.objects.filter(player=p, action="pve_circuit_clear").exists())

    def test_wear_follows_no_wear_circuits(self):
        p = make_player(pve_cleared=6)
        d = self._deck(p)
        tutorial = S.battle_pve(p.pk, d.pk, 1)
        regional = S.battle_pve(p.pk, d.pk, 6)
        self.assertEqual(bool(tutorial.rewards["worn_cards"]), 1 not in R.PVE_NO_WEAR_CIRCUITS)
        self.assertTrue(regional.rewards["worn_cards"])

    def test_fragments_follow_daily_cap(self):
        p = make_player(full_reward_matches=E.DAILY_FULL_REWARD_MATCHES, pve_cleared=1)
        p.day = S.timezone.localdate()
        p.save()
        d = self._deck(p)
        m = self._win(p, d, 1)
        self.assertLessEqual(m.rewards["fragments"],
                             round((E.FRAGMENTS_WIN + E.FRAGMENTS_THRONE_BONUS) * E.AFTER_CAP_MULT))

    def test_autofill_builds_valid_deck_for_new_players(self):
        for n in range(10):
            p = open_pack(make_player(f"auto{n}"))
            fill = S.autofill_deck(p)
            d = S.save_deck(p.pk, "auto", fill["tactic"], fill["team_card"], fill["slots"])
            self.assertEqual(len(d.slots), 5)
            self.assertTrue(all(s["starting"] or s["items"] for s in d.slots))   # item em toda lane

    def test_new_player_clears_amateur_circuit(self):
        """Critério do M1 em miniatura: jogador novo, deck automático, fecha o Amador (seed fixa)."""
        import random
        old = S._rng
        S._rng = random.Random(86)
        try:
            p = open_pack(make_player("novato"))
            fill = S.autofill_deck(p)
            d = S.save_deck(p.pk, "auto", fill["tactic"], fill["team_card"], fill["slots"])
            last = len(pve.CIRCUITS[0].stages)
            for played in range(1, 21):
                S.battle_pve(p.pk, d.pk, Player.objects.get(pk=p.pk).pve_cleared + 1)
                if Player.objects.get(pk=p.pk).pve_cleared >= last:
                    break
            self.assertEqual(Player.objects.get(pk=p.pk).pve_cleared, last)
            self.assertLessEqual(played, 12)
        finally:
            S._rng = old

    def test_circuits_view(self):
        p = open_pack(make_player(pve_cleared=2))
        data = S.circuits(p)
        self.assertEqual(data["total"], pve.STAGE_COUNT)
        stages = [s for c in data["circuits"] for s in c["stages"]]
        self.assertEqual([s["status"] for s in stages[:4]], ["cleared", "cleared", "next", "locked"])
        c = Client()
        c.force_login(p.user)
        r = c.get("/api/pve/circuits")
        self.assertEqual(r.status_code, 200)
        r = c.post("/api/decks/autofill", "{}", content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(r.json()["slots"]), 5)


class ForgeTests(TestCase):
    """PLAN-DOTA86-005: descobrir no baú, forjar a cópia."""

    def _cheap_item(self):
        cat = S.catalog()
        return next(i for i in sorted(cat.items) if S.forge_price(i) is not None)

    def test_starter_items_are_discovered(self):
        p = make_player()
        owned = set(p.cards.filter(kind="item").values_list("card_id", flat=True))
        self.assertEqual(set(p.discoveries.values_list("item_id", flat=True)), owned)

    def test_forge_needs_discovery_and_respects_daily_cap(self):
        p = open_pack(make_player())
        found = set(p.discoveries.values_list("item_id", flat=True))
        unknown = next(i for i in sorted(S.catalog().items) if i not in found and S.forge_price(i) is not None)
        with self.assertRaises(S.GameError):
            S.forge(p.pk, unknown)
        item = self._cheap_item()
        give(p, "item", item)
        cards = [S.forge(p.pk, item) for _ in range(E.DAILY_FORGES)]
        for c in cards:
            self.assertTrue(c.forged)
            self.assertEqual((c.rarity, c.durability, c.durability_max), ("common",) + (R.RARITY_DURABILITY["common"],) * 2)
        with self.assertRaises(S.GameError):
            S.forge(p.pk, item)
        self.assertEqual(Ledger.objects.filter(player=p, action="forge").count(), E.DAILY_FORGES)

    def test_only_rare_base_items_are_forgeable(self):
        p = make_player()
        for tier, rarity in [("initial", "common"), ("complete", "common"),
                             ("complete", "epic"), ("complete", "legendary")]:
            with self.subTest(tier=tier, rarity=rarity):
                item = next(i for i, row in S.catalog().items.items()
                            if row.tier == tier and row.required_rarity == rarity)
                give(p, "item", item, "legendary")
                with self.assertRaisesMessage(S.GameError, "raridade-base Rara"):
                    S.forge(p.pk, item)

    def test_forged_copies_cannot_fuse_or_dismantle_but_can_burn(self):
        p = make_player(fragments=500)
        item = self._cheap_item()
        give(p, "item", item)
        a = S.forge(p.pk, item)                                   # 1 forja por dia
        b = S._new_card(p, "item", item, "common", forged=True)
        with self.assertRaises(S.GameError):
            S.fuse(p.pk, a.pk, b.pk)
        with self.assertRaises(S.GameError):
            S.dismantle(p.pk, [a.pk])
        target = give(p, "item", item, durability=1)
        a.refresh_from_db()
        self.assertEqual(S.burn(p.pk, target.pk, a.pk), min(target.durability_max, 1 + a.durability) - 1)

    def test_forged_copy_does_not_count_as_discovery(self):
        p = make_player()
        item = self._cheap_item()
        p.discoveries.all().delete()
        S._new_card(p, "item", item, "common", forged=True)
        self.assertFalse(p.discoveries.filter(item_id=item).exists())

    def test_forge_api(self):
        p = make_player()
        item = self._cheap_item()
        give(p, "item", item)
        c = Client()
        c.force_login(p.user)
        state = c.get("/api/combat/forge").json()
        self.assertEqual(state["cap"], E.DAILY_FORGES)
        self.assertTrue(any(x["item_id"] == item and x["owned"] and x["forgeable"] for x in state["items"]))
        r = c.post("/api/combat/forge", json.dumps({"item_id": item}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["forged"])
        self.assertEqual(c.get("/api/me").json()["today"]["forges"], 1)

    def test_forge_favorites_uses_daily_quota_and_skips_ineligible_items(self):
        p = make_player(subscriber=True)
        rare, other, missing = [i for i in S.catalog().items if S.forge_price(i) == 0][:3]
        common = next(i for i, row in S.catalog().items.items() if row.required_rarity == "common")
        for item in (rare, other, common):
            give(p, "item", item)
        c = Client()
        c.force_login(p.user)

        def favorite(item, selected=True):
            return c.post("/api/combat/favorite-item", {"item_id": item, "favorite": selected},
                          content_type="application/json")

        self.assertEqual(favorite(missing).status_code, 400)
        for item in (common, other, rare, other):
            self.assertEqual(favorite(item).status_code, 200)
        self.assertEqual(c.get("/api/combat/forge").json()["favorite_items"], [common, other, rare])
        r = c.post("/api/combat/forge-favorites", {}, content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual([card["card_id"] for card in r.json()["cards"]], [other, rare])
        self.assertEqual(c.post("/api/combat/forge-favorites", {}, content_type="application/json").status_code, 400)
        self.assertEqual(p.cards.filter(forged=True).count(), 2)
        self.assertEqual(favorite(other, False).json()["favorite_items"], [common, rare])


class PityTests(TestCase):
    """PLAN-DOTA86-019 B-002: sorte acumulada. O sorteio é fixado com `mock` para o teste não depender de sorte."""

    def _plain(self):
        from unittest import mock
        return mock.patch.object(E, "draw_chest_slots", lambda rng, n=E.CHEST_CARDS: [("hero", "common")] * n)

    @mock.patch.object(E, "CHEST_BONUS_RATE", 0)
    def test_guarantee_becomes_the_first_card_of_the_next_chest_only(self):
        p = make_player(points=1000, pity_epic=E.PITY["epic"])
        with self._plain():
            cards = S.open_chest(p.pk, "paid")
        self.assertEqual([c.rarity for c in cards], ["epic"] + ["common"] * (E.SHOP_CHEST_CARDS - 1))
        p.refresh_from_db()
        self.assertEqual((p.pity_epic, p.pity_legendary), (E.SHOP_CHEST_CARDS - 1, E.SHOP_CHEST_CARDS))
        entry = Ledger.objects.filter(player=p, action="chest_paid").latest("pk")
        self.assertEqual(entry.detail.get("pity"), "epic")

    def test_legendary_guarantee_has_priority_and_resets_both_counters(self):
        p = make_player(points=1000, pity_epic=E.PITY["epic"] + 5, pity_legendary=E.PITY["legendary"])
        with self._plain():
            cards = S.open_chest(p.pk, "paid")
        self.assertEqual(cards[0].rarity, "legendary")
        p.refresh_from_db()
        self.assertEqual((p.pity_epic, p.pity_legendary), (E.SHOP_CHEST_CARDS - 1, E.SHOP_CHEST_CARDS - 1))

    def test_counters_grow_with_chest_cards_and_reset_on_a_natural_hit(self):
        from unittest import mock
        p = make_player(points=1000)
        with self._plain():
            S.open_chest(p.pk, "paid")
            S.open_chest(p.pk, "free")
        p.refresh_from_db()
        self.assertEqual((p.pity_epic, p.pity_legendary), (2 * E.SHOP_CHEST_CARDS, 2 * E.SHOP_CHEST_CARDS))
        with mock.patch.object(E, "draw_chest_slots", lambda rng, n=E.CHEST_CARDS: [("hero", "epic")] + [("hero", "common")] * (n - 1)):
            S.open_chest(p.pk, "paid")
        p.refresh_from_db()
        self.assertEqual((p.pity_epic, p.pity_legendary), (E.SHOP_CHEST_CARDS - 1, 3 * E.SHOP_CHEST_CARDS))

    def test_themed_chest_counts_and_carries_the_guarantee(self):
        from unittest import mock
        p = make_player(points=1000, pity_epic=E.PITY["epic"])
        with mock.patch.object(E, "draw_rarity", lambda rng, kind=None: "common"):
            cards = S.open_chest(p.pk, "themed", theme="heroes")
        self.assertEqual([c.rarity for c in cards], ["epic"] + ["common"] * (E.THEMED_CHEST_CARDS - 1))

    def test_starter_pack_single_card_and_forge_do_not_count(self):
        p = open_pack(make_player(points=1000), complete=False)
        self.assertEqual((p.pity_epic, p.pity_legendary), (0, 0))               # pacote inicial fora da conta
        S.buy_single(p.pk, "hero", "lion")
        p.refresh_from_db()
        self.assertEqual((p.pity_epic, p.pity_legendary), (0, 0))

    @mock.patch.object(E, "CHEST_BONUS_RATE", 0)
    def test_switch_off_makes_a_plain_chest(self):
        p = make_player(points=1000, pity_epic=10 ** 6)
        E.PITY_ENABLED = False
        try:
            with self._plain():
                cards = S.open_chest(p.pk, "paid")
        finally:
            E.PITY_ENABLED = True
        self.assertEqual({c.rarity for c in cards}, {"common"})

    def test_me_reports_the_counters(self):
        p = make_player(pity_epic=12, pity_legendary=E.PITY["legendary"] + 30)
        c = Client()
        c.force_login(p.user)
        me = c.get("/api/me").json()["pity"]
        self.assertEqual(me["epic"], {"have": 12, "need": E.PITY["epic"], "due": False})
        self.assertEqual(me["legendary"], {"have": E.PITY["legendary"], "need": E.PITY["legendary"], "due": True})
        self.assertTrue(me["enabled"])


class VipTests(TestCase):
    """PLAN-DOTA86-007: VIP progride ~1,5× (só progressão; a partida é a mesma)."""

    def _deck(self, p):
        team, slots = full_deck_cards(p)
        return S.save_deck(p.pk, "principal", "balanced", team, slots)

    def test_vip_rewards_are_150_percent(self):
        free, vip = make_player("gratis", pve_cleared=1), make_player("vip", subscriber=True, pve_cleared=1)
        for p in (free, vip):
            p.refresh_from_db()
            m = S.battle_pve(p.pk, self._deck(p).pk, 1)
            base = E.POINTS_WIN if m.won else E.POINTS_LOSS
            expected = round(base * (E.VIP_REWARD_MULT if p.is_subscriber else 1.0))
            self.assertEqual(m.rewards["points"], expected)
            self.assertEqual(m.rewards["vip"], p.is_subscriber)
            self.assertEqual("vip_would_get" in m.rewards, not p.is_subscriber)

    def test_vip_limits(self):
        vip = make_player("vip", subscriber=True)
        for _ in range(E.DAILY_LIMITS["vip"]["free_chests"]):
            S.open_chest(vip.pk, "free")
        with self.assertRaises(S.GameError):
            S.open_chest(vip.pk, "free")
        vip.refresh_from_db()
        item = next(i for i in S.catalog().items if S.forge_price(i) is not None)
        give(vip, "item", item)
        for _ in range(E.DAILY_LIMITS["vip"]["forges"]):
            S.forge(vip.pk, item)
        with self.assertRaises(S.GameError):
            S.forge(vip.pk, item)
        self.assertGreater(E.DAILY_LIMITS["vip"]["full_reward_matches"], E.DAILY_LIMITS["free"]["full_reward_matches"])

    def test_vip_full_reward_cap_is_higher(self):
        vip = make_player("vip", subscriber=True, full_reward_matches=E.DAILY_LIMITS["free"]["full_reward_matches"],
                          pve_cleared=1)
        vip.day = S.timezone.localdate()
        vip.save()
        m = S.battle_pve(vip.pk, self._deck(vip).pk, 1)
        self.assertTrue(m.rewards["full_reward"])          # o gratuito já estaria no limite

    def test_trial_once_after_amateur_circuit(self):
        p = make_player(pve_cleared=4)
        d = self._deck(p)
        last = len(pve.CIRCUITS[0].stages)
        for _ in range(30):
            m = S.battle_pve(p.pk, d.pk, last)
            if m.won:
                break
        self.assertEqual(m.rewards.get("vip_trial_days"), E.VIP_TRIAL_DAYS)
        p.refresh_from_db()
        self.assertTrue(p.is_subscriber and p.vip_trial_used)
        until = p.subscriber_until
        p.pve_cleared = 4                                     # mesmo repetindo o fecho, a cortesia não volta
        p.save()
        for _ in range(30):
            m = S.battle_pve(p.pk, d.pk, last)
            if m.won:
                break
        self.assertNotIn("vip_trial_days", m.rewards)
        p.refresh_from_db()
        self.assertEqual(p.subscriber_until, until)

    def test_me_shows_vip_offer(self):
        p = make_player()
        c = Client()
        c.force_login(p.user)
        me = c.get("/api/me").json()
        self.assertFalse(me["vip"])
        self.assertEqual(me["vip_offer"]["reward_mult"], E.VIP_REWARD_MULT)
        self.assertEqual(me["vip_offer"]["price"], 3)


class XpTests(TestCase):
    def test_level_curve(self):
        self.assertEqual(E.level_from_xp(0), 1)
        self.assertEqual(E.level_from_xp(49), 1)
        self.assertEqual(E.level_from_xp(50), 2)
        self.assertEqual(E.level_from_xp(150), 3)
        self.assertEqual(E.level_from_xp(9500), 20)
        self.assertEqual(E.level_from_xp(10**6), 20)

    def test_battle_gives_xp_to_all_pros(self):
        p = make_player()
        team, slots = full_deck_cards(p)
        d = S.save_deck(p.pk, "principal", "balanced", team, slots)
        m = S.battle_pve(p.pk, d.pk, 1)
        for s in slots:
            self.assertEqual(Card.objects.get(pk=s["pro"]).xp, m.rewards["pro_xp"])

    def test_training(self):
        p = make_player(fragments=200)
        pro = give(p, "pro", "dendi_navi_ti1", "epic")
        r = S.train(p.pk, pro.pk, 10)
        self.assertEqual(r, {"xp": 50, "level": 2})
        with self.assertRaises(S.GameError):
            S.train(p.pk, pro.pk, E.DAILY_TRAINING_XP // E.TRAINING_XP_PER_FRAGMENT)
        with self.assertRaises(S.GameError):
            S.train(p.pk, give(p, "hero", "lion").pk, 1)

    def test_level_cap_applies_in_combat_not_in_storage(self):
        p = make_player(fragments=0)
        pro = give(p, "pro", "dendi_navi_ti1", "common")     # requisito épica → teto 10
        S._add_xp(pro, 9500)
        self.assertEqual(pro.level, 20)                      # progresso guardado


# Estes testes usam o login de desenvolvimento e a origem do Vite: valem como no ambiente local (DEBUG=1), mesmo quando a
# suíte roda com DJANGO_DEBUG=0 (B-D0). O login de dev desligado em produção está em test_prod.py.
@override_settings(DOTA86_DEV_LOGIN=True, CSRF_TRUSTED_ORIGINS=["http://127.0.0.1:5173"],
                   CSRF_COOKIE_SECURE=False, SESSION_COOKIE_SECURE=False)
class ApiSmokeTests(TestCase):
    def test_dev_login_me_collection_and_errors(self):
        c = Client()
        self.assertEqual(c.get("/api/me").status_code, 401)
        r = c.post("/api/auth/dev-login", json.dumps({"username": "ana"}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        me = c.get("/api/me").json()
        self.assertEqual(me["points"], E.STARTER_KIT_POINTS)                 # kit do colecionador (PLAN-013 D2)
        self.assertEqual(c.get("/api/collection").json(), [])             # nasce sem cartas (PLAN-012)
        for _ in range(E.STARTER_CHESTS):
            self.assertEqual(c.post("/api/shop/chest", json.dumps({"source": "starter"}),
                                    content_type="application/json").status_code, 200)
        self.assertEqual(len(c.get("/api/collection").json()), E.STARTER_CHESTS * E.CHEST_CARDS)
        for _ in range(E.STARTER_KIT_POINTS // E.CHEST_PRICE):      # o kit paga alguns baús (PLAN-013 D2)
            r = c.post("/api/shop/chest", json.dumps({"source": "paid"}), content_type="application/json")
            self.assertEqual(r.status_code, 200)
        r = c.post("/api/shop/chest", json.dumps({"source": "paid"}), content_type="application/json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("Pontos insuficientes", r.json()["error"])
        self.assertEqual(c.get("/api/catalog").json()["rarities"], list(R.RARITIES))
        self.assertEqual(c.get("/api/matches").json(), [])

    def test_browser_origin_passes_csrf(self):
        # achado do playtest de 2026-11-30: o navegador manda Origin do front (:5173) e o POST dava 403
        c = Client(enforce_csrf_checks=True)
        c.get("/api/auth/mode")
        token = c.cookies["csrftoken"].value
        r = c.post("/api/auth/dev-login", json.dumps({"username": "ana"}), content_type="application/json",
                   HTTP_X_CSRFTOKEN=token, HTTP_ORIGIN="http://127.0.0.1:5173", HTTP_HOST="api:8000")
        self.assertEqual(r.status_code, 200)


class CardArtTests(TestCase):
    """PLAN-DOTA86-009 C3: chave da arte oficial e art_key no catálogo."""

    def _catalog(self):
        c = Client()
        c.force_login(make_player("arte").user)
        r = c.get("/api/catalog")
        self.assertEqual(r.status_code, 200)
        return r.json()

    def test_padrao_e_procedural(self):
        with self.settings(DOTA86_ART="procedural"):
            self.assertEqual(self._catalog()["art"], "procedural")

    def test_chave_official_chega_ao_front(self):
        with self.settings(DOTA86_ART="official"):
            self.assertEqual(self._catalog()["art"], "official")

    def test_art_key_de_heroi_item_e_time_pro_nunca(self):
        cat = self._catalog()
        self.assertTrue(all(h["art_key"] for h in cat["heroes"]))
        self.assertTrue(all(i["art_key"] for i in cat["items"]))
        # decisão do dono (2026-12-01): foto original do pro enquanto o jogo estiver em testes (atrás da chave)
        # PLAN-DOTA86-025 (regra de cobertura): quem não tem foto entra assim mesmo e usa o monograma; os 60 originais têm foto
        self.assertGreaterEqual(sum(1 for x in cat["pros"] if x["art_key"]), 60)
        # PLAN-DOTA86-015 (decisão do dono): time com logo original (atrás da chave) e as duas cores originais
        self.assertTrue(all(len(t["colors"]) in (0, 2) for t in cat["teams"]))
        self.assertGreaterEqual(sum(1 for t in cat["teams"] if len(t["colors"]) == 2), 12)
        logos = {t["id"] for t in cat["teams"] if t["art_key"]}
        self.assertGreaterEqual(len(logos), 11)
        self.assertNotIn("aurora_2026", logos)      # logo com patrocinador de apostas: fica com o brasão gerado



class TrainingPreviewTests(TestCase):
    """SPEC-DOTA86-009 fase 5: a coleção informa o treino do dia do pro (prévia na Oficina)."""

    def test_trained_today_vem_na_colecao_e_zera_no_dia_seguinte(self):
        p = make_player(fragments=100)
        pro = give(p, "pro", next(iter(S.catalog().pros)), "epic")
        S.train(p.pk, pro.pk, 10)
        c = Client()
        c.force_login(p.user)
        row = next(x for x in c.get("/api/collection").json() if x["id"] == pro.pk)
        self.assertEqual(row["trained_today"], 10 * E.TRAINING_XP_PER_FRAGMENT)
        pro.refresh_from_db()
        pro.trained_day = pro.trained_day.replace(year=pro.trained_day.year - 1)
        pro.save()
        row = next(x for x in c.get("/api/collection").json() if x["id"] == pro.pk)
        self.assertEqual(row["trained_today"], 0)


class GuideTests(TestCase):
    """SPEC-DOTA86-011 G2: o estado "Feita" vem do servidor (GT4); convite no 1º acesso (GT1)."""
    def client_for(self, p):
        c = Client()
        c.force_login(p.user)
        return c

    def test_new_player_gets_invite_and_starts_at_the_pack(self):
        p = make_player()
        g = self.client_for(p).get("/api/guide").json()
        from . import guide as G
        self.assertEqual(set(g["done"]), set(G.TASK_IDS))
        self.assertFalse(any(g["done"].values()))
        self.assertTrue(g["invite"])
        self.assertEqual(g["next"], "open-starter")
        self.assertEqual(g["count"], {"done": 0, "total": len(G.CORE_TASK_IDS)})

    def test_dismiss_invite_is_persistent(self):
        p = make_player()
        c = self.client_for(p)
        r = c.post("/api/guide", json.dumps({"dismiss": "invite"}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertFalse(r.json()["invite"])
        self.assertFalse(c.get("/api/guide").json()["invite"])
        self.assertEqual(c.post("/api/guide", json.dumps({"dismiss": "x"}), content_type="application/json").status_code, 400)
        self.assertEqual(c.post("/api/guide", json.dumps({"seen": "x"}), content_type="application/json").status_code, 400)
        self.assertEqual(c.post("/api/guide", "{}", content_type="application/json").status_code, 400)

    def test_done_follows_the_game_state(self):
        from . import guide as G
        p = open_pack(make_player("trilha", fragments=500))
        d = G.progress(p)["done"]
        self.assertTrue(d["open-starter"])
        self.assertTrue(d["fill-deck"])              # open_pack tapou os buracos
        self.assertFalse(d["save-deck"])
        G.mark(p, seen="know-cards")
        item = next(i for i in S.catalog().items if S.forge_price(i) is not None)
        give(p, "item", item)
        S.forge(p.pk, item)
        fill = S.autofill_deck(p)
        deck = S.save_deck(p.pk, "auto", fill["tactic"], fill["team_card"], fill["slots"])
        S.battle_pve(p.pk, deck.pk, 1)
        S.open_chest(p.pk, "free")
        p.refresh_from_db()
        g = G.progress(p)
        for t in ("open-starter", "know-cards", "draft-deck", "fill-deck", "save-deck", "forge", "first-battle",
                  "free-chest"):
            self.assertTrue(g["done"][t], t)
        for t in ("fuse", "economy", "amateur", "arena", "repair", "train", "themed"):
            self.assertFalse(g["done"][t], t)
        self.assertEqual(g["next"], "amateur")
        self.assertFalse(g["invite"])
        self.assertTrue(g["deck"]["complete"])
        G.mark(p, seen="fuse")                      # fusão vista até o fim conta
        self.assertTrue(G.progress(p)["done"]["fuse"])

    def test_collector_reading_tasks_sets_and_requests(self):
        """PLAN-DOTA86-020: 'Completar coleções' e 'Pedir um personagem' são tarefas de leitura (feitas ao ver o roteiro)."""
        from . import guide as G
        p = make_player("leitor")
        self.assertIn("sets", G.TASK_IDS)
        self.assertIn("requests", G.TASK_IDS)
        self.assertEqual(G.TASK_IDS.index("sets"), G.TASK_IDS.index("economy") + 1)
        d = G.progress(p)["done"]
        self.assertFalse(d["sets"])
        self.assertFalse(d["requests"])
        c = self.client_for(p)
        for t in ("sets", "requests"):
            r = c.post("/api/guide", json.dumps({"seen": t}), content_type="application/json")
            self.assertEqual(r.status_code, 200, t)
            self.assertTrue(r.json()["done"][t], t)
        r = c.post("/api/guide", json.dumps({"seen": "sets"}), content_type="application/json")   # idempotente
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["count"]["total"], len(G.active_ids(p)))

    def test_old_account_without_pack_is_not_stuck(self):
        """Contas antigas (D2): pacote zerado e cartas na coleção contam como pacote aberto."""
        from . import guide as G
        p = make_player("antiga", starter_chests_left=0)
        give(p, "pro", next(iter(S.catalog().pros)))
        self.assertTrue(G.progress(p)["done"]["open-starter"])



class PlaytesterCasualTests(TestCase):
    """PLAN-DOTA86-011 / SPEC-DOTA86-012 PT0: partida casual não move nada da economia (PC2), guarda o "teria
    ganho" e o trace (PC3) e não conclui tarefa do guia (PC4)."""

    def setUp(self):
        self.p = open_pack(make_player("teste_pt", playtester=True, fragments=50, points=70))
        fill = S.autofill_deck(self.p)
        self.deck = S.save_deck(self.p.pk, "pt", fill["tactic"], fill["team_card"], fill["slots"])

    def snapshot(self):
        p = Player.objects.get(pk=self.p.pk)
        cards = {c.pk: (c.durability, c.xp, c.level) for c in p.cards.all()}
        return (p.points, p.fragments, p.full_reward_matches, p.pve_cleared, p.subscriber_until, p.vip_trial_used,
                p.cards.count(), cards)

    def test_casual_moves_nothing(self):
        before = self.snapshot()
        ledger_before = set(Ledger.objects.filter(player=self.p).values_list("pk", flat=True))
        for stage in (1, 5, 6, 10):        # Amador, fecho do Amador, Regional (com desgaste), fecho do Regional
            m = S.battle_pve(self.p.pk, self.deck.pk, stage)   # sem trava de etapa na conta playtester
            self.assertTrue(m.casual)
        self.assertEqual(self.snapshot(), before)
        new = Ledger.objects.filter(player=self.p).exclude(pk__in=ledger_before)
        self.assertEqual(set(new.values_list("action", flat=True)), {"playtest_match"})
        self.assertTrue(all(x.points_delta == 0 and x.fragments_delta == 0 for x in new))

    def test_would_get_and_trace(self):
        m = S.battle_pve(self.p.pk, self.deck.pk, 1)
        w = m.rewards["would_get"]
        self.assertGreater(w["points"], 0)
        self.assertGreater(w["pro_xp"], 0)
        self.assertEqual((m.rewards["points"], m.rewards["fragments"]), (0, 0))
        if m.won:
            self.assertIn("first_clear", w)
        types = {e["type"] for e in m.trace}
        self.assertTrue({"luta" if R.MATCH_ENGINE == "fights" else "duelo", "resultado"} <= types)
        c = Client()
        c.force_login(self.p.user)
        detail = c.get(f"/api/matches/{m.pk}").json()
        self.assertTrue(detail["casual"])
        self.assertTrue(detail["trace"])
        self.assertNotIn("trace", c.get("/api/matches").json()[0])

    def test_casual_does_not_complete_guide(self):
        from . import guide as G
        S.battle_pve(self.p.pk, self.deck.pk, 1)
        self.assertFalse(G.progress(Player.objects.get(pk=self.p.pk))["done"]["first-battle"])

    def test_normal_player_keeps_rules(self):
        p = open_pack(make_player("normal_pt"))
        fill = S.autofill_deck(p)
        d = S.save_deck(p.pk, "n", fill["tactic"], fill["team_card"], fill["slots"])
        with self.assertRaises(S.GameError):
            S.battle_pve(p.pk, d.pk, 6)                         # trava de etapa continua
        m = S.battle_pve(p.pk, d.pk, 1)
        self.assertFalse(m.casual)
        self.assertEqual(m.trace, [])
        self.assertGreater(Player.objects.get(pk=p.pk).points, 0)

    def test_dev_account_needs_debug(self):
        from django.test import override_settings
        from . import playtest
        req = type("R", (), {"user": self.p.user})()
        with override_settings(DEBUG=False):
            self.assertFalse(playtest.check(req, self.p))
        with override_settings(DEBUG=True):
            self.assertTrue(playtest.check(req, self.p))

    def test_dev_playtester_command(self):
        """Comando de dev da PT3: só com DEBUG, só contas novas, já marcadas como playtester."""
        from io import StringIO
        from django.core.management import call_command
        from django.core.management.base import CommandError
        from django.test import override_settings
        with override_settings(DEBUG=False), self.assertRaises(CommandError):
            call_command("dev_playtester", "pt_cmd_a", stdout=StringIO())
        self.assertFalse(get_user_model().objects.filter(username="pt_cmd_a").exists())
        with override_settings(DEBUG=True):
            call_command("dev_playtester", "pt_cmd_a", stdout=StringIO())
            self.assertTrue(Player.objects.get(user__username="pt_cmd_a").playtester)
            with self.assertRaises(CommandError):                   # nunca mexe em conta que já existe
                call_command("dev_playtester", self.p.user.username, stdout=StringIO())


def arm_defense(p, team="og_ti8"):
    """Defesa com um segundo conjunto de cartas, para o jogador poder atacar na Ranked (PLAN-DOTA86-067 D8)."""
    from . import pvp as P
    team_card, slots = full_deck_cards(p, team)
    deck = Deck.objects.create(owner=p, name="defesa", tactic="balanced", team_card_id=team_card, slots=slots)
    P.set_defense(p.pk, deck.pk)
    deck.delete()                                             # o retrato e as cartas reservadas continuam


class PvpTests(TestCase):
    """M2.2 (SPEC-DOTA86-008 §12): defesa congelada, lista, partida, limites, anti-abuso, Elo e replay."""

    @classmethod
    def setUpTestData(cls):
        from . import pvp as P
        P.bot_indexes()                                   # aquece o cache dos bots (uma vez por processo)

    def player_with_deck(self, name, team="og_ti8", **kw):
        kw.setdefault("pve_cleared", len(pve.CIRCUITS[0].stages))   # "Pronto para a Arena" (PLAN-013 D6)
        p = make_player(name, **kw)
        team_card, slots = full_deck_cards(p, team)
        d = S.save_deck(p.pk, "pvp", "balanced", team_card, slots)
        return Player.objects.get(pk=p.pk), d

    def setUp(self):
        from . import pvp as P
        self.P = P
        self.a, self.da = self.player_with_deck("atacante")
        arm_defense(self.a)
        self.b, self.db = self.player_with_deck("defensor")
        P.set_defense(self.b.pk, self.db.pk)

    def offer(self, p, deck, refresh=False):
        return self.P.opponents(p.pk, deck.pk, refresh=refresh)

    def human(self, offer):
        return next(o for o in offer["opponents"] if o["kind"] == "human")

    def test_defense_is_frozen(self):
        d = self.P.set_defense(self.a.pk, self.da.pk)
        snap, idx = d.snapshot, d.index
        self.assertGreater(idx, 0)
        Card.objects.filter(owner=self.a, kind="item").update(durability=0, rarity="legendary")
        d.refresh_from_db()
        self.assertEqual((d.snapshot, d.index), (snap, idx))       # mudar a coleção não muda a defesa
        self.assertTrue(Ledger.objects.filter(player=self.a, action="pvp_defense_set").exists())

    def test_list_excludes_own_playtester_and_idle_and_fills_with_bots(self):
        from datetime import timedelta
        from django.utils import timezone
        from .models import DefenseDeck
        self.P.set_defense(self.a.pk, self.da.pk)
        c, dc = self.player_with_deck("playtester_def", playtester=True)
        self.P.set_defense(c.pk, dc.pk)
        e, de = self.player_with_deck("parado")
        self.P.set_defense(e.pk, de.pk)
        DefenseDeck.objects.filter(player=e).update(updated=timezone.now() - timedelta(days=20))
        o = self.offer(self.a, self.da)
        ids = [(x["kind"], x["id"]) for x in o["opponents"]]
        self.assertEqual(len(ids), 3)
        self.assertIn(("human", self.b.pk), ids)
        for pid in (self.a.pk, c.pk, e.pk):
            self.assertNotIn(("human", pid), ids)
        self.assertEqual(sum(k == "bot" for k, _ in ids), 2)          # bots completam a lista
        self.assertTrue(all({"team", "tactic", "heroes", "index", "name", "expected", "ranked"} <= set(x)
                            for x in o["opponents"]))
        self.assertTrue(all(0 <= x["expected"] <= 1 for x in o["opponents"]))

    def test_list_changes_at_most_once_per_hour(self):
        from datetime import timedelta
        from .models import Rating
        first = self.offer(self.a, self.da)
        self.assertEqual(self.offer(self.a, self.da)["opponents"], first["opponents"])
        with self.assertRaises(S.GameError):
            self.offer(self.a, self.da, refresh=True)
        r = Rating.objects.get(player=self.a)
        r.offer_at = r.offer_at - timedelta(hours=2)
        r.save()
        self.offer(self.a, self.da, refresh=True)                    # depois de 1 hora, pode trocar

    def test_battle_only_against_listed_and_defense_does_not_wear(self):
        o = self.offer(self.a, self.da)
        with self.assertRaises(S.GameError):
            self.P.battle(self.a.pk, self.da.pk, "human", 999999)
        before_def = dict(Card.objects.filter(owner=self.b).values_list("pk", "durability"))
        m = self.P.battle(self.a.pk, self.da.pk, "human", self.human(o)["id"])
        self.assertEqual(m.mode, "pvp")
        self.assertEqual(dict(Card.objects.filter(owner=self.b).values_list("pk", "durability")), before_def)
        self.assertTrue(m.rewards["worn_cards"])                     # o atacante gasta (D13)
        self.assertTrue(m.rewards["ranked"])
        self.assertTrue(Ledger.objects.filter(player=self.a, action="pvp_reward").exists())

    def test_shared_daily_limit_with_pve(self):
        cap = E.limits(False)["full_reward_matches"]
        from django.utils import timezone
        Player.objects.filter(pk=self.a.pk).update(full_reward_matches=cap, day=timezone.localdate())
        o = self.offer(self.a, self.da)
        m = self.P.battle(self.a.pk, self.da.pk, "human", self.human(o)["id"])
        self.assertFalse(m.rewards["full_reward"])                   # o limite é o mesmo do PvE
        self.assertEqual(Player.objects.get(pk=self.a.pk).full_reward_matches, cap + 1)

    def test_ranked_at_most_three_times_per_defender_and_elo_sums_zero(self):
        from .models import Rating
        o = self.offer(self.a, self.da)
        opp = self.human(o)["id"]
        for _ in range(E.PVP_RANKED_PER_DEFENDER):
            ra = Rating.objects.get(player=self.a).rating
            rb = Rating.objects.get_or_create(player=self.b)[0].rating
            m = self.P.battle(self.a.pk, self.da.pk, "human", opp)
            self.assertTrue(m.rewards["ranked"])
            da = Rating.objects.get(player=self.a).rating - ra
            db = Rating.objects.get(player=self.b).rating - rb
            self.assertAlmostEqual(da + db, 0, delta=0.11)           # Elo soma zero (arredondamento de 0,1)
        m = self.P.battle(self.a.pk, self.da.pk, "human", opp)
        self.assertFalse(m.rewards["ranked"])                        # 4ª no dia contra o mesmo defensor

    def test_bot_never_ranked(self):
        o = self.offer(self.a, self.da)
        bot = next(x for x in o["opponents"] if x["kind"] == "bot")
        m = self.P.battle(self.a.pk, self.da.pk, "bot", bot["id"])
        self.assertFalse(m.rewards["ranked"])
        self.assertNotIn("rating", m.rewards)

    def test_defense_win_pays_defender_with_daily_cap(self):
        from unittest.mock import patch
        from dota86.match import play_match as real
        from .models import Rating

        def lose(*args, **kw):
            res = real(*args, **kw)
            res.winner = "B"
            return res
        o = self.offer(self.a, self.da)
        with patch("game.pvp.play_match", side_effect=lose):
            self.P.battle(self.a.pk, self.da.pk, "human", self.human(o)["id"])
        b = Player.objects.get(pk=self.b.pk)
        self.assertEqual(b.points, E.PVP_DEFENSE_WIN_POINTS)
        self.assertTrue(Ledger.objects.filter(player=b, action="pvp_defense_reward").exists())
        r = Rating.objects.get(player=b)
        r.defense_paid_today = E.PVP_DEFENSE_DAILY
        r.save()
        c, dc = self.player_with_deck("atacante2")
        arm_defense(c)
        oc = self.offer(c, dc)
        with patch("game.pvp.play_match", side_effect=lose):
            self.P.battle(c.pk, dc.pk, "human", self.b.pk)
        self.assertEqual(Player.objects.get(pk=self.b.pk).points, E.PVP_DEFENSE_WIN_POINTS)   # teto do dia

    def test_replay_from_seed_and_snapshots(self):
        """MM2: os dois retratos e a seed guardados na partida reproduzem o mesmo log."""
        from dota86.match import play_match
        from dota86.snapshot import lineup_from_json
        o = self.offer(self.a, self.da)
        m = self.P.battle(self.a.pk, self.da.pk, "human", self.human(o)["id"])
        pvp = m.replay["pvp"]
        again = play_match(S.catalog(), lineup_from_json(pvp["attacker"]), lineup_from_json(pvp["defender_snapshot"]),
                           seed=m.seed)
        self.assertEqual(again.log, m.log)

    def test_playtester_challenge_is_casual_and_leaves_defender_alone(self):
        from .models import Rating
        Player.objects.filter(pk=self.a.pk).update(playtester=True)
        o = self.offer(self.a, self.da)
        b_before = (Player.objects.get(pk=self.b.pk).points, Rating.objects.get_or_create(player=self.b)[0].rating)
        a_points = Player.objects.get(pk=self.a.pk).points
        m = self.P.battle(self.a.pk, self.da.pk, "human", self.human(o)["id"])
        self.assertTrue(m.casual)
        self.assertFalse(m.rewards["ranked"])
        self.assertIn("would_get", m.rewards)
        self.assertEqual((Player.objects.get(pk=self.b.pk).points, Rating.objects.get(player=self.b).rating), b_before)
        self.assertEqual(Player.objects.get(pk=self.a.pk).points, a_points)

    def test_api_routes(self):
        c = Client()
        c.force_login(self.a.user)
        self.assertEqual(c.get("/api/pvp/opponents").json(), {"opponents": None})   # sem lista ainda: sem erro
        team_card, slots = full_deck_cards(self.a)             # defesa com outras cartas (PLAN-DOTA86-067)
        guard = Deck.objects.create(owner=self.a, name="guarda", tactic="balanced", team_card_id=team_card, slots=slots)
        r = c.put("/api/pvp/defense", json.dumps({"deck": guard.pk}), content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)
        self.assertEqual(c.get("/api/pvp/defense").json()["defense"]["deck"], guard.pk)
        o = c.get(f"/api/pvp/opponents?deck={self.da.pk}").json()
        self.assertEqual(len(o["opponents"]), 3)
        h = self.human(o)
        r = c.post("/api/pvp/battle", json.dumps({"deck": self.da.pk, "opponent": {"kind": "human", "id": h["id"]}}),
                   content_type="application/json")
        self.assertEqual(r.status_code, 200, r.content)
        rk = c.get("/api/pvp/ranking").json()
        self.assertTrue(any(x["me"] for x in rk["top"]))
        self.assertEqual(rk["me"]["pos"], next(x["pos"] for x in rk["top"] if x["me"]))
        bad = {"deck": self.da.pk, "opponent": {"kind": "x", "id": 1}}
        self.assertEqual(c.post("/api/pvp/battle", json.dumps(bad), content_type="application/json").status_code, 400)


class SandboxTests(TestCase):
    """SPEC-DOTA86-012 PT2. PS1: 403 sem permissão em toda rota. PS2: o sandbox não cria carta nem move moeda,
    ranking ou progresso. PS3: as regras de montagem são as do motor; exportar e importar dão o mesmo deck."""

    def setUp(self):
        from django.test import override_settings
        self.debug = override_settings(DEBUG=True)        # conta de dev só é playtester com DEBUG (PC1)
        self.debug.enable()
        self.addCleanup(self.debug.disable)
        self.p = open_pack(make_player("sandbox_pt", playtester=True, points=33, fragments=44))
        fill = S.autofill_deck(self.p)
        self.real = S.save_deck(self.p.pk, "real", fill["tactic"], fill["team_card"], fill["slots"])
        self.c = Client()
        self.c.force_login(self.p.user)

    def post(self, url, body, client=None):
        return (client or self.c).post(url, json.dumps(body), content_type="application/json")

    def bot_deck(self, stage=8):
        return self.post("/api/playtest/source", {"from": "bot", "stage": stage}).json()["deck"]

    def test_ps1_forbidden_without_permission(self):
        other = make_player("sem_permissao")
        c = Client()
        c.force_login(other.user)
        calls = [("get", "/api/playtest/decks", None), ("post", "/api/playtest/decks", {"deck": {}}),
                 ("get", "/api/playtest/decks/1", None), ("post", "/api/playtest/source", {"from": "bot", "stage": 1}),
                 ("post", "/api/playtest/preview", {"deck": {}}),
                 ("post", "/api/playtest/battle", {"a": {"bot": 1}, "b": {"bot": 1}})]
        for method, url, body in calls:
            r = c.get(url) if method == "get" else self.post(url, body, c)
            self.assertEqual(r.status_code, 403, url)
        from django.test import override_settings
        with override_settings(DEBUG=False):                       # sem DEBUG, conta de dev nunca é playtester
            self.assertEqual(self.c.get("/api/playtest/decks").status_code, 403)

    def test_ps2_sandbox_moves_nothing(self):
        before = (Player.objects.get(pk=self.p.pk).points, Player.objects.get(pk=self.p.pk).fragments,
                  Card.objects.count(), dict(Card.objects.filter(owner=self.p).values_list("pk", "durability")),
                  Player.objects.get(pk=self.p.pk).pve_cleared)
        legend = self.post("/api/playtest/source", {"from": "engine", "rarity": "legendary"}).json()["deck"]
        d = self.post("/api/playtest/decks", {"name": "lendário", "deck": legend}).json()
        for a, b in (({"sandbox": d["id"]}, {"bot": 20}), ({"deck": self.real.pk}, {"bot": 15}),
                     ({"sandbox": d["id"]}, {"sandbox": d["id"]})):
            r = self.post("/api/playtest/battle", {"a": a, "b": b})
            self.assertEqual(r.status_code, 200, r.content)
            self.assertTrue(r.json()["casual"])
        after = (Player.objects.get(pk=self.p.pk).points, Player.objects.get(pk=self.p.pk).fragments,
                 Card.objects.count(), dict(Card.objects.filter(owner=self.p).values_list("pk", "durability")),
                 Player.objects.get(pk=self.p.pk).pve_cleared)
        self.assertEqual(after, before)
        acts = set(Ledger.objects.filter(player=self.p).values_list("action", flat=True))
        self.assertFalse(acts & {"match_reward", "pve_first_clear", "pvp_reward", "pve_circuit_clear"})
        self.assertEqual(Match.objects.filter(owner=self.p, mode="playtest", casual=True).count(), 3)

    def test_ps3_engine_rules_and_roundtrip(self):
        deck = self.bot_deck()
        r = self.post("/api/playtest/decks", {"name": "bot 8", "deck": deck})
        self.assertEqual(r.status_code, 200, r.content)
        exported = self.c.get(f"/api/playtest/decks/{r.json()['id']}").json()["deck"]
        again = self.post("/api/playtest/decks", {"name": "importado", "deck": exported}).json()["deck"]
        self.assertEqual(again, exported)                            # exportar → importar: o mesmo deck
        import copy
        bad = []
        x = copy.deepcopy(deck); x["slots"][1]["hero"] = x["slots"][0]["hero"]; bad.append(x)       # herói repetido
        x = copy.deepcopy(deck); x["slots"][0]["items"].append(x["slots"][0]["starting"][0] if x["slots"][0]["starting"] else ["x", "common", 1]); bad.append(x)
        x = copy.deepcopy(deck); x["slots"][0]["level"] = 99; bad.append(x)                          # nível
        x = copy.deepcopy(deck); x["v"] = 9; bad.append(x)                                           # versão
        x = copy.deepcopy(deck); x["slots"][0]["pro"] = "nao_existe"; bad.append(x)
        x = copy.deepcopy(deck); del x["slots"][0]["hero"]; bad.append(x)
        for b in bad:
            r = self.post("/api/playtest/decks", {"name": "ruim", "deck": b})
            self.assertEqual(r.status_code, 400, b)

    def test_copy_real_deck_and_bot_and_engine_fill(self):
        real = self.post("/api/playtest/source", {"from": "deck", "id": self.real.pk}).json()["deck"]
        self.assertEqual(len(real["slots"]), 5)
        for rar in ("common", "legendary"):
            d = self.post("/api/playtest/source", {"from": "engine", "rarity": rar}).json()["deck"]
            self.assertTrue(all(s["hero_rarity"] == rar for s in d["slots"]))
        self.assertEqual(self.post("/api/playtest/source", {"from": "bot", "stage": 99}).status_code, 400)
        self.assertEqual(self.post("/api/playtest/source", {"from": "engine", "rarity": "x"}).status_code, 400)

    def test_seed_fixed_and_no_variance(self):
        bot = self.bot_deck(10)
        logs = [self.post("/api/playtest/battle", {"a": {"json": bot}, "b": {"bot": 10}, "seed": 123}).json()["log"]
                for _ in range(2)]
        self.assertEqual(logs[0], logs[1])                           # rejogar com a mesma seed
        m = self.post("/api/playtest/battle", {"a": {"json": bot}, "b": {"bot": 10}, "no_variance": True}).json()
        self.assertTrue(m["rewards"]["no_variance"])
        self.assertTrue(m["trace"])
        self.assertEqual(self.post("/api/playtest/battle", {"a": {"bot": 1}, "b": {"bot": 1}}).status_code, 400)

    def test_preview_and_limit(self):
        deck = self.bot_deck()
        pv = self.post("/api/playtest/preview", {"deck": deck, "index": True}).json()
        self.assertGreater(pv["poder_efetivo"], 0)
        self.assertIn("index", pv)
        self.assertEqual(set(pv["lanes"]), {"1", "2", "3", "4", "5"})
        from .models import SandboxDeck
        from . import sandbox as SB
        SandboxDeck.objects.bulk_create([SandboxDeck(owner=self.p, name=f"d{i}", deck=deck) for i in range(SB.MAX_DECKS)])
        self.assertEqual(self.post("/api/playtest/decks", {"name": "demais", "deck": deck}).status_code, 400)
        d = SandboxDeck.objects.filter(owner=self.p).first()
        self.assertEqual(self.c.delete(f"/api/playtest/decks/{d.pk}").status_code, 200)
        self.assertEqual(self.post("/api/playtest/decks", {"name": "cabe", "deck": deck}).status_code, 200)


class DurabilityRollTests(TestCase):
    """SPEC-DOTA86-015 DUR1 (DR5–DR7): máximo por carta."""

    def test_dr6_bau_sorteia_na_faixa(self):
        p = make_player()
        seen = set()
        for _ in range(E.STARTER_CHESTS):
            for c in S.open_chest(p.pk, "starter"):
                if c.kind == "item":
                    lo, hi = R.RARITY_DURABILITY_RANGE[c.rarity]
                    self.assertTrue(lo <= c.durability_max <= hi)
                    self.assertEqual(c.durability, c.durability_max)
                    seen.add(c.durability_max - lo)
                else:
                    self.assertIsNone(c.durability_max)
        self.assertGreater(len(seen), 1)                     # não é sempre o mesmo ponto da faixa

    def test_dr6_fusao_tem_piso(self):
        p = make_player(fragments=10_000)
        for _ in range(12):
            a = give(p, "item", "butterfly", durability_max=6)
            b = give(p, "item", "butterfly", durability_max=2)
            c = S.fuse(p.pk, a.pk, b.pk)
            self.assertTrue(6 <= c.durability_max <= 8)
        mv = Ledger.objects.filter(player=p, action="fuse").last()
        self.assertEqual(mv.detail["durability_floor"], 6)

    def test_dr7_reparo_e_queima_pelo_maximo_da_carta(self):
        p = make_player(fragments=100)
        c = give(p, "item", "butterfly", "common", durability_max=4, durability=1)
        points = c.durability_max - 1                            # a faixa de durabilidade muda com a raridade
        self.assertEqual(S.repair(p.pk, c.pk), points * E.REPAIR_FRAGMENTS_PER_POINT)
        c.refresh_from_db()
        self.assertEqual(c.durability, c.durability_max)
        low = give(p, "item", "yasha", "common", durability_max=2, durability=0)
        fodder = give(p, "item", "daedalus", "epic", durability_max=8)
        self.assertEqual(S.burn(p.pk, low.pk, fodder.pk), 2)

    def test_card_json_traz_maximo_e_faixa(self):
        from .views import card_json
        p = make_player()
        d = card_json(give(p, "item", "butterfly", "rare", durability_max=5))
        self.assertEqual((d["durability_max"], d["durability_range"]), (5, [5, 8]))
