"""Coleções completas (PLAN-DOTA86-019 B-003, SPEC-DOTA86-016): conjuntos do catálogo e prêmio único por tamanho."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from dota86 import economy as E  # noqa: E402
from dota86 import sets as SE  # noqa: E402
from dota86.catalog import load_catalog  # noqa: E402

CAT = load_catalog()
SETS = SE.build_sets(CAT)
BY = {s.id: s for s in SETS}


class SetsTests(unittest.TestCase):
    def test_the_51_sets_of_the_beta_catalog(self):
        groups = {g: [s for s in SETS if s.group == g] for g in SE.GROUPS}
        self.assertEqual({g: len(v) for g, v in groups.items()},
                         {"team": 35, "edition": 2, "position": 5, "attr": 4, "shop": 5})
        self.assertEqual(len(SETS), 51)
        self.assertEqual(len({s.id for s in SETS}), 51)

    def test_every_member_exists_and_has_no_duplicates(self):
        pools = {"hero": CAT.heroes, "pro": CAT.pros, "item": CAT.items, "team": CAT.teams}
        for s in SETS:
            self.assertEqual(len(set(s.members)), s.size, s.id)
            self.assertGreaterEqual(s.size, 3, s.id)
            for kind, cid in s.members:
                self.assertIn(cid, pools[kind], f"{s.id}: {kind}:{cid}")

    def test_team_set_is_the_team_card_and_its_five_pros(self):
        s = BY["team:navi_ti1"]
        self.assertEqual(s.size, 6)
        self.assertEqual(s.members[0], ("team", "navi_ti1"))
        self.assertEqual({CAT.pros[i].team for k, i in s.members if k == "pro"}, {"navi_ti1"})
        self.assertEqual(sorted(CAT.pros[i].position for k, i in s.members if k == "pro"), [1, 2, 3, 4, 5])

    def test_expanded_team_rosters_do_not_reopen_published_sets(self):
        team = BY["team:liquid_2026"]
        all_liquid_pros = {p.id for p in CAT.pros.values() if p.team == "liquid_2026"}
        published = {card_id for kind, card_id in team.members if kind == "pro"}
        self.assertEqual(published, {f"{name}_liquid_2026" for name in ("m1cke", "nisha", "ace", "boxi", "tofu")})
        self.assertLess(published, all_liquid_pros)
        self.assertEqual(SE.complete_ids([team], SE.have_keys(team.members)), {team.id})

    def test_shop_sets_cover_every_item_once(self):
        shop = [m for s in SETS if s.group == "shop" for m in s.members]
        self.assertEqual(len(shop), len(set(shop)))
        self.assertEqual({i for _, i in shop}, set(CAT.items))
        attrs = [m for s in SETS if s.group == "attr" for m in s.members]
        self.assertEqual({i for _, i in attrs}, set(CAT.heroes))

    def test_completion_needs_one_card_of_every_member(self):
        s = BY["team:navi_ti1"]
        have = SE.have_keys([(k, i) for k, i in s.members])
        self.assertEqual(SE.have_count(s, have), 6)
        self.assertIn(s.id, SE.complete_ids(SETS, have))
        missing = {m for m in have if m != s.members[1]}
        self.assertNotIn(s.id, SE.complete_ids(SETS, missing))
        self.assertEqual(SE.have_count(s, missing), 5)

    def test_items_count_by_discovery_not_by_copy(self):
        s = BY["shop:initial"]
        have = SE.have_keys([], discovered_items=[i for _, i in s.members])
        self.assertIn(s.id, SE.complete_ids(SETS, have))
        # um item "em cópia" que não foi registrado como descoberto não conta
        self.assertEqual(SE.have_count(s, SE.have_keys([("item", s.members[0][1])])), 0)

    def test_reward_grows_with_the_size_of_the_set(self):
        sizes = sorted({s.size for s in SETS})
        rewards = [E.set_reward(n) for n in sizes]
        self.assertEqual(rewards, sorted(rewards))
        self.assertEqual([E.set_reward(n) for n in (3, 6, 12, 16, 20)], [(7, 2), (13, 3), (26, 7), (40, 10), (53, 13)])
        self.assertEqual(BY["position:1"].reward, E.set_reward(BY["position:1"].size))

    def test_whole_catalog_pays_a_small_one_time_amount(self):
        points = sum(s.reward[0] for s in SETS)
        frags = sum(s.reward[1] for s in SETS)
        # guarda-corpo provisório (SPEC-DOTA86-032): 35 times pagam 1118; o E9a será medido no B-008c
        # (antes, ECON-r14) com 25 times o catálogo paga 975; o critério de verdade é o E9a (≤ 5% dos Pontos de partidas até o dia 90)
        self.assertLess(points, 1200)
        self.assertLess(frags, 300)               # 236 com 25 times

    def test_card_value_follows_the_dismantle_ladder(self):
        self.assertEqual([E.card_value(r) for r in ("common", "rare", "epic", "legendary")], [10, 30, 90, 270])
        self.assertEqual(SE.collection_value(["common", "rare", "legendary"]), 310)


if __name__ == "__main__":
    unittest.main()
