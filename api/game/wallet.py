"""Compras com Marizetes (PLAN-DOTA86-004), no mesmo padrão da Ruth.

Adaptado de apps/ruth/backend/ruth_api/wallet_client.py e wallet_purchases.py (D:/dev/marizverso.com):
1. intenção: o Dota86 registra no central, com credencial de serviço, o produto e a impressão digital;
2. confirmação: o jogador confirma com o token delegado (escopo dota86:purchase) e uma chave de
   idempotência; o central debita os Marizetes;
3. entrega: o central põe o evento numa fila; o Dota86 busca a fila, aplica o direito numa transação
   local e só então confirma (ack). A resposta da compra nunca entrega nada sozinha.
Nunca há transação de banco aberta durante HTTP.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from datetime import timedelta
from urllib.parse import urlsplit

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from dota86 import economy as E
from dota86 import perks as P

from . import diamond_gate, diamonds, federation, vip_shop
from . import services as S
from .models import Ledger, Player, WalletDelivery, WalletIntent

WALLET_PATH = "/api/internal/dota86-wallet/v1"
SAFE_CODES = {"insufficient_balance", "intent_expired", "revision_conflict", "purchase_pending", "not_found",
              "idempotency_conflict", "terminal_void", "already_delivered", "void_fence_required"}
EVENT_FIELDS = {"eventId", "purchaseId", "intentId", "subject", "product", "quantity", "fingerprint", "action"}
INTENT_MINUTES = 15


class WalletError(Exception):
    def __init__(self, code: str, status: int = 400):
        self.code, self.status = code, status
        super().__init__(code)


# --- transporte ----------------------------------------------------------------

class CentralWallet:
    """Transporte só do servidor, preso à origem do emissor OIDC; o token nunca vai ao navegador."""

    def __init__(self, resource: str, service_secret: str):
        parsed = urlsplit(resource)
        if parsed.query or parsed.fragment or parsed.username or parsed.password or parsed.path != WALLET_PATH:
            raise ValueError("Fixed wallet resource required")
        local_http = settings.LOCAL and parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "host.docker.internal")
        if parsed.scheme != "https" and not local_http:
            raise ValueError("HTTPS wallet required")
        if federation.origin(resource) != federation.origin(settings.OIDC_ISSUER) \
                or not re.fullmatch("[A-Za-z0-9_-]{43}", service_secret):
            raise ValueError("Separate projector configuration required")
        self.resource, self.service_secret = resource, service_secret

    def call(self, path: str, *, data=None, token=None) -> dict:
        if not re.fullmatch(r"/(snapshot|intents|purchases(?:/[0-9a-f-]{36}(?:/void(?:-ack)?)?)?|"
                            r"projections/(?:lease|[0-9a-f-]{36}/ack))", path):
            raise WalletError("wallet_endpoint_refused", 503)
        payload = None if data is None else json.dumps(data, ensure_ascii=False, allow_nan=False,
                                                       separators=(",", ":")).encode()
        if payload and len(payload) > 8192:
            raise WalletError("wallet_request_too_large", 413)
        headers = {"Authorization": "Bearer " + token if token else "Dota86-Projector " + self.service_secret,
                   "Accept": "application/json", "Content-Type": "application/json"}
        import requests
        try:
            with requests.Session() as session:       # sem proxy do ambiente, sem redirecionamento, sem retentativa
                session.trust_env = False
                with session.request("GET" if data is None else "POST", self.resource + path, data=payload,
                                     headers=headers, timeout=(3, 5), allow_redirects=False, verify=True,
                                     stream=True) as response:
                    chunks, size = [], 0
                    for chunk in response.iter_content(8192):
                        size += len(chunk)
                        if size > 262144:
                            raise WalletError("wallet_unavailable", 503)
                        chunks.append(chunk)
                    result = json.loads(b"".join(chunks))
                    if not isinstance(result, dict):
                        raise WalletError("wallet_unavailable", 503)
                    if response.status_code not in (200, 201, 202):
                        code = result.get("code")
                        status = response.status_code if response.status_code in (401, 403, 404, 409, 429) else 503
                        # conversão desligada na Central: só nela o "produto inválido" chega à tela
                        off = code == "invalid_product" and (data or {}).get("product") == diamonds.PRODUCT
                        raise WalletError(code if code in SAFE_CODES or off else "wallet_unavailable", status)
                    return result
        except WalletError:
            raise
        except Exception:
            raise WalletError("wallet_unavailable", 503) from None


def enabled() -> bool:
    return bool(getattr(settings, "WALLET_ENABLED", False))


def configured_wallet() -> CentralWallet:
    if not enabled():
        raise WalletError("wallet_unavailable", 503)
    return CentralWallet(settings.OIDC_WALLET_RESOURCE, settings.WALLET_PROJECTOR_SECRET)


def conversion_provider() -> CentralWallet:
    """Quem cobra a conversão. Separado para os ensaios trocarem por um provedor sintético."""
    return configured_wallet()


def provider_for(product: str):
    return conversion_provider() if product == diamonds.PRODUCT else configured_wallet()


def require_gate() -> None:
    if not diamond_gate.is_open():
        raise WalletError("diamond_conversion_unavailable", 409)


def delegated(request) -> tuple[str, str]:
    """(sub da conta central, token) depois de introspecção; derruba a sessão se revogada."""
    try:
        return federation.configured().authorize(request)
    except federation.FederationError as e:
        raise WalletError(e.code, e.status) from None


# --- intenção e confirmação -----------------------------------------------------

def fingerprint(intent: WalletIntent) -> str:
    values = [str(intent.pk), intent.subject, intent.product, intent.quantity]
    return hashlib.sha256(json.dumps(values, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()


def registration(intent: WalletIntent) -> dict:
    return {"intentId": str(intent.pk), "subject": intent.subject, "product": intent.product,
            "quantity": intent.quantity, "fingerprint": intent.fingerprint,
            "expiresAt": int(intent.expires_at.timestamp() * 1000)}


def product_info(product: str) -> dict:
    """Rótulo e preço esperado de qualquer produto que o jogo entrega: assinatura ou Melhoria."""
    perk_id = P.perk_of(product)
    if perk_id:
        return {"label": "Melhoria: " + P.PERKS[perk_id]["name"], "price": P.MARIZETE_PRICE}
    return E.MARIZETE_PRODUCTS[product]


def envelope(intent: WalletIntent) -> dict:
    product = ({"label": "Diamantes", "price": intent.quantity} if intent.product == diamonds.PRODUCT
               else product_info(intent.product))
    return {"id": str(intent.pk), "product": intent.product, "label": product["label"], "quantity": intent.quantity,
            "price": intent.price if intent.price is not None else product["price"], "currency": "Marizetes",
            "expires_at": intent.expires_at.isoformat(), "state": intent.state,
            "purchase_id": str(intent.central_purchase_id) if intent.central_purchase_id else None,
            "receipt": intent.receipt}


def products() -> dict:
    """Produtos à venda agora: os pacotes só quando o central já os tem (PLAN-DOTA86-014). A entrega aceita
    qualquer produto do catálogo, para nunca perder uma compra que o central confirmou."""
    on = settings.WALLET_BUNDLES_ENABLED
    return {k: {**v, "full_price": E.VIP_MONTH_PRICE * v["months"]}
            for k, v in E.MARIZETE_PRODUCTS.items() if on or not v["bundle"]}


def check_perk(player: Player, perk_id: str) -> None:
    """Recusa antes de cobrar (PLAN-DOTA86-038 §3.1). `player` já vem travado."""
    if not settings.WALLET_PERKS_ENABLED or not S.perk_visible(perk_id):
        raise WalletError("perk_unavailable")
    if S.perk_taken(player, perk_id):
        raise WalletError("perk_owned", 409)
    if S.perk_purchase_pending(player, perk_id):
        raise WalletError("purchase_pending", 409)


def prepare(request, player: Player, product: str, quantity=1) -> dict:
    from .vip_shop import migrated

    conversion = product == diamonds.PRODUCT
    perk_id = P.perk_of(product)
    if not conversion and not perk_id and product not in products():
        raise WalletError("invalid_product")
    if type(quantity) is not int or not 1 <= quantity <= (diamonds.MAX_CONVERSION if conversion else 1):
        raise WalletError("wallet_invalid_quantity")
    if conversion:
        require_gate()
    client = provider_for(product) if conversion else None
    if migrated(product):
        raise WalletError("wallet_product_migrated", 409)
    subject, _ = delegated(request)
    with transaction.atomic():
        locked = Player.objects.select_for_update().get(pk=player.pk)
        if perk_id:
            check_perk(locked, perk_id)
        intent = (WalletIntent.objects.filter(player=player, product=product, quantity=quantity, state="registered",
                                              expires_at__gt=timezone.now()).order_by("-created").first())
        if intent and intent.subject != subject:
            raise WalletError("identity_link_conflict", 409)
        if not intent:
            intent = WalletIntent(player=player, subject=subject, product=product, quantity=quantity,
                                  expires_at=timezone.now() + timedelta(minutes=INTENT_MINUTES))
            intent.fingerprint = fingerprint(intent)
            intent.save()
    # o registro é idempotente no central; uma interrupção deixa a intenção pronta para nova tentativa
    registered = registration(intent)
    try:
        quote = (client or configured_wallet()).call("/intents", data=registered)
    except WalletError as error:
        if conversion and error.code == "invalid_product":    # a Central está com a conversão desligada
            raise WalletError("diamond_conversion_unavailable", 409) from None
        raise
    price = quote.get("price")
    if conversion:
        if (type(price) is not int or price != quantity or quote.get("currency") != "Marizetes"
                or quote.get("intentId") != registered["intentId"] or quote.get("expiresAt") != registered["expiresAt"]
                or not diamond_gate.accepts(quote.get("funding"))):
            raise WalletError("diamond_quote_refused", 409)
        updated = WalletIntent.objects.filter(pk=intent.pk, price__isnull=True, state="registered").update(price=price)
        intent.refresh_from_db()
        if not updated and intent.price != price:
            raise WalletError("diamond_quote_refused", 409)
    elif not perk_id and (type(price) is not int or price != product_info(product)["price"]):
        raise WalletError("wallet_price_mismatch", 409)
    elif type(price) is int and price > 0 and intent.price != price:
        WalletIntent.objects.filter(pk=intent.pk).update(price=price)
        intent.price = price
    return {"intent": envelope(intent)}


def confirm(request, player: Player, intent_id: str, key: str) -> tuple[dict, int]:
    key = str(uuid.UUID(str(key)))
    subject, token = delegated(request)
    with transaction.atomic():
        locked = Player.objects.select_for_update().get(pk=player.pk)
        intent = WalletIntent.objects.select_for_update().filter(pk=uuid.UUID(str(intent_id)), player=player,
                                                                 subject=subject).first()
        if not intent:
            raise WalletError("not_found", 404)
        conversion = intent.product == diamonds.PRODUCT
        if intent.state in ("void", "compensated", "delivered"):
            return {"intent": envelope(intent)}, 200
        if conversion and not diamond_gate.is_open():
            if intent.state == "registered":
                require_gate()
            # porta fechada: nada de nova cobrança; o que já foi cobrado chega pela fila
            return {"intent": envelope(intent), "pending": True}, 202
        client = provider_for(intent.product) if conversion else None
        if conversion:
            key = str(intent.pk)  # Retentativas e sessões concorrentes usam a mesma chave para a cobrança.
        if intent.state == "registered":
            if intent.expires_at <= timezone.now():
                raise WalletError("intent_expired", 409)
            if intent.product in E.MARIZETE_PRODUCTS and intent.price != product_info(intent.product)["price"]:
                raise WalletError("wallet_price_mismatch", 409)
            if conversion and intent.price != intent.quantity:
                raise WalletError("diamond_quote_refused", 409)
            if P.perk_of(intent.product):          # a conta pode ter ganho a Melhoria depois do orçamento
                check_perk(locked, P.perk_of(intent.product))
            intent.state = "confirming"
            intent.save(update_fields=["state", "updated"])
    client = client or configured_wallet()
    try:
        result = client.call("/purchases", data={"intentId": str(intent.pk), "key": key}, token=token)
    except WalletError as error:
        # recusa determinística volta a \"registered\"; resultado desconhecido fica pendente
        if error.code in ("insufficient_balance", "intent_expired"):
            WalletIntent.objects.filter(pk=intent.pk, state="confirming",
                                        central_purchase_id__isnull=True).update(state="registered")
            raise
        if error.status >= 500:
            intent.refresh_from_db()
            return {"intent": envelope(intent), "pending": True}, 202
        raise
    remember(intent.pk, result)
    try:
        reconcile(client)            # entrega já, se o evento estiver na fila; senão o worker entrega
    except WalletError:
        pass
    intent.refresh_from_db()
    return {"intent": envelope(intent), "snapshot": result.get("snapshot")}, 200 if intent.state == "delivered" else 202


def remember(intent_id, result: dict) -> None:
    try:
        purchase_id = uuid.UUID(str(result.get("purchaseId")))
    except ValueError:
        raise WalletError("wallet_receipt_refused", 503) from None
    if result.get("state") not in ("pending_delivery", "delivered", "void_pending", "compensated") \
            or not isinstance(result.get("receipt"), dict):
        raise WalletError("wallet_receipt_refused", 503)
    with transaction.atomic():
        intent = WalletIntent.objects.select_for_update().get(pk=intent_id)
        snapshot = result.get("snapshot")
        if result.get("intentId") != str(intent.pk) or not isinstance(snapshot, dict) or snapshot.get("accountId") != intent.subject \
                or (intent.central_purchase_id and intent.central_purchase_id != purchase_id):
            raise WalletError("wallet_receipt_refused", 503)
        receipt = result["receipt"]
        if intent.product == diamonds.PRODUCT and (not diamond_gate.accepts(receipt.get("funding"))
                or type(receipt.get("price")) is not int or receipt["price"] != intent.quantity
                or receipt.get("currency") != "Marizetes"):
            raise WalletError("wallet_receipt_refused", 503)
        intent.central_purchase_id = purchase_id
        intent.receipt = result["receipt"]
        if intent.state not in ("delivered", "void", "compensated"):   # a fila é quem entrega
            intent.state = "pending_delivery" if result["state"] in ("delivered", "pending_delivery") else "void"
        intent.save(update_fields=["central_purchase_id", "receipt", "state", "updated"])


def status(request, player: Player, intent_id: str) -> dict:
    subject, token = delegated(request)
    intent = WalletIntent.objects.filter(pk=uuid.UUID(str(intent_id)), player=player, subject=subject).first()
    if not intent:
        raise WalletError("not_found", 404)
    if intent.central_purchase_id and intent.state not in ("delivered", "compensated"):
        result = provider_for(intent.product).call("/purchases/" + str(intent.central_purchase_id), token=token)
        remember(intent.pk, result)
        intent.refresh_from_db()
    return {"intent": envelope(intent)}


def snapshot(request) -> dict:
    _, token = delegated(request)
    return configured_wallet().call("/snapshot", token=token)


# --- entrega (fila do central) ---------------------------------------------------

def project(event) -> str:
    """Aplica (ou cerca, se void) um evento da fila numa transação local. Idempotente por eventId."""
    conversion = isinstance(event, dict) and event.get("product") == diamonds.PRODUCT
    fields = EVENT_FIELDS | {"funding"} if conversion else EVENT_FIELDS
    if not isinstance(event, dict) or set(event) != fields or event["action"] not in ("apply", "void"):
        raise WalletError("projection_refused", 409)
    if conversion and not diamond_gate.accepts(event["funding"]):
        raise WalletError("projection_refused", 409)
    try:
        event_id, purchase_id, intent_id = (uuid.UUID(str(event[k])) for k in ("eventId", "purchaseId", "intentId"))
    except ValueError:
        raise WalletError("projection_refused", 409) from None
    with transaction.atomic():
        player_id = WalletIntent.objects.filter(pk=intent_id).values_list("player_id", flat=True).first()
        player = Player.objects.select_for_update().filter(pk=player_id).first() if player_id else None
        intent = WalletIntent.objects.select_for_update().filter(pk=intent_id).first()
        if (not player or not intent or intent.subject != event["subject"] or intent.product != event["product"]
                or type(event["quantity"]) is not int or intent.quantity != event["quantity"]
                or intent.fingerprint != event["fingerprint"] or intent.fingerprint != fingerprint(intent)
                or (conversion and (intent.price != intent.quantity or intent.state == "registered"
                                    or (intent.receipt or {}).get("funding") not in (None, event["funding"])))
                or (intent.central_purchase_id and intent.central_purchase_id != purchase_id)):
            raise WalletError("projection_refused", 409)
        prior = WalletDelivery.objects.filter(event_id=event_id).first()
        if prior:
            if prior.purchase_id != purchase_id or prior.intent_id != intent.pk:
                raise WalletError("projection_refused", 409)
            return prior.state
        if conversion and event["action"] == "apply" and intent.state in ("void", "compensated"):
            raise WalletError("projection_revision_conflict", 409)
        if WalletDelivery.objects.filter(purchase_id=purchase_id).exists() or WalletDelivery.objects.filter(intent=intent).exists():
            raise WalletError("projection_revision_conflict", 409)
        void = event["action"] == "void"
        perk_id = P.perk_of(intent.product)
        if perk_id and not void and S.perk_taken(player, perk_id):
            # paga por algo que a conta já tem: nada é aplicado; `deliver` pede o estorno e o void volta pela fila
            intent.central_purchase_id = purchase_id
            intent.state = "pending_delivery"
            intent.save(update_fields=["central_purchase_id", "state", "updated"])
            return "refund"
        WalletDelivery.objects.create(event_id=event_id, purchase_id=purchase_id, intent=intent,
                                      state="void" if void else "applied")
        if conversion:
            if not void:
                try:
                    # carteira que a Loja VIP lê (a sintética só existe em ensaio local)
                    diamonds.record(player, diamonds.Kind.CREDIT, intent.quantity,
                                    source=diamond_gate.GATES["marizetes"]["entry"],
                                    reference=purchase_id, sandbox=vip_shop.sandbox())
                except S.GameError:
                    raise WalletError("diamond_credit_pending", 409) from None
        elif perk_id:
            if not void:
                S.grant_bought_perk(player, perk_id)
        elif not void:
            days = E.MARIZETE_PRODUCTS[intent.product]["days"] * intent.quantity
            start = max(timezone.now(), player.subscriber_until or timezone.now())
            player.subscriber_until = start + timedelta(days=days)
            player.save(update_fields=["subscriber_until"])
        intent.central_purchase_id = purchase_id
        intent.state = "void" if void else "delivered"
        intent.save(update_fields=["central_purchase_id", "state", "updated"])
        Ledger.objects.create(player=player, action="marizetes_void" if void else "marizetes_delivery",
                              points_after=player.points, fragments_after=player.fragments,
                              detail={"product": intent.product, "purchase": str(purchase_id),
                                      **({"quantity": intent.quantity, "funding": event["funding"]}
                                         if conversion else {}),
                                      **({"perk": perk_id} if perk_id else {}),
                                      "subscriber_until": player.subscriber_until.isoformat()
                                      if player.subscriber_until else None})
        return "void" if void else "applied"


def deliver(client: CentralWallet, event: dict) -> str:
    state = project(event)          # grava a entrega local antes de confirmar pela rede
    if state == "refund":
        client.call("/purchases/" + event["purchaseId"] + "/void", data={})
        return state
    receipt = {"purchaseId": event["purchaseId"], "quantity": event["quantity"], "fingerprint": event["fingerprint"]}
    path = "/purchases/" + event["purchaseId"] + "/void-ack" if state == "void" else "/projections/" + event["eventId"] + "/ack"
    result = client.call(path, data=receipt)
    if state == "void" and result.get("state") == "compensated":
        WalletIntent.objects.filter(pk=event["intentId"], state="void").update(state="compensated")
    return state


def reconcile(client: CentralWallet | None = None) -> dict:
    client = client or configured_wallet()
    events = client.call("/projections/lease", data={}).get("events")
    if not isinstance(events, list) or len(events) > 100:
        raise WalletError("projection_refused", 503)
    applied = failed = 0
    for event in events:
        try:
            deliver(client, event)
            applied += 1
        except WalletError:
            failed += 1          # nova tentativa no próximo lease; nunca estorna nem descarta em silêncio
    return {"processed": applied, "pending_retry": failed}
