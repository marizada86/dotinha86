from django.conf import settings
from django.contrib import admin

from django import forms
from django.contrib import messages
from django.contrib.admin.helpers import ActionForm
from django.utils import timezone

from dota86 import charrequests as CR

from . import chat
from .models import Auction, Card, CharacterRequest, ChatReport, Deck, DefenseDeck, Ledger, Match, Notice, Player, Rating, Trade, TradeCard, WheelPool
from .services import GameError


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("user", "nick", "points", "fragments", "subscriber", "playtester", "day")
    list_filter = ("playtester",)
    search_fields = ("nick", "user__username")

    def get_readonly_fields(self, request, obj=None):
        # a permissão de playtester vem do central (PLAN-DOTA86-011); só contas de dev com DEBUG são marcadas aqui
        ro = ["playtester_checked", "nick_key"]
        if not settings.DEBUG or (obj is not None and hasattr(obj.user, "federated")):
            ro.append("playtester")
        return ro


class ChatCaseActionForm(ActionForm):
    reason = forms.CharField(label="Motivo", max_length=200, required=False)


@admin.register(ChatReport)
class ChatReportAdmin(admin.ModelAdmin):
    action_form = ChatCaseActionForm
    list_display = ("id", "category", "status", "created", "available_content")
    list_filter = ("status", "category")
    fields = readonly_fields = ("category", "status", "created", "available_content")
    actions = ("close_cases", "hide_cases")

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.display(description="Mensagem retida")
    def available_content(self, case):
        return chat.case_text(case) or "Conteúdo indisponível"

    def _moderate(self, request, queryset, action):
        reason = (request.POST.get("reason") or "").strip()
        if not reason:
            self.message_user(request, "Informe o motivo da ação.", messages.ERROR)
            return
        for key in queryset.values_list("pk", flat=True).iterator():
            try:
                chat.moderate(action, subject=key, actor=request.user.get_username(), reason=reason)
            except GameError as exc:
                self.message_user(request, f"Caso #{key}: {exc}", messages.ERROR)

    @admin.action(description="Dispensar denúncias selecionadas")
    def close_cases(self, request, queryset):
        self._moderate(request, queryset, "dismiss")

    @admin.action(description="Remover mensagens das denúncias selecionadas")
    def hide_cases(self, request, queryset):
        self._moderate(request, queryset, "hide")


class MarketAuditAdmin(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Trade)
class TradeAuditAdmin(MarketAuditAdmin):
    list_display = ("id", "status", "sender_id", "recipient_id", "created", "closed_at")
    list_filter = ("status",)
    search_fields = ("=id",)


@admin.register(TradeCard)
class TradeCardAuditAdmin(MarketAuditAdmin):
    list_display = ("trade_id", "card_pk", "offered")
    search_fields = ("=trade_id", "=card_pk")


@admin.register(Auction)
class AuctionAuditAdmin(MarketAuditAdmin):
    list_display = ("id", "status", "seller_id", "leader_id", "amount", "fee", "closed_at")
    list_filter = ("status",)
    search_fields = ("=id",)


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


# --- Pedir personagem (PLAN-DOTA86-019 B-007, SPEC-DOTA86-017 §6): só o dono decide, aqui -----------------------------
class RequestForm(forms.ModelForm):
    class Meta:
        model = CharacterRequest
        fields = ("kind", "name", "ref", "note", "status", "reason", "season")

    def clean(self):
        d = super().clean()
        st = d.get("status")
        if st == "approved" and not d.get("season"):
            self.add_error("season", "Informe a temporada de catálogo em que a carta entra.")
        if st in ("rejected", "exists") and not d.get("reason"):
            self.add_error("reason", "Escreva o motivo (o autor vê; a lista pública não).")
        return d


class SeasonActionForm(ActionForm):
    season = forms.CharField(required=False, max_length=CR.SEASON_MAX, label="Temporada",
                             widget=forms.TextInput(attrs={"placeholder": "temporada (para Aprovar)"}))


@admin.register(CharacterRequest)
class CharacterRequestAdmin(admin.ModelAdmin):
    form = RequestForm
    action_form = SeasonActionForm
    list_display = ("name", "kind", "votes", "status", "season", "requester", "created")
    list_filter = ("status", "kind")
    search_fields = ("name", "norm_key")
    ordering = ("-votes", "created")
    readonly_fields = ("norm_key", "votes", "requester", "created", "updated", "decided_at")
    actions = ["mark_reviewing", "approve_for_season", "mark_added"]

    def save_model(self, request, obj, form, change):
        if change and "status" in form.changed_data:
            obj.requester_seen = False                       # o autor é avisado no Início
            obj.decided_at = timezone.now() if obj.status in CR.FINAL else None
        super().save_model(request, obj, form, change)

    def _set(self, request, queryset, status, **extra):
        n = 0
        for r in queryset:
            r.status = status
            r.requester_seen = False
            r.decided_at = timezone.now() if status in CR.FINAL else r.decided_at
            for k, v in extra.items():
                setattr(r, k, v)
            r.save()
            n += 1
        return n

    @admin.action(description="Marcar em análise")
    def mark_reviewing(self, request, queryset):
        n = queryset.filter(status="pending").count()
        for r in queryset.filter(status="pending"):
            r.status = "reviewing"
            r.save(update_fields=["status", "updated"])
        self.message_user(request, f"{n} pedido(s) em análise.")

    @admin.action(description="Aprovar para a próxima temporada (preencha a temporada ao lado)")
    def approve_for_season(self, request, queryset):
        season = CR.clean_text(request.POST.get("season", ""), CR.SEASON_MAX)
        if not season:
            self.message_user(request, "Preencha a temporada no campo ao lado das ações.", level=messages.ERROR)
            return
        n = self._set(request, queryset.filter(status__in=("pending", "reviewing")), "approved", season=season)
        self.message_user(request, f"{n} pedido(s) aprovado(s) para {season}.")

    @admin.action(description="Marcar como adicionado ao catálogo")
    def mark_added(self, request, queryset):
        n = self._set(request, queryset.filter(status="approved"), "added")
        self.message_user(request, f"{n} pedido(s) marcado(s) como adicionado(s).")


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "audience", "starts", "ends", "pinned")
    list_filter = ("kind", "audience", "pinned")


@admin.register(WheelPool)
class WheelPoolAdmin(admin.ModelAdmin):
    list_display = ("week", "cards")
    ordering = ("-week",)
