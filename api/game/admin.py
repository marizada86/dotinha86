from django.contrib import admin

from .models import Card, Deck, Ledger, Match, Player


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("user", "points", "fragments", "subscriber", "day")


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ("owner", "kind", "card_id", "rarity", "durability", "level")
    list_filter = ("kind", "rarity")
    search_fields = ("card_id",)


@admin.register(Deck)
class DeckAdmin(admin.ModelAdmin):
    list_display = ("owner", "name", "tactic", "updated")


@admin.register(Match)
class MatchAdmin(admin.ModelAdmin):
    list_display = ("owner", "opponent", "won", "reason", "ended_phase", "created")


@admin.register(Ledger)
class LedgerAdmin(admin.ModelAdmin):
    list_display = ("player", "action", "points_delta", "fragments_delta", "points_after", "fragments_after", "created")
    list_filter = ("action",)
