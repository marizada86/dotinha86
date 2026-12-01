from django.conf import settings
from django.contrib import admin

from .models import Card, Deck, DefenseDeck, Ledger, Match, Player, Rating


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("user", "points", "fragments", "subscriber", "playtester", "day")
    list_filter = ("playtester",)

    def get_readonly_fields(self, request, obj=None):
        # a permissão de playtester vem do central (PLAN-DOTA86-011); só contas de dev com DEBUG são marcadas aqui
        ro = ["playtester_checked"]
        if not settings.DEBUG or (obj is not None and hasattr(obj.user, "federated")):
            ro.append("playtester")
        return ro


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ("owner", "kind", "card_id", "rarity", "durability", "durability_max", "level")
    list_filter = ("kind", "rarity")
    search_fields = ("card_id",)


@admin.register(Deck)
class DeckAdmin(admin.ModelAdmin):
    list_display = ("owner", "name", "tactic", "updated")


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("owner", "opponent", "won", "casual", "reason", "ended_phase", "created")
    list_filter = ("casual",)


@admin.register(Ledger)
class LedgerAdmin(admin.ModelAdmin):
    list_display = ("player", "action", "points_delta", "fragments_delta", "points_after", "fragments_after", "created")
    list_filter = ("action",)


@admin.register(DefenseDeck)
class DefenseDeckAdmin(admin.ModelAdmin):
    list_display = ("player", "index", "snapshot_hash", "updated", "last_challenged")
    readonly_fields = ("snapshot", "snapshot_hash", "index")


@admin.register(Rating)
class RatingAdmin(admin.ModelAdmin):
    list_display = ("player", "rating", "wins", "losses", "defense_wins", "defense_losses")
    readonly_fields = ("offer", "offer_at")
