"""Login com a conta Marizverso (PLAN-DOTA86-004): OIDC no mesmo padrão da Ruth.

Adaptado de apps/ruth/backend/ruth_api/runtime_federation.py (D:/dev/marizverso.com):
Authorization Code + PKCE S256 contra o central (Better Auth), origem fixa (sem redirecionamento
nem endpoint vindo do navegador), token de acesso cifrado (Fernet) numa sessão de servidor,
introspecção no central antes de cada operação com Marizetes, revogação no logout.

Diferença da Ruth: o Dota86 não tem conta local com senha, então não há fluxo de vínculo; o
1º login cria o usuário (e o jogador, com os baús iniciais) ligado ao `sub` da conta central.
"""
from __future__ import annotations

import json
import secrets
import time
from datetime import datetime, timedelta, timezone as dt_timezone
from urllib.parse import parse_qs, urlsplit

from django.conf import settings
from django.contrib.auth import get_user_model, login, logout
from django.core.validators import validate_email
from django.db import IntegrityError, transaction

from .models import FederatedIdentity, FederatedSession

SCOPES = "openid profile email wallet:read dota86:purchase"
RETURN_TARGETS = {"marizetes", "bancada"}      # para onde o callback pode devolver o jogador depois de "Renovar" (SPEC-DOTA86-018)


class FederationError(Exception):
    def __init__(self, code: str, status: int = 401):
        self.code, self.status = code, status
        super().__init__(code)


def origin(value: str):
    parsed = urlsplit(value)
    if parsed.username or parsed.password or parsed.fragment:
        raise ValueError("Fixed origin required")
    return parsed.scheme, parsed.hostname, parsed.port or (443 if parsed.scheme == "https" else 80)


def _pinned_session_cls():
    from authlib.integrations.requests_client import OAuth2Session

    class PinnedSession(OAuth2Session):
        """Só fala com a origem do emissor, sem redirecionamento, com resposta limitada."""
        expected_origin = None

        def request(self, method, url, **kwargs):
            if self.expected_origin is None or origin(url) != self.expected_origin:
                raise FederationError("federation_endpoint_refused")
            kwargs.update(timeout=(3, 5), allow_redirects=False, verify=True, stream=True)
            response = super().request(method, url, **kwargs)
            if 300 <= response.status_code < 400:
                response.close()
                raise FederationError("federation_redirect_refused")
            chunks, size = [], 0
            try:
                for chunk in response.iter_content(8192):
                    size += len(chunk)
                    if size > 262144:
                        raise FederationError("federation_response_too_large")
                    chunks.append(chunk)
                response._content = b"".join(chunks)
                response._content_consumed = True
            finally:
                response.close()
            return response

    return PinnedSession


class AccountFederation:
    def __init__(self, *, issuer, client_id, client_secret, callback, wallet_resource, token_key):
        for value in (issuer, callback, wallet_resource):
            parsed = urlsplit(value)
            if parsed.query or parsed.fragment or parsed.username or parsed.password or not parsed.hostname:
                raise ValueError("Fixed federation URL required")
            local_http = settings.LOCAL and parsed.scheme == "http" and parsed.hostname in ("127.0.0.1", "host.docker.internal")
            if parsed.scheme != "https" and not local_http:
                raise ValueError("HTTPS federation required")
        if origin(wallet_resource) != origin(issuer) or not client_id or not client_secret:
            raise ValueError("Explicit federation configuration required")
        if settings.SESSION_ENGINE != "django.contrib.sessions.backends.db":
            raise ValueError("Server-side database sessions required")
        from authlib.integrations.django_client import OAuth
        from authlib.integrations.django_client.apps import DjangoOAuth2App
        from cryptography.fernet import Fernet

        pinned_cls, pinned_origin = _pinned_session_cls(), origin(issuer)

        class PinnedDjangoApp(DjangoOAuth2App):
            client_cls = pinned_cls

            def _get_session(self):
                client = super()._get_session()
                client.expected_origin = pinned_origin
                return client

            def _get_oauth_client(self, **metadata):
                client = super()._get_oauth_client(**metadata)
                client.expected_origin = pinned_origin
                return client

        self.pinned_cls, self.pinned_origin = pinned_cls, pinned_origin
        self.issuer, self.callback = issuer.rstrip("/"), callback
        self.client_id, self.client_secret, self.wallet_resource = client_id, client_secret, wallet_resource
        self.cipher = Fernet(token_key.encode() if isinstance(token_key, str) else token_key)
        self.client = OAuth().register(
            "marizverso", client_id=client_id, client_secret=client_secret, client_cls=PinnedDjangoApp,
            server_metadata_url=self.issuer + "/.well-known/openid-configuration",
            client_kwargs={"scope": SCOPES, "code_challenge_method": "S256",
                           "token_endpoint_auth_method": "client_secret_basic"},
            access_token_params={"resource": wallet_resource})

    # --- metadados e introspecção -------------------------------------------------
    def metadata(self) -> dict:
        metadata = self.client.load_server_metadata()
        if metadata.get("issuer") != self.issuer:
            raise FederationError("federation_issuer_refused")
        if "RS256" not in metadata.get("id_token_signing_alg_values_supported", []):
            raise FederationError("federation_algorithm_refused")
        metadata["id_token_signing_alg_values_supported"] = ["RS256"]
        for field in ("authorization_endpoint", "token_endpoint", "userinfo_endpoint", "introspection_endpoint",
                      "jwks_uri", "revocation_endpoint"):
            if origin(metadata.get(field, "")) != self.pinned_origin:
                raise FederationError("federation_endpoint_refused")
        return metadata

    def introspect(self, token: str) -> dict:
        metadata = self.metadata()
        with self.pinned_cls(self.client_id, self.client_secret, token_endpoint_auth_method="client_secret_basic") as t:
            t.expected_origin = self.pinned_origin
            response = t.introspect_token(metadata["introspection_endpoint"], token=token)
            response.raise_for_status()
            value = response.json()
        return self.check_proof(value)

    def check_proof(self, value: dict) -> dict:
        audience = value.get("aud", [])
        if isinstance(audience, str):
            audience = [audience]
        if (value.get("active") is not True or value.get("client_id") != self.client_id
                or self.wallet_resource not in audience
                or not set(SCOPES.split()).issubset(set(value.get("scope", "").split()))
                or not isinstance(value.get("sub"), str) or type(value.get("identity_revision")) is not int
                or value["identity_revision"] < 0 or not isinstance(value.get("exp"), (int, float))
                or value["exp"] <= time.time()):
            raise FederationError("federation_session_revoked")
        return value

    # --- fluxo ----------------------------------------------------------------
    def begin(self, request, return_to=None):
        try:
            self.metadata()
            response = self.client.authorize_redirect(request, self.callback, resource=self.wallet_resource)
            state = parse_qs(urlsplit(response.url).query)["state"][0]
            intents = request.session.get("dota86_federation_intents", {})
            intents[state] = {"created": time.time()}
            if return_to in RETURN_TARGETS:                 # só destinos conhecidos: nunca um endereço vindo do navegador
                intents[state]["to"] = return_to
            request.session["dota86_federation_intents"] = dict(list(intents.items())[-4:])
            return response
        except FederationError:
            raise
        except Exception:
            raise FederationError("federation_unavailable", 503) from None

    def finish(self, request):
        try:
            state = request.GET.get("state", "")
            intents = request.session.get("dota86_federation_intents", {})
            context = intents.pop(state, None)
            request.session["dota86_federation_intents"] = intents
            if not context or time.time() - context["created"] > 600:
                raise FederationError("federation_state_refused")
            request.dota86_return_to = context.get("to") if context.get("to") in RETURN_TARGETS else None
            self.metadata()
            token = self.client.authorize_access_token(
                request, claims_options={"iss": {"essential": True, "value": self.issuer}}, leeway=30)
            claims = token.get("userinfo")
            if not claims or claims.get("iss") != self.issuer:
                raise FederationError("verified_identity_required")
            profile = self.client.userinfo(token=token)
            proof = self.introspect(token["access_token"])
            return self.bind(request, claims, profile, proof, token["access_token"])
        except FederationError:
            raise
        except Exception:
            # erros de OAuth podem conter tokens e query strings; nunca expor
            raise FederationError("federation_failed") from None

    def bind(self, request, claims: dict, profile: dict, proof: dict, access_token: str):
        """Valida a identidade, cria ou acha o usuário pelo (issuer, sub) e abre a sessão federada."""
        subject, email = claims.get("sub"), profile.get("email")
        if (not isinstance(subject, str) or not subject or len(subject) > 255 or profile.get("sub") != subject
                or profile.get("email_verified") is not True or not isinstance(email, str) or len(email) > 254
                or proof.get("sub") != subject):
            raise FederationError("verified_identity_required")
        validate_email(email)
        try:
            with transaction.atomic():
                binding = (FederatedIdentity.objects.select_for_update().select_related("user")
                           .filter(issuer=self.issuer, subject=subject).first())
                if binding:
                    user = binding.user
                else:
                    user = get_user_model()(username="mz_" + secrets.token_hex(12), email=email.strip().lower(),
                                            is_active=True, is_staff=False, is_superuser=False)
                    user.set_unusable_password()
                    user.save()
                    binding = FederatedIdentity.objects.create(issuer=self.issuer, subject=subject, user=user)
                if not user.is_active:
                    raise FederationError("account_disabled")
                login(request, user, backend="django.contrib.auth.backends.ModelBackend")
                request.session.save()
                FederatedSession.objects.update_or_create(session_id=request.session.session_key, defaults={
                    "binding": binding,
                    "token_ciphertext": self.cipher.encrypt(json.dumps({"access_token": access_token}).encode()),
                    "identity_revision": proof["identity_revision"],
                    "expires_at": datetime.fromtimestamp(proof["exp"], tz=dt_timezone.utc)})
                # modo playtester (PLAN-DOTA86-011): espelha o claim do central a cada login
                from . import playtest
                from .services import ensure_player
                playtest.sync_from_proof(ensure_player(user), proof)
            return user
        except IntegrityError:
            raise FederationError("identity_link_conflict", 409) from None

    def token_for(self, request):
        from django.utils import timezone
        row = (FederatedSession.objects.select_related("binding__user")
               .filter(session_id=request.session.session_key).first())
        if (not row or not request.user.is_authenticated
                or row.binding.user_id != request.user.pk or row.binding.issuer != self.issuer
                or not request.user.is_active):
            raise FederationError("federation_session_required")
        if row.expires_at <= timezone.now():
            # sessão íntegra, só o token (15 min, sem refresh) venceu: o jogador renova entrando de novo (SPEC-DOTA86-018)
            raise FederationError("federation_token_expired")
        token = json.loads(self.cipher.decrypt(bytes(row.token_ciphertext)))["access_token"]
        return row, token

    def authorize(self, request):
        """Antes de operações com Marizetes: falha fechada (SPEC-DOTA86-018).

        Só revogação (token ativo que a central não aceita mais, outro `sub` ou outra `identity_revision`) derruba a
        sessão do jogo. Token vencido ou central fora do ar negam a operação e mantêm o jogador logado."""
        from django.utils import timezone
        try:
            row, token = self.token_for(request)
        except FederationError as e:
            if e.code == "federation_token_expired":
                raise
            logout(request)
            raise FederationError("federation_session_revoked") from None
        except Exception:
            logout(request)
            raise FederationError("federation_session_revoked") from None
        try:
            proof = self.introspect(token)
        except FederationError as e:
            if e.code != "federation_session_revoked":
                raise FederationError("federation_unavailable", 503) from None
            # o token pode ter vencido entre a checagem local e a resposta da central
            if row.expires_at - timedelta(seconds=5) <= timezone.now():
                raise FederationError("federation_token_expired") from None
            logout(request)
            raise FederationError("federation_session_revoked") from None
        except Exception:
            raise FederationError("federation_unavailable", 503) from None     # rede ou resposta ruim: nega, não desloga
        if proof["sub"] != row.binding.subject or proof["identity_revision"] != row.identity_revision:
            logout(request)
            raise FederationError("federation_session_revoked")
        return row.binding.subject, token

    def sign_out(self, request):
        try:
            _, token = self.token_for(request)
            with self.pinned_cls(self.client_id, self.client_secret, token_endpoint_auth_method="client_secret_basic") as t:
                t.expected_origin = self.pinned_origin
                t.revoke_token(self.metadata()["revocation_endpoint"], token=token, token_type_hint="access_token")
        except Exception:
            pass   # o logout local sempre remove a credencial do servidor
        finally:
            logout(request)


def enabled() -> bool:
    return bool(getattr(settings, "FEDERATION_ENABLED", False))


def configured() -> AccountFederation:
    if not enabled():
        raise FederationError("federation_unavailable", 503)
    return AccountFederation(issuer=settings.OIDC_ISSUER, client_id=settings.OIDC_CLIENT_ID,
                             client_secret=settings.OIDC_CLIENT_SECRET, callback=settings.OIDC_CALLBACK,
                             wallet_resource=settings.OIDC_WALLET_RESOURCE, token_key=settings.FEDERATION_TOKEN_KEY)
