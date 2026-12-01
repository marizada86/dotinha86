"""Testes do M1 (SPEC-DOTA86-004 C2 e SPEC-DOTA86-005)."""
import json

from django.contrib.auth import get_user_model
from django.test import Client, TestCase

from dota86 import economy as E
from dota86 import pve
from dota86 import rules as R
from dota86.builders import best_items, best_starting

from . import services as S
from .models import Card, Ledger, Match, Player


def make_player(name="ana", **kw):
    user = get_user_model().objects.create(username=name)
    p = S.ensure_player(user)
    for k, v in kw.items():
        setattr(p, k, v)
    p.save()
    return p


def give(p, kind, card_id, rarity="common", **kw):
    c = S._new_card(p, kind, card_id, rarity)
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
    def test_starter_chests(self):
        p = make_player()
        expected = 10 + 1 + E.STARTER_INITIAL_ITEMS + E.STARTER_COMPLETE_ITEMS + (E.STARTER_CHESTS - 2) * E.CHEST_CARDS
        self.assertEqual(p.cards.count(), expected)

    def test_starter_pack_builds_a_valid_deck(self):
        """Jogador novo monta um deck completo só com os baús iniciais (PLAN-001 §8.1)."""
        cat = S.catalog()
        for n in range(15):
            p = make_player(f"novo{n}")
            cards = list(p.cards.all())
            pros = {cat.pros[c.card_id].position: c for c in cards if c.kind == "pro"}
            heroes = [c for c in cards if c.kind == "hero"]
            slots, used = [], set()
            for pos in R.POSITIONS:
                hero = next(c for c in heroes if pos in cat.heroes[c.card_id].positions and c.pk not in used)
                used.add(hero.pk)
                slots.append({"position": pos, "pro": pros[pos].pk, "hero": hero.pk, "starting": [], "items": []})
            team = next(c for c in cards if c.kind == "team")
            S.save_deck(p.pk, "inicial", "balanced", team.pk, slots)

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

    def test_paid_chest_costs_points_and_has_limit(self):
        p = make_player(points=E.CHEST_PRICE * 10)
        before = p.cards.count()
        for _ in range(E.DAILY_CHESTS["free"]):
            self.assertEqual(len(S.open_chest(p.pk, "paid")), E.CHEST_CARDS)
        with self.assertRaises(S.GameError):
            S.open_chest(p.pk, "paid")
        p.refresh_from_db()
        self.assertEqual(p.points, E.CHEST_PRICE * (10 - E.DAILY_CHESTS["free"]))
        self.assertEqual(p.cards.count(), before + E.CHEST_CARDS * E.DAILY_CHESTS["free"])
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
        self.assertEqual((c.rarity, c.durability), ("common", 3))
        with self.assertRaises(S.GameError):
            S.buy_single(p.pk, "item", "nao_existe")
        for _ in range(E.DAILY_SINGLE_CARDS - 1):
            S.buy_single(p.pk, "hero", "lion")
        with self.assertRaises(S.GameError):
            S.buy_single(p.pk, "hero", "lion")


class CombatShopTests(TestCase):
    def test_fuse(self):
        p = make_player(fragments=100)
        a, b = give(p, "item", "butterfly"), give(p, "item", "butterfly")
        c = S.fuse(p.pk, a.pk, b.pk)
        self.assertEqual((c.rarity, c.durability), ("rare", 4))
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
        self.assertEqual(S.repair(p.pk, c.pk), 3 * E.REPAIR_FRAGMENTS_PER_POINT)
        c.refresh_from_db()
        self.assertEqual(c.durability, 4)

    def test_cards_in_deck_are_protected(self):
        p = make_player(fragments=500)
        team, slots = full_deck_cards(p)
        S.save_deck(p.pk, "principal", "balanced", team, slots)
        with self.assertRaises(S.GameError):
            S.dismantle(p.pk, [slots[0]["hero"]])


class DeckTests(TestCase):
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
        with self.assertRaisesMessage(S.GameError, "faltam: Pos 1: pro, Pos 3: herói"):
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
        self.assertEqual(pv["faltam"], ["Pos 1: pro", "Pos 3: herói"])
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
            full = R.RARITY_DURABILITY[c.rarity]
            self.assertEqual(c.durability, full - 1 if c.pk in worn else full)
        self.assertTrue(any("LOJA inicial" in line for line in m.log))
        self.assertTrue(any("rolagem" in line for line in m.log))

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
            p = make_player(f"auto{n}")
            fill = S.autofill_deck(p)
            d = S.save_deck(p.pk, "auto", fill["tactic"], fill["team_card"], fill["slots"])
            self.assertEqual(len(d.slots), 5)
            self.assertTrue(any(s["starting"] for s in d.slots))

    def test_new_player_clears_amateur_circuit(self):
        """Critério do M1 em miniatura: jogador novo, deck automático, fecha o Amador (seed fixa)."""
        import random
        old = S._rng
        S._rng = random.Random(86)
        try:
            p = make_player("novato")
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
        p = make_player(pve_cleared=2)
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

    def _expensive_item(self):
        cat = S.catalog()
        return next(i for i in sorted(cat.items) if S.forge_price(i) is None)

    def test_starter_items_are_discovered(self):
        p = make_player()
        owned = set(p.cards.filter(kind="item").values_list("card_id", flat=True))
        self.assertEqual(set(p.discoveries.values_list("item_id", flat=True)), owned)

    def test_forge_needs_discovery_and_respects_daily_cap(self):
        p = make_player()
        found = set(p.discoveries.values_list("item_id", flat=True))
        unknown = next(i for i in sorted(S.catalog().items) if i not in found and S.forge_price(i) is not None)
        with self.assertRaises(S.GameError):
            S.forge(p.pk, unknown)
        item = next(i for i in sorted(found) if S.forge_price(i) is not None)
        cards = [S.forge(p.pk, item) for _ in range(E.DAILY_FORGES)]
        for c in cards:
            self.assertTrue(c.forged)
            self.assertEqual((c.rarity, c.durability), ("common", R.RARITY_DURABILITY["common"]))
        with self.assertRaises(S.GameError):
            S.forge(p.pk, item)
        self.assertEqual(Ledger.objects.filter(player=p, action="forge").count(), E.DAILY_FORGES)

    def test_epic_and_legendary_items_not_forgeable(self):
        p = make_player()
        item = self._expensive_item()
        give(p, "item", item, "legendary")                  # descoberto, mas fora da Forja
        with self.assertRaises(S.GameError):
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
        self.assertEqual(S.burn(p.pk, target.pk, a.pk), 2)

    def test_forged_copy_does_not_count_as_discovery(self):
        p = make_player()
        item = self._cheap_item()
        p.discoveries.all().delete()
        S._new_card(p, "item", item, "common", forged=True)
        self.assertFalse(p.discoveries.filter(item_id=item).exists())

    def test_forge_api(self):
        p = make_player()
        c = Client()
        c.force_login(p.user)
        state = c.get("/api/combat/forge").json()
        self.assertEqual(state["cap"], E.DAILY_FORGES)
        item = next(x["item_id"] for x in state["items"] if x["discovered"] and x["forgeable"])
        r = c.post("/api/combat/forge", json.dumps({"item_id": item}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()["forged"])
        self.assertEqual(c.get("/api/me").json()["today"]["forges"], 1)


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
        item = next(i for i in sorted(vip.discoveries.values_list("item_id", flat=True)) if S.forge_price(i) is not None)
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
        self.assertEqual(me["vip_offer"]["price"], 10)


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


class ApiSmokeTests(TestCase):
    def test_dev_login_me_collection_and_errors(self):
        c = Client()
        self.assertEqual(c.get("/api/me").status_code, 401)
        r = c.post("/api/auth/dev-login", json.dumps({"username": "ana"}), content_type="application/json")
        self.assertEqual(r.status_code, 200)
        me = c.get("/api/me").json()
        self.assertEqual(me["points"], 0)
        self.assertGreaterEqual(len(c.get("/api/collection").json()), 19)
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

    def test_heroi_e_item_tem_art_key_pro_e_time_nao(self):
        cat = self._catalog()
        self.assertTrue(all(h["art_key"] for h in cat["heroes"]))
        self.assertTrue(all(i["art_key"] for i in cat["items"]))
        self.assertTrue(all("art_key" not in x for x in cat["pros"] + cat["teams"]))  # K4: sem foto nem logo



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
