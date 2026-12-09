"""Configuração do Django do Dota86. Tudo por variável de ambiente; ver DEPLOY.md (perfil de produção, B-D0)."""
import os
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
DOTA86_MARKET_ENABLED = os.environ.get("DOTA86_MARKET_ENABLED") == "1"
DOTA86_MARKET_FEED_ON = os.environ.get("DOTA86_MARKET_FEED_ON") == "1"     # Feed de drops (PLAN-DOTA86-080); pede o Mercado
_market_pilot = os.environ.get("DOTA86_MARKET_PILOT_IDS", "")
DOTA86_MARKET_PILOT_IDS = (None if _market_pilot.strip() == "*" or (DEBUG and not _market_pilot) else
                           frozenset(int(value.strip()) for value in _market_pilot.split(",") if value.strip()))
ALLOWED_HOSTS = [h.strip() for h in os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,api").split(",") if h.strip()]

# Chaves de desenvolvimento conhecidas: nunca valem com DEBUG=0.
_DEV_SECRETS = {"dev-only-not-a-secret", "dota86-dev-only", ""}


def _require(name: str, value: str, min_len: int = 1) -> None:
    """Com DEBUG=0 a API não sobe sem o segredo (nada de padrão inseguro em produção)."""
    if value in _DEV_SECRETS or len(value) < min_len:
        raise RuntimeError(f"{name} ausente ou inseguro com DJANGO_DEBUG=0")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "game",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "game.activity.ActivityMiddleware",       # DailyActivity para as métricas (só /api/ autenticado)
]

ROOT_URLCONF = "dota86_api.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
WSGI_APPLICATION = "dota86_api.wsgi.application"

DATABASES = {"default": {
    "ENGINE": "django.db.backends.postgresql",
    "HOST": os.environ.get("POSTGRES_HOST", "db"),
    "NAME": os.environ.get("POSTGRES_DB", "dota86"),
    "USER": os.environ.get("POSTGRES_USER", "dota86"),
    "PASSWORD": os.environ.get("POSTGRES_PASSWORD", ""),
}}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
LANGUAGE_CODE = "pt-br"
TIME_ZONE = "America/Sao_Paulo"
DOTA86_MISSIONS_START = os.environ.get("DOTA86_MISSIONS_START", "2026-12-05")
DOTA86_MISSIONS_CYCLE_START = os.environ.get("DOTA86_MISSIONS_CYCLE_START", "")
if DOTA86_MISSIONS_CYCLE_START:
    _mission_cutover = date.fromisoformat(DOTA86_MISSIONS_CYCLE_START)
    if _mission_cutover.weekday() or _mission_cutover < date.fromisoformat(DOTA86_MISSIONS_START):
        raise ValueError("DOTA86_MISSIONS_CYCLE_START deve ser uma segunda-feira a partir do início das missões.")
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"

# Motor da partida só para conferir no local (SPEC-DOTA86-023 J3): "fights" liga o motor por lutas. Sem DEBUG,
# a variável é ignorada e vale o que está em dota86/rules.py.
DOTA86_MATCH_ENGINE = os.environ.get("DOTA86_MATCH_ENGINE", "") if DEBUG else ""
# Combate novo (PLAN-DOTA86-075): desligado por padrão, em qualquer ambiente. Liga só com DOTA86_COMBAT_V2=1 (também em produção).
DOTA86_COMBAT_V2 = os.environ.get("DOTA86_COMBAT_V2") == "1"

# Login de desenvolvimento (só com DEBUG). A conta Marizverso entra por OIDC (abaixo).
DOTA86_DEV_LOGIN = DEBUG

# --- Conta Marizverso e carteira (PLAN-DOTA86-004; mesmo padrão da Ruth) ------------------
# Tudo desligado por padrão. Segredos só por variável de ambiente; nada de segredo no repositório.
LOCAL = DEBUG
SESSION_ENGINE = "django.contrib.sessions.backends.db"     # a federação guarda o token cifrado no servidor
PUBLIC_APP_URL = os.environ.get("DOTA86_PUBLIC_URL", "http://127.0.0.1:5173")
# O front chega pelo proxy do Vite (Host = api), então o Django precisa confiar na origem pública do site
# para aceitar POSTs do navegador (achado do playtest de 2026-11-30: dev-login dava 403).
CSRF_TRUSTED_ORIGINS = [PUBLIC_APP_URL.rstrip("/")] + (["http://localhost:5173", "http://127.0.0.1:5173"] if DEBUG else [])
FEDERATION_ENABLED = os.environ.get("DOTA86_FEDERATION_ENABLED") == "1"
OIDC_ISSUER = os.environ.get("DOTA86_OIDC_ISSUER", "")
OIDC_CLIENT_ID = os.environ.get("DOTA86_OIDC_CLIENT_ID", "")
OIDC_CLIENT_SECRET = os.environ.get("DOTA86_OIDC_CLIENT_SECRET", "")
OIDC_CALLBACK = os.environ.get("DOTA86_OIDC_CALLBACK", PUBLIC_APP_URL.rstrip("/") + "/api/auth/federation/callback")
OIDC_WALLET_RESOURCE = os.environ.get("DOTA86_OIDC_WALLET_RESOURCE", "")
FEDERATION_TOKEN_KEY = os.environ.get("DOTA86_FEDERATION_TOKEN_KEY", "")     # chave Fernet
WALLET_ENABLED = os.environ.get("DOTA86_WALLET_ENABLED") == "1"
# pacotes de 3, 6 e 12 meses (PLAN-DOTA86-014): só depois que o central cadastrar os mesmos produtos
WALLET_BUNDLES_ENABLED = os.environ.get("DOTA86_WALLET_BUNDLES_ENABLED") == "1"
# Melhorias por 1 Marizete (PLAN-DOTA86-038): só depois que o central cadastrar os produtos dota86_perk_*
WALLET_PERKS_ENABLED = os.environ.get("DOTA86_WALLET_PERKS_ENABLED") == "1"
VIP_SHOP_ENABLED = os.environ.get("DOTA86_VIP_SHOP_ENABLED") == "1"
VIP_SHOP_SANDBOX = os.environ.get("DOTA86_VIP_SHOP_SANDBOX") == "1"
# Porta de entrada dos Diamantes (PLAN-DOTA86-073 §4): vazio = fechada; "marizetes" = conversão 1:1 pela Central.
DIAMOND_SOURCE = os.environ.get("DOTA86_DIAMOND_SOURCE", "")
# Só no ambiente de testes: aceita Diamantes convertidos de saldo de teste. Na estreia fica desligado.
DIAMOND_ACCEPT_TEST = os.environ.get("DOTA86_DIAMOND_ACCEPT_TEST") == "1"
PVP_DIAMONDS_SANDBOX = os.environ.get("DOTA86_PVP_DIAMONDS_SANDBOX") == "1"
# Arte das cartas (PLAN-DOTA86-009 C3): "official" mostra imagens de herói/item (© Valve) baixadas por
# tools/art_fetch.py. Padrão "procedural": ligar só em desenvolvimento e no playtest fechado, nunca no beta aberto
# antes da revisão de IP.
DOTA86_ART = os.environ.get("DOTA86_ART", "procedural")
if DOTA86_ART not in ("procedural", "official"):
    raise RuntimeError("DOTA86_ART precisa ser procedural ou official")
WALLET_PROJECTOR_SECRET = os.environ.get("DOTA86_WALLET_PROJECTOR_SECRET", "")
if WALLET_ENABLED and not FEDERATION_ENABLED:
    raise RuntimeError("A carteira exige a conta Marizverso (DOTA86_FEDERATION_ENABLED=1)")

# --- Métricas agregadas para o painel do site (GET /api/internal/metrics/v1) --------------------------------
# Desligado por padrão: sem DOTA86_METRICS_TOKEN a rota responde 503 `disabled`. O token (≥ 32 bytes) só vem de
# variável de ambiente (gerar: python -c "import secrets; print(secrets.token_urlsafe(48))"); nada versionado.
METRICS_TOKEN = os.environ.get("DOTA86_METRICS_TOKEN", "")
METRICS_ENV = os.environ.get("DOTA86_METRICS_ENV", "dev")           # dev | staging | prod: o ambiente que esta instância é
METRICS_BUILD_ID = os.environ.get("DOTA86_BUILD_ID", "")           # opcional (ex.: commit curto do pacote)
if METRICS_TOKEN and len(METRICS_TOKEN.encode()) < 32:
    raise RuntimeError("DOTA86_METRICS_TOKEN precisa ter ao menos 32 bytes")
if METRICS_ENV not in ("dev", "staging", "prod"):
    raise RuntimeError("DOTA86_METRICS_ENV precisa ser dev, staging ou prod")

# --- Perfil de produção (DJANGO_DEBUG=0; dota86-dev, passagem B-D0 §3 e §8) ------------------------------
# TLS termina no Traefik; o nginx da imagem web repassa /api/ para cá com X-Forwarded-Proto.
if not DEBUG:
    _require("DJANGO_SECRET_KEY", SECRET_KEY, 32)
    _require("POSTGRES_PASSWORD", DATABASES["default"]["PASSWORD"], 16)
    if not PUBLIC_APP_URL.startswith("https://"):
        raise RuntimeError("DOTA86_PUBLIC_URL precisa ser https:// com DJANGO_DEBUG=0")
    if FEDERATION_ENABLED:
        for _n, _v in (("DOTA86_OIDC_ISSUER", OIDC_ISSUER), ("DOTA86_OIDC_CLIENT_ID", OIDC_CLIENT_ID),
                       ("DOTA86_OIDC_CLIENT_SECRET", OIDC_CLIENT_SECRET), ("DOTA86_FEDERATION_TOKEN_KEY", FEDERATION_TOKEN_KEY)):
            _require(_n, _v)
    if WALLET_ENABLED:
        _require("DOTA86_WALLET_PROJECTOR_SECRET", WALLET_PROJECTOR_SECRET, 32)
    CSRF_TRUSTED_ORIGINS = [PUBLIC_APP_URL.rstrip("/")]
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "same-origin"
    X_FRAME_OPTIONS = "DENY"
    # HSTS e redirecionamento para https ficam no Traefik: o healthcheck interno fala http com Host "api".
    SILENCED_SYSTEM_CHECKS = ["security.W004", "security.W008"]

# Logs no stdout (docker logs): erros 500 aparecem com DEBUG=0.
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {"django.request": {"handlers": ["console"], "level": "ERROR", "propagate": False}},
}

# Pacote Fundador (PLAN-DOTA86-033): desligado por padrão; precisa de ON=1 e da data de encerramento (AAAA-MM-DD).
# Roleta (SPEC-DOTA86-047): desligada por padrão; sem ela não há menu e as rotas respondem 404.
DOTA86_WHEEL_ON = os.environ.get("DOTA86_WHEEL_ON") == "1"
# Roleta paga Diamantes no lugar do mês de Dotinha+ (PLAN-DOTA86-073); só vale com a Loja VIP ligada.
WHEEL_DIAMONDS = os.environ.get("DOTA86_WHEEL_DIAMONDS") == "1"
# Patrocínio (PLAN-DOTA86-064): desligado por padrão; sem ele as rotas respondem 404.
DOTA86_SPONSORSHIP_ON = os.environ.get("DOTA86_SPONSORSHIP_ON") == "1"
# Comunidade (PLAN-DOTA86-068): desligada por padrão; sem ela as rotas respondem 404.
DOTA86_COMMUNITY_ON = os.environ.get("DOTA86_COMMUNITY_ON") == "1"
DOTA86_POSTS_ON = os.environ.get("DOTA86_POSTS_ON") == "1"      # Mural (PLAN-DOTA86-071); pede a Comunidade

DOTA86_FOUNDER_ON = os.environ.get("DOTA86_FOUNDER_ON") == "1"
DOTA86_FOUNDER_UNTIL = os.environ.get("DOTA86_FOUNDER_UNTIL", "")
DOTA86_FOUNDER_AUDIENCE = os.environ.get("DOTA86_FOUNDER_AUDIENCE") or "playtesters"   # "all" = qualquer conta
DOTA86_FOUNDER_PIX = os.environ.get("DOTA86_FOUNDER_PIX") or "00020126670014BR.GOV.BCB.PIX0120marizada86@gmail.com0221Obrigado pela doação!520400005303986540529.905802BR5923GUILHERME MARIZ HOLANDA6008BRASILIA62210517Dotinha86fundador6304EE9F"
DOTA86_FOUNDER_EMAIL = os.environ.get("DOTA86_FOUNDER_EMAIL") or "marizada86@gmail.com"
DOTA86_FOUNDER_RECEIVER = os.environ.get("DOTA86_FOUNDER_RECEIVER") or "GUILHERME MARIZ HOLANDA"
# GET /api/internal/founder/v1 (avisos de pagamento para o painel do site, SPEC-DOTA86-041). Vazio = desligado.
DOTA86_FOUNDER_TOKEN = os.environ.get("DOTA86_FOUNDER_TOKEN", "")
if DOTA86_FOUNDER_TOKEN and len(DOTA86_FOUNDER_TOKEN.encode()) < 32:
    raise RuntimeError("DOTA86_FOUNDER_TOKEN precisa ter ao menos 32 bytes")
