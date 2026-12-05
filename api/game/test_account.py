"""Testes do PLAN-DOTA86-004: login com a conta Marizverso (OIDC) e compras com Marizetes.

Sem rede: o provedor OIDC e a carteira do central são falsos (mock), como nos testes da Ruth.
"""
import os
import time
import uuid
from datetime import timedelta
from unittest.mock import patch

from cryptography.fernet import Fernet
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import Client, RequestFactory, TestCase, override_settings
from django.utils import timezone

from dota86 import economy as E

from . import federation as F
from . import services as S
from . import wallet as W
from .models import FederatedIdentity, FederatedSession, Ledger, WalletDelivery, WalletIntent

ISSUER = "https://central.example/api/account-auth"
RESOURCE = "https://central.example" + W.WALLET_PATH
SECRET = "s" * 43
CENTRAL = dict(FEDERATION_ENABLED=True, WALLET_ENABLED=True, LOCAL=False, OIDC_ISSUER=ISSUER,
               OIDC_CLIENT_ID="dota86", OIDC_CLIENT_SECRET="segredo-de-teste",
               OIDC_CALLBACK="https://dota86.example/api/auth/federation/callback",
               OIDC_WALLET_RESOURCE=RESOURCE, FEDERATION_TOKEN_KEY=Fernet.generate_key().decode(),
               WALLET_PROJECTOR_SECRET=SECRET, PUBLIC_APP_URL="https://dota86.example")


def proof(sub="conta-1", **kw):
    return {"active": True, "client_id": "dota86", "aud": [RESOURCE], "scope": F.SCOPES, "sub": sub,
            "identity_revision": 3, "exp": time.time() + 900, **kw}


def request_with_session():
    req = RequestFactory().get("/api/auth/federation/callback")
    SessionMiddleware(lambda r: None).process_request(req)
    req.session.save()
    req.user = AnonymousUser()
    return req


@override_settings(**CENTRAL)
class FederationTests(TestCase):
    def setUp(self):
        self.fed = F.configured()

    def bind(self, sub="conta-1", email="ana@example.com", verified=True, proof_sub=None, **extra):
        req = request_with_session()
        claims = {"sub": sub, "iss": ISSUER}
        profile = {"sub": sub, "email": email, "email_verified": verified}
        user = self.fed.bind(req, claims, profile, proof(proof_sub or sub, **extra), "token-de-acesso")
        return req, user

    # --- modo playtester (PLAN-DOTA86-011, SPEC-DOTA86-012 PT0, PC1) ---------------------------------------
    def test_bind_mirrors_playtester_claim(self):
        _, user = self.bind(marizverso_playtester=True)
        self.assertTrue(user.player.playtester)
        self.assertIsNotNone(user.player.playtester_checked)
        _, user = self.bind()                                     # claim ausente no login seguinte: desliga
        user.player.refresh_from_db()
        self.assertFalse(user.player.playtester)
        for value in ("true", 1, None, False):                    # só o booleano True liga
            _, user = self.bind(marizverso_playtester=value)
            user.player.refresh_from_db()
            self.assertFalse(user.player.playtester, value)

    def test_recheck_uses_cache_and_fails_closed(self):
        from . import playtest
        req, user = self.bind(marizverso_playtester=True)
        req.user = user
        p = user.player
        with patch.object(F.AccountFederation, "introspect", side_effect=AssertionError("não devia chamar")):
            self.assertTrue(playtest.check(req, p))               # checado há menos de 5 min: usa o cache
        p.playtester_checked = timezone.now() - timedelta(minutes=6)
        p.save()
        with patch.object(F.AccountFederation, "introspect", return_value=proof(marizverso_playtester=True)):
            self.assertTrue(playtest.check(req, p))
        p.playtester_checked = timezone.now() - timedelta(minutes=6)
        p.save()
        with patch.object(F.AccountFederation, "introspect", side_effect=F.FederationError("rede")):
            self.assertFalse(playtest.check(req, p))              # central fora do ar: não é playtester
        p.refresh_from_db()
        self.assertFalse(p.playtester)

    def test_first_login_creates_user_and_reuses_binding(self):
        _, user = self.bind()
        self.assertTrue(user.username.startswith("mz_"))
        self.assertFalse(user.has_usable_password())
        self.assertEqual(FederatedIdentity.objects.get(subject="conta-1").user, user)
        _, again = self.bind(email="outro@example.com")          # o e-mail nunca é chave de vínculo
        self.assertEqual(again.pk, user.pk)
        self.assertEqual(get_user_model().objects.filter(username__startswith="mz_").count(), 1)

    def test_token_is_encrypted_server_side(self):
        req, _ = self.bind()
        row = FederatedSession.objects.get(session_id=req.session.session_key)
        self.assertNotIn(b"token-de-acesso", bytes(row.token_ciphertext))
        self.assertEqual(self.fed.token_for(req)[1], "token-de-acesso")

    def test_unverified_email_or_mismatched_subject_refused(self):
        with self.assertRaises(F.FederationError):
            self.bind(verified=False)
        with self.assertRaises(F.FederationError):
            self.bind(proof_sub="outra-conta")
        self.assertFalse(FederatedIdentity.objects.exists())

    def test_proof_checks(self):
        self.fed.check_proof(proof())
        for bad in ({"active": False}, {"client_id": "ruth"}, {"aud": ["https://central.example/outro"]},
                    {"scope": "openid profile email"}, {"exp": time.time() - 1}, {"identity_revision": "3"}):
            with self.assertRaises(F.FederationError):
                self.fed.check_proof(proof(**bad))

    def test_revoked_session_logs_out(self):
        req, _ = self.bind()
        with patch.object(F.AccountFederation, "introspect", side_effect=F.FederationError("federation_session_revoked")):
            with self.assertRaises(F.FederationError):
                self.fed.authorize(req)
        self.assertFalse(req.user.is_authenticated)

    def test_changed_identity_revision_logs_out(self):
        req, _ = self.bind()
        with patch.object(F.AccountFederation, "introspect", return_value=proof(identity_revision=4)):
            with self.assertRaises(F.FederationError):
                self.fed.authorize(req)

    def test_http_issuer_refused_outside_local(self):
        with self.assertRaises(ValueError), override_settings(OIDC_ISSUER="http://central.example/api/account-auth"):
            F.configured()

    def test_callback_creates_player_and_redirects(self):
        user = get_user_model().objects.create(username="mz_teste")
        with patch.object(F.AccountFederation, "finish", return_value=user):
            r = Client().get("/api/auth/federation/callback?state=x&code=y")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r["Location"].endswith("#/?conta=conectada"))
        self.assertGreater(user.player.starter_chests_left, 0)  # pacote inicial para abrir (PLAN-012)
        with patch.object(F.AccountFederation, "finish", side_effect=F.FederationError("qualquer")):
            r = Client().get("/api/auth/federation/callback")
        self.assertIn("conta_erro=federation_failed", r["Location"])

    def test_auth_mode(self):
        self.assertEqual(Client().get("/api/auth/mode").json()["central"], True)

    # --- SPEC-DOTA86-018 (parte A): token de 15 min vencido não derruba a sessão do jogo ---------------------
    def test_expired_token_denies_without_logout(self):
        req, _ = self.bind(exp=time.time() - 5)
        with patch.object(F.AccountFederation, "introspect", side_effect=AssertionError("não devia chamar a central")):
            with self.assertRaises(F.FederationError) as c:
                self.fed.authorize(req)
        self.assertEqual((c.exception.code, c.exception.status), ("federation_token_expired", 401))
        self.assertTrue(req.user.is_authenticated)

    def test_token_for_tells_expired_from_missing(self):
        req, _ = self.bind(exp=time.time() - 5)
        with self.assertRaises(F.FederationError) as c:
            self.fed.token_for(req)
        self.assertEqual(c.exception.code, "federation_token_expired")
        FederatedSession.objects.all().delete()
        with self.assertRaises(F.FederationError) as c:
            self.fed.token_for(req)
        self.assertEqual(c.exception.code, "federation_session_required")

    def test_central_down_denies_without_logout(self):
        req, _ = self.bind()
        for failure in (OSError("rede"), ValueError("json inválido"), F.FederationError("federation_response_too_large"),
                        F.FederationError("federation_redirect_refused")):
            with patch.object(F.AccountFederation, "introspect", side_effect=failure):
                with self.assertRaises(F.FederationError) as c:
                    self.fed.authorize(req)
            self.assertEqual((c.exception.code, c.exception.status), ("federation_unavailable", 503), failure)
            self.assertTrue(req.user.is_authenticated, failure)

    def test_revoked_right_at_expiry_is_not_a_logout(self):
        req, _ = self.bind(exp=time.time() + 2)            # dentro da folga de 5 s: a central já recusa, o relógio local ainda não
        with patch.object(F.AccountFederation, "introspect", side_effect=F.FederationError("federation_session_revoked")):
            with self.assertRaises(F.FederationError) as c:
                self.fed.authorize(req)
        self.assertEqual(c.exception.code, "federation_token_expired")
        self.assertTrue(req.user.is_authenticated)

    def test_revoked_with_time_left_logs_out(self):
        req, _ = self.bind()
        with patch.object(F.AccountFederation, "introspect", side_effect=F.FederationError("federation_session_revoked")):
            with self.assertRaises(F.FederationError) as c:
                self.fed.authorize(req)
        self.assertEqual(c.exception.code, "federation_session_revoked")
        self.assertFalse(req.user.is_authenticated)

    def test_changed_subject_logs_out(self):
        req, _ = self.bind()
        with patch.object(F.AccountFederation, "introspect", return_value=proof(sub="outra-conta")):
            with self.assertRaises(F.FederationError):
                self.fed.authorize(req)
        self.assertFalse(req.user.is_authenticated)

    def test_valid_token_authorizes(self):
        req, _ = self.bind()
        with patch.object(F.AccountFederation, "introspect", return_value=proof()):
            self.assertEqual(self.fed.authorize(req), ("conta-1", "token-de-acesso"))

    def test_begin_view_accepts_only_known_return_target(self):
        class Redirect:
            url = "https://central.example/authorize?state=x"
        with patch.object(F.AccountFederation, "begin", return_value=Redirect()) as begin:
            c = Client()
            self.assertEqual(c.post("/api/auth/federation/begin", {"return_to": "marizetes"}, content_type="application/json").status_code, 200)
            self.assertEqual(begin.call_args.args[1:], ("marizetes",))
            c.post("/api/auth/federation/begin", {"return_to": ["x"]}, content_type="application/json")
            self.assertEqual(begin.call_args.args[1:], (None,))
            r = c.post("/api/auth/federation/begin", "isto não é json", content_type="application/json")   # corpo ruim não vira 500
            self.assertEqual(r.status_code, 200)
            self.assertEqual(begin.call_args.args[1:], (None,))
        self.assertEqual(F.RETURN_TARGETS, {"marizetes", "bancada"})

    def test_callback_returns_to_marizetes_after_renewal(self):
        user = get_user_model().objects.create(username="mz_renovou")

        def finish(fed, request):
            request.dota86_return_to = "marizetes"
            return user
        with patch.object(F.AccountFederation, "finish", autospec=True, side_effect=finish):
            r = Client().get("/api/auth/federation/callback?state=x&code=y")
        self.assertTrue(r["Location"].endswith("#/marizetes"))


def session_client(token_ttl=900, sub="conta-1"):
    """Cliente HTTP já logado com a conta Marizverso (sessão de servidor + token guardado), sem rede."""
    fed = F.configured()
    req = request_with_session()
    user = fed.bind(req, {"sub": sub, "iss": ISSUER}, {"sub": sub, "email": "ana@example.com", "email_verified": True},
                    proof(sub, exp=time.time() + token_ttl), "token-de-acesso")
    client = Client()
    client.cookies[settings.SESSION_COOKIE_NAME] = req.session.session_key
    return client, user


@override_settings(**CENTRAL)
class TokenExpiryApiTests(TestCase):
    def test_wallet_page_with_expired_token_keeps_player_logged_in(self):
        client, _ = session_client(token_ttl=-5)
        r = client.get("/api/wallet")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["snapshot_error"], "federation_token_expired")
        self.assertEqual(client.get("/api/me").status_code, 200)          # continua logado: nada de voltar ao login
        self.assertEqual(client.get("/api/wallet").json()["snapshot_error"], "federation_token_expired")

    def test_purchase_with_expired_token_moves_nothing(self):
        client, user = session_client(token_ttl=-5)
        r = client.post("/api/wallet/intents", {"product": "dota86_vip"}, content_type="application/json")
        self.assertEqual((r.status_code, r.json()["error"]), (401, "federation_token_expired"))
        r = client.post("/api/wallet/intents/" + str(uuid.uuid4()), {"key": str(uuid.uuid4())}, content_type="application/json")
        self.assertEqual((r.status_code, r.json()["error"]), (401, "federation_token_expired"))
        self.assertEqual(WalletIntent.objects.count(), 0)
        self.assertEqual(client.get("/api/me").status_code, 200)

    def test_central_down_keeps_player_logged_in(self):
        client, _ = session_client()
        with patch.object(F.AccountFederation, "introspect", side_effect=OSError("rede")):
            r = client.get("/api/wallet")
        self.assertEqual(r.json()["snapshot_error"], "federation_unavailable")
        self.assertEqual(client.get("/api/me").status_code, 200)

    def test_revoked_session_still_ends_the_game_session(self):
        client, _ = session_client()
        with patch.object(F.AccountFederation, "introspect", side_effect=F.FederationError("federation_session_revoked")):
            r = client.get("/api/wallet")
        self.assertEqual(r.json()["snapshot_error"], "federation_session_revoked")
        self.assertEqual(client.get("/api/me").status_code, 401)


class FakeCentral:
    """Carteira do central em memória: intenções, compra, fila (lease) e ack."""

    def __init__(self, balance=100, price=3):
        self.balance, self.price, self.intents, self.purchases, self.queue, self.acks = balance, price, {}, {}, [], []

    def call(self, path, *, data=None, token=None):
        if path == "/intents":
            self.intents[data["intentId"]] = data
            return {"intentId": data["intentId"], "price": self.price, "currency": "Marizetes", "expiresAt": data["expiresAt"]}
        if path == "/purchases":
            intent = self.intents[data["intentId"]]
            if self.balance < self.price:
                raise W.WalletError("insufficient_balance", 409)
            self.balance -= self.price
            pid = str(uuid.uuid4())
            self.purchases[pid] = intent
            self.queue.append({"eventId": str(uuid.uuid4()), "purchaseId": pid, "intentId": intent["intentId"],
                               "subject": intent["subject"], "product": intent["product"],
                               "quantity": intent["quantity"], "fingerprint": intent["fingerprint"], "action": "apply"})
            return {"purchaseId": pid, "intentId": intent["intentId"], "state": "pending_delivery",
                    "receipt": {"id": "debito", "price": self.price, "currency": "Marizetes"},
                    "snapshot": {"accountId": intent["subject"], "balance": self.balance}}
        if path == "/projections/lease":
            return {"events": list(self.queue)}
        if path.startswith("/projections/"):
            self.acks.append(path)
            self.queue = [e for e in self.queue if e["eventId"] not in path]
            return {"state": "delivered"}
        if path == "/snapshot":
            return {"snapshot": {"balance": self.balance, "currency": "Marizetes"}}
        raise AssertionError(path)


def make_player(name="ana"):
    user = get_user_model().objects.create(username=name)
    return S.ensure_player(user)


@override_settings(**CENTRAL)
class WalletTests(TestCase):
    def setUp(self):
        self.p = make_player()
        self.central = FakeCentral()
        self.patches = [patch.object(W, "delegated", return_value=("conta-1", "token")),
                        patch.object(W, "configured_wallet", return_value=self.central)]
        for x in self.patches:
            x.start()
        self.req = RequestFactory().post("/api/wallet/intents")

    def tearDown(self):
        for x in self.patches:
            x.stop()

    def buy(self):
        intent = W.prepare(self.req, self.p, "dota86_vip")["intent"]
        return W.confirm(self.req, self.p, intent["id"], str(uuid.uuid4()))

    def test_prepare_registers_and_reuses_intent(self):
        a = W.prepare(self.req, self.p, "dota86_vip")["intent"]
        b = W.prepare(self.req, self.p, "dota86_vip")["intent"]
        self.assertEqual(a["id"], b["id"])
        self.assertEqual((a["price"], a["currency"], a["state"]), (3, "Marizetes", "registered"))
        sent = self.central.intents[a["id"]]
        intent = WalletIntent.objects.get(pk=a["id"])
        self.assertEqual(sent["fingerprint"], W.fingerprint(intent))
        with self.assertRaises(W.WalletError):
            W.prepare(self.req, self.p, "pontos")                 # Marizetes nunca compram Pontos

    def test_purchase_delivers_30_days_and_doubles_free_chests(self):
        self.assertEqual(S.open_chest(self.p.pk, "free") and 1, 1)
        with self.assertRaises(S.GameError):
            S.open_chest(self.p.pk, "free")                      # gratuito: 1 por dia
        body, status = self.buy()
        self.assertEqual((status, body["intent"]["state"]), (200, "delivered"))
        self.p.refresh_from_db()
        self.assertTrue(self.p.is_subscriber)
        self.assertAlmostEqual((self.p.subscriber_until - timezone.now()).days, 29, delta=1)
        S.open_chest(self.p.pk, "free")                          # assinante: 2 por dia
        self.assertEqual(self.central.balance, 97)
        self.assertEqual(len(self.central.acks), 1)
        self.assertTrue(Ledger.objects.filter(player=self.p, action="marizetes_delivery").exists())

    def test_second_purchase_stacks(self):
        self.buy()
        first = WalletIntent.objects.get().pk
        self.buy()
        self.assertEqual(WalletIntent.objects.exclude(pk=first).get().state, "delivered")
        self.p.refresh_from_db()
        self.assertAlmostEqual((self.p.subscriber_until - timezone.now()).days, 59, delta=1)

    def test_insufficient_balance_returns_to_registered(self):
        self.central.balance = 2
        intent = W.prepare(self.req, self.p, "dota86_vip")["intent"]
        with self.assertRaises(W.WalletError):
            W.confirm(self.req, self.p, intent["id"], str(uuid.uuid4()))
        self.assertEqual(WalletIntent.objects.get(pk=intent["id"]).state, "registered")
        self.p.refresh_from_db()
        self.assertFalse(self.p.is_subscriber)

    def test_price_mismatch_does_not_allow_a_purchase(self):
        self.central.price = 5
        with self.assertRaisesMessage(W.WalletError, "wallet_price_mismatch"):
            W.prepare(self.req, self.p, "dota86_vip")
        intent = self.p.wallet_intents.get()
        with self.assertRaisesMessage(W.WalletError, "wallet_price_mismatch"):
            W.confirm(self.req, self.p, str(intent.pk), str(uuid.uuid4()))
        self.assertEqual(self.central.balance, 100)
        self.assertFalse(self.central.purchases)

    def test_projection_is_idempotent_and_refuses_tampering(self):
        intent = W.prepare(self.req, self.p, "dota86_vip")["intent"]
        row = WalletIntent.objects.get(pk=intent["id"])
        event = {"eventId": str(uuid.uuid4()), "purchaseId": str(uuid.uuid4()), "intentId": intent["id"],
                 "subject": "conta-1", "product": "dota86_vip", "quantity": 1, "fingerprint": row.fingerprint,
                 "action": "apply"}
        for key, value in [("subject", "outra"), ("quantity", 2), ("quantity", True), ("fingerprint", "0" * 64),
                           ("product", "outro"), ("action", "dar")]:
            with self.assertRaises(W.WalletError):
                W.project({**event, key: value})
        with self.assertRaises(W.WalletError):
            W.project({**event, "extra": 1})
        self.assertEqual(W.project(event), "applied")
        until = WalletIntent.objects.get(pk=intent["id"]).player.subscriber_until
        self.assertEqual(W.project(event), "applied")            # repetir não soma de novo
        self.p.refresh_from_db()
        self.assertEqual(self.p.subscriber_until, until)
        with self.assertRaises(W.WalletError):                  # outro evento para a mesma intenção
            W.project({**event, "eventId": str(uuid.uuid4()), "purchaseId": str(uuid.uuid4())})
        self.assertEqual(WalletDelivery.objects.count(), 1)

    def test_void_never_grants(self):
        intent = W.prepare(self.req, self.p, "dota86_vip")["intent"]
        row = WalletIntent.objects.get(pk=intent["id"])
        event = {"eventId": str(uuid.uuid4()), "purchaseId": str(uuid.uuid4()), "intentId": intent["id"],
                 "subject": "conta-1", "product": "dota86_vip", "quantity": 1, "fingerprint": row.fingerprint,
                 "action": "void"}
        self.assertEqual(W.project(event), "void")
        self.p.refresh_from_db()
        self.assertFalse(self.p.is_subscriber)
        with self.assertRaises(W.WalletError):                  # apply depois do void é recusado
            W.project({**event, "eventId": str(uuid.uuid4()), "action": "apply"})

    def test_expired_subscription(self):
        self.p.subscriber_until = timezone.now() - timedelta(minutes=1)
        self.assertFalse(self.p.is_subscriber)

    def test_wallet_api(self):
        c = Client()
        c.force_login(self.p.user)
        data = c.get("/api/wallet").json()
        self.assertEqual(data["snapshot"]["balance"], 100)
        r = c.post("/api/wallet/intents", '{"product": "dota86_vip"}', content_type="application/json")
        intent = r.json()["intent"]
        r = c.post(f"/api/wallet/intents/{intent['id']}", f'{{"key": "{uuid.uuid4()}"}}', content_type="application/json")
        self.assertEqual(r.json()["intent"]["state"], "delivered")
        self.assertTrue(c.get("/api/me").json()["subscriber"])


class BundleTests(TestCase):
    """PLAN-DOTA86-014/023: pacotes de 1, 3 e 6 meses (sem desconto), escondidos até o central ter os produtos."""

    def setUp(self):
        self.p = make_player()
        self.central = FakeCentral()
        self.patches = [patch.object(W, "delegated", return_value=("conta-1", "token")),
                        patch.object(W, "configured_wallet", return_value=self.central)]
        for x in self.patches:
            x.start()
        self.req = RequestFactory().post("/api/wallet/intents")

    def tearDown(self):
        for x in self.patches:
            x.stop()

    def buy(self, product, price):
        self.central.price = price
        intent = W.prepare(self.req, self.p, product)["intent"]
        return W.confirm(self.req, self.p, intent["id"], str(uuid.uuid4()))

    def test_prices_and_days(self):
        got = {k: (v["price"], v["days"]) for k, v in E.MARIZETE_PRODUCTS.items()}
        self.assertEqual(got, {"dota86_vip": (3, 30), "dota86_vip_3m": (9, 90), "dota86_vip_6m": (18, 180)})
        self.assertNotIn("dota86_vip_12m", E.MARIZETE_PRODUCTS)            # o pacote de 12 meses deixou de existir
        per_month = {v["price"] / v["months"] for v in E.MARIZETE_PRODUCTS.values()}
        self.assertEqual(per_month, {3})                                   # sem desconto: o mês custa o mesmo em todos

    def test_bundles_hidden_until_central_has_them(self):
        self.assertEqual(list(W.products()), ["dota86_vip"])
        with self.assertRaises(W.WalletError):
            W.prepare(self.req, self.p, "dota86_vip_3m")

    @override_settings(WALLET_BUNDLES_ENABLED=True)
    def test_bundle_delivers_and_stacks(self):
        self.assertEqual(W.products()["dota86_vip_6m"]["full_price"], 18)
        body, status = self.buy("dota86_vip_3m", 9)
        self.assertEqual((status, body["intent"]["state"], body["intent"]["price"]), (200, "delivered", 9))
        self.buy("dota86_vip", 3)
        self.p.refresh_from_db()
        self.assertAlmostEqual((self.p.subscriber_until - timezone.now()).days, 119, delta=1)
        self.assertEqual(self.central.balance, 100 - 9 - 3)

    @override_settings(WALLET_BUNDLES_ENABLED=True)
    def test_wallet_api_lists_bundles_in_order(self):
        c = Client()
        c.force_login(self.p.user)
        data = c.get("/api/wallet").json()
        self.assertEqual(list(data["products"]), ["dota86_vip", "dota86_vip_3m", "dota86_vip_6m"])


class CentralWalletConfigTests(TestCase):
    @override_settings(**CENTRAL)
    def test_resource_must_be_fixed_https_same_origin(self):
        W.CentralWallet(RESOURCE, SECRET)
        for resource in ("http://central.example" + W.WALLET_PATH, "https://central.example/api/internal/ruth-wallet/v1",
                         "https://outro.example" + W.WALLET_PATH, RESOURCE + "?x=1"):
            with self.assertRaises(ValueError):
                W.CentralWallet(resource, SECRET)
        with self.assertRaises(ValueError):
            W.CentralWallet(RESOURCE, "curto")

    @override_settings(**CENTRAL)
    def test_unknown_path_refused(self):
        with self.assertRaises(W.WalletError):
            W.CentralWallet(RESOURCE, SECRET).call("/../admin")

    def test_disabled_by_default(self):
        self.assertFalse(W.enabled())          # carteira desligada no dev local e no dota86-dev (rc6a)
        # a conta Marizverso só liga com DOTA86_FEDERATION_ENABLED=1 (o dota86-dev liga; a suíte roda lá também, B-D0)
        if os.environ.get("DOTA86_FEDERATION_ENABLED") != "1":
            self.assertFalse(F.enabled())
