from django.urls import path

from . import views as v

urlpatterns = [
    path("auth/dev-login", v.dev_login),
    path("auth/logout", v.do_logout),
    path("me", v.me),
    path("catalog", v.catalog_view),
    path("collection", v.collection),
    path("shop/chest", v.chest),
    path("shop/single", v.single),
    path("combat/fuse", v.fuse),
    path("combat/dismantle", v.dismantle),
    path("combat/burn", v.burn),
    path("combat/repair", v.repair),
    path("combat/train", v.train),
    path("combat/forge", v.forge),
    path("decks", v.decks),
    path("decks/autofill", v.deck_autofill),
    path("pve/circuits", v.pve_circuits),
    path("decks/<int:deck_id>/preview", v.deck_preview),
    path("decks/<int:deck_id>/auto-repair", v.auto_repair),
    path("pve/battle", v.pve),
    path("matches", v.matches),
    path("matches/<int:match_id>", v.match_detail),
]
