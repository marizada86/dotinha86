"""Configuração do Django do Dota86. Valores de produção virão de variáveis de ambiente (M4/VPS)."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
DEBUG = os.environ.get("DJANGO_DEBUG") == "1"
ALLOWED_HOSTS = os.environ.get("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,api").split(",")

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
USE_I18N = True
USE_TZ = True
STATIC_URL = "static/"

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
# Arte das cartas (PLAN-DOTA86-009 C3): "official" mostra imagens de herói/item (© Valve) baixadas por
# tools/art_fetch.py. Padrão "procedural": ligar só em desenvolvimento e no playtest fechado, nunca no beta aberto
# antes da revisão de IP.
DOTA86_ART = os.environ.get("DOTA86_ART", "procedural")
if DOTA86_ART not in ("procedural", "official"):
    raise RuntimeError("DOTA86_ART precisa ser procedural ou official")
WALLET_PROJECTOR_SECRET = os.environ.get("DOTA86_WALLET_PROJECTOR_SECRET", "")
if WALLET_ENABLED and not FEDERATION_ENABLED:
    raise RuntimeError("A carteira exige a conta Marizverso (DOTA86_FEDERATION_ENABLED=1)")
