"""Catálogo e checkout transacional da Loja VIP."""
from datetime import timedelta
from uuid import UUID

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from dota86 import economy as E
from dota86 import perks as P

from . import diamonds
from . import services as S
from .models import DiamondAccount, Player, VipPurchase, VipSkin

WORKSHOP = {
    "repair_all": "Reparo", "forge_repair": "Reparo", "triage": "Reparo",
    "quick_repair": "Reparo", "auto_repair": "Reparo", "fuse_batch": "Fusão",
    "quick_fuse": "Fusão", "train_all": "Treino",
    "quick_sell": "Atalhos", "sure": "Conforto", "dashboard": "Painel", "card_marks": "Painel",
    "deck_helper": "Painel", "wheel_multi": "Roleta", "replay_fast": "Batalha",
    "deck_slots": "Decks",                       # repetível: cada compra é uma vaga, até o máximo
}
VIP = {sku: {"label": "Dotinha+", "price": offer["months"] * 3, "days": offer["days"]}
       for sku, offer in E.MARIZETE_PRODUCTS.items()}
SKINS = {"axe_ember": {"label": "Brasa", "price": 1, "kind": "hero", "card_id": "axe", "style": "ember"}}
CHEST_KIT = {P.pack_product(P.CHEST_KIT): {
    "label": "Melhoria do Baú", "price": P.CHEST_KIT_PRICE, "pack": P.CHEST_KIT, "group": "Baú",
    "description": "Libera de uma vez todos os botões de melhoria do baú.",
    "perks": list(P.PACKS[P.CHEST_KIT]), "benefits": [P.PERKS[perk]["name"] for perk in P.PACKS[P.CHEST_KIT]]}}
MIGRATED = frozenset((*VIP, *(P.product_id(perk) for perk in (*WORKSHOP, *P.PACKS[P.CHEST_KIT]))))


def enabled():
    return settings.VIP_SHOP_ENABLED and (not settings.VIP_SHOP_SANDBOX or settings.LOCAL)


def sandbox():
    return settings.VIP_SHOP_SANDBOX and settings.LOCAL


def migrated(product):
    """O produto deixa de ser vendido em Marizetes só quando dá para converter (porta aberta). Antes disso os dois
    meios convivem (PLAN-DOTA86-073)."""
    from . import diamond_gate

    return diamond_gate.is_open() and product in MIGRATED


def open_legacy(player):
    return player.wallet_intents.filter(product__in=MIGRATED).filter(
        Q(state__in=("confirming", "pending_delivery"))
        | Q(state="registered", expires_at__gt=timezone.now())
    )


def blocking_legacy(player):
    """Produtos em Marizetes que impedem a compra em Diamantes. Na convivência, só o que já pode ter sido cobrado: um
    orçamento sem confirmação não prende o jogador, e a confirmação dele recusa Melhoria que a conta já tenha."""
    from . import diamond_gate

    qs = open_legacy(player)
    if not diamond_gate.is_open():
        qs = qs.exclude(state="registered")
    return tuple(qs.values_list("product", flat=True))


def legacy_blocks(product, products):
    pack = P.pack_of(product)
    if pack:
        return any(P.product_id(perk) in products for perk in P.PACKS[pack])
    return product in products or (product in VIP and any(sku in VIP for sku in products))


def offers():
    perks = {P.product_id(perk): {"label": P.PERKS[perk]["name"], "description": P.PERKS[perk]["description"],
                                 "price": 1, "perk": perk, "group": group}
             for perk, group in WORKSHOP.items() if S.perk_visible(perk)}      # Motor da roleta só com a Roleta
    return {**VIP, **perks, **CHEST_KIT, **SKINS}


def profile(player):
    if not enabled():
        return None
    from . import diamond_gate

    test_realm = sandbox()
    balance, reserved = DiamondAccount.objects.filter(player=player, sandbox=test_realm).values_list(
        "balance", "reserved").first() or (0, 0)
    return {"available": balance - reserved, "sandbox": test_realm,
            "skins": {f"{kind}:{card_id}": sku for kind, card_id, sku in
                      VipSkin.objects.filter(player=player, sandbox=test_realm, equipped=True)
                      .values_list("kind", "card_id", "sku")}, "conversion_available": diamond_gate.offered()}


def catalog(player):
    info = profile(player)
    if info is None:
        return {"enabled": False}
    owned = dict(VipSkin.objects.filter(player=player, sandbox=sandbox()).values_list("sku", "equipped"))
    legacy = blocking_legacy(player)
    rows = []
    for sku, offer in offers().items():
        perk, pack = offer.get("perk"), offer.get("pack")
        acquired = (sku in owned or (perk is not None and S.perk_taken(player, perk))
                    or (pack is not None and S.pack_taken(player, pack)))
        rows.append({**offer, "sku": sku, "owned": acquired, "equipped": owned.get(sku, False),
                     "legacy_pending": legacy_blocks(sku, legacy),
                     **({"slots": S.deck_slots(player), "slots_max": P.DECK_SLOTS_MAX} if perk == "deck_slots" else {})})
    return {"enabled": True, **info, "offers": rows}


@transaction.atomic
def checkout(player, sku, key, price):
    if not enabled():
        raise S.GameError("Compra em Diamantes indisponível.")
    key = UUID(str(key))
    player = Player.objects.select_for_update().get(pk=player.pk)
    test_realm = sandbox()
    prior = VipPurchase.objects.filter(player=player, sandbox=test_realm, key=key).first()
    if prior:
        if prior.sku != sku or type(price) is not int or prior.price != price:
            raise S.GameError("Referência de compra já utilizada.")
        return {"purchase": str(key), "price": prior.price}

    offer = offers().get(sku)
    if offer is None or type(price) is not int or offer["price"] != price:
        raise S.GameError("Oferta ou preço inválido. Atualize a aba Diamantes.")
    if legacy_blocks(sku, blocking_legacy(player)):
        raise S.GameError("Conclua ou aguarde a compra em Marizetes antes de comprar em Diamantes.")
    perk, pack = offer.get("perk"), offer.get("pack")
    taken = ((perk is not None and S.perk_taken(player, perk)) or (pack is not None and S.pack_taken(player, pack))
             or VipSkin.objects.filter(player=player, sandbox=test_realm, sku=sku).exists())
    if taken:
        raise S.GameError("Você já tem este benefício.")

    diamonds.record(player, diamonds.Kind.SPEND, price, source="vip_shop", reference=key, sandbox=test_realm)
    if sku in VIP:
        now = timezone.now()
        player.subscriber_until = max(now, player.subscriber_until or now) + timedelta(days=offer["days"])
        player.save(update_fields=["subscriber_until"])
    elif perk is not None:
        S.grant_bought_perk(player, perk)
    elif pack is not None:
        S.grant_pack(player, pack)
    else:
        VipSkin.objects.create(player=player, sandbox=test_realm, sku=sku,
                               kind=offer["kind"], card_id=offer["card_id"])
    VipPurchase.objects.create(player=player, sandbox=test_realm, key=key, sku=sku, price=price)
    return {"purchase": str(key), "price": price}


@transaction.atomic
def equip(player, sku, equipped):
    if not enabled() or type(equipped) is not bool:
        raise S.GameError("Seleção de skin inválida.")
    player = Player.objects.select_for_update().get(pk=player.pk)
    skins = VipSkin.objects.filter(player=player, sandbox=sandbox())
    skin = skins.filter(sku=sku).first()
    if skin is None:
        raise S.GameError("Skin ainda não adquirida.")
    if equipped:
        skins.filter(kind=skin.kind, card_id=skin.card_id, equipped=True).exclude(pk=skin.pk).update(equipped=False)
    skin.equipped = equipped
    skin.save(update_fields=["equipped"])
    return profile(player)
