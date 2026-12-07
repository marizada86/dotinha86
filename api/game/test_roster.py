"""PLAN-DOTA86-066 B-005: pro-player Comum não sobe de nível (treino e partida) e a fusão guarda o maior XP."""
from django.test import TestCase
from django.utils import timezone

from . import services as S
from .models import Card, Deck
from .tests import give, make_player

PRO, OTHER = "dendi_navi_ti1", "puppey_navi_ti1"


class CommonDoesNotLevelTest(TestCase):
    def setUp(self):
        self.p = make_player("elenco", fragments=500)

    def test_common_cannot_train(self):
        card = give(self.p, "pro", PRO, "common")
        with self.assertRaises(S.GameError):
            S.train(self.p.pk, card.pk, 10)
        self.p.refresh_from_db()
        card.refresh_from_db()
        self.assertEqual((self.p.fragments, card.xp, card.level), (500, 0, 1))

    def test_rare_trains(self):
        card = give(self.p, "pro", PRO, "rare")
        self.assertEqual(S.train(self.p.pk, card.pk, 10), {"xp": 50, "level": 2})

    def test_group_training_skips_commons(self):
        common, rare = give(self.p, "pro", PRO, "common"), give(self.p, "pro", PRO, "rare")
        deck = Deck.objects.create(owner=self.p, name="d", tactic="balanced",
                                   slots=[{"pro": common.pk, "hero": 0, "initial": [], "mid": [], "late": []},
                                          {"pro": rare.pk, "hero": 0, "initial": [], "mid": [], "late": []}])
        self.assertEqual(S.train_batch(self.p.pk, deck.pk, 10, 10), {"trained": 1, "cost": 10})
        common.refresh_from_db()
        self.assertEqual(common.xp, 0)

    def test_match_xp_only_for_rare_or_better(self):
        common, rare = give(self.p, "pro", PRO, "common"), give(self.p, "pro", OTHER, "rare")
        pay = {"points": 0, "fragments": 0, "full_reward": True, "pro_xp": 30, "vip": False}
        S._apply_payout(self.p, None, pay, [], "pve", slots=[{"pro": common.pk}, {"pro": rare.pk}])
        common.refresh_from_db()
        rare.refresh_from_db()
        self.assertEqual((common.xp, rare.xp), (0, 30))


class FusionKeepsTheBestXpTest(TestCase):
    def setUp(self):
        self.p = make_player("fusao", fragments=500)

    def pair(self, rarity="rare", xp=(900, 150), **second):
        a = give(self.p, "pro", PRO, rarity, xp=xp[0])
        b = give(self.p, "pro", PRO, rarity, xp=xp[1], **second)
        return a, b

    def test_single_fusion(self):
        a, b = self.pair()
        made = S.fuse(self.p.pk, a.pk, b.pk)
        made.refresh_from_db()
        self.assertEqual((made.rarity, made.xp), ("epic", 900))
        self.assertEqual(made.level, S.E.level_from_xp(900, S.R.MAX_LEVEL))

    def test_batch_fusion(self):
        a, b = self.pair(xp=(10, 400))
        [made] = S.fuse_batch(self.p.pk, [[a.pk, b.pk]])
        self.assertEqual(Card.objects.get(pk=made.pk).xp, 400)

    def test_fusion_does_not_reset_the_daily_training_limit(self):
        today = timezone.localdate()
        a, b = self.pair(trained_day=today, trained_today=250)
        made = Card.objects.get(pk=S.fuse(self.p.pk, a.pk, b.pk).pk)
        self.assertEqual((made.trained_day, made.trained_today), (today, 250))
