"""SPEC-DOTA86-026: `GET /api/me` leva a pontuação da Ranked para o menu, sem criar registro de ranking."""
from django.test import Client, TestCase

from .models import Rating
from .tests import make_player


class MenuRatingTests(TestCase):
    def _me(self, player):
        client = Client()
        client.force_login(player.user)
        return client.get("/api/me").json()

    def test_never_played_ranked_shows_the_default_and_creates_nothing(self):
        p = make_player()
        self.assertEqual(self._me(p)["rating"], Rating._meta.get_field("rating").default)
        self.assertFalse(Rating.objects.filter(player=p).exists())

    def test_shows_the_current_rating(self):
        p = make_player()
        Rating.objects.create(player=p, rating=1042.6)
        self.assertEqual(self._me(p)["rating"], 1042.6)
