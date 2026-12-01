"""Perfil de produção do dota86-dev (passagem do site B-D0 §3 e §8).

- Com DJANGO_DEBUG=0 a API não sobe sem segredo, com segredo de dev ou com URL pública sem https.
- Com DJANGO_DEBUG=0 o login de desenvolvimento fica desligado e é recusado (sem criar conta).
- /api/health responde 200 sem login e sem banco, com o Host interno "api".
"""
import json
import os
import subprocess
import sys
from pathlib import Path

from django.contrib.auth import get_user_model
from django.test import Client, SimpleTestCase, TestCase, override_settings

API_DIR = Path(__file__).resolve().parents[1]

# Valores de teste com o tamanho de segredos reais (não são segredos: só servem a este teste).
GOOD = {
    "DJANGO_DEBUG": "0",
    "DJANGO_SECRET_KEY": "t" * 50,
    "POSTGRES_PASSWORD": "p" * 32,
    "DJANGO_ALLOWED_HOSTS": "dota86-dev.marizverso.com,api",
    "DOTA86_PUBLIC_URL": "https://dota86-dev.marizverso.com",
    "DOTA86_FEDERATION_ENABLED": "1",
    "DOTA86_OIDC_ISSUER": "https://marizverso.com/api/account-auth",
    "DOTA86_OIDC_CLIENT_ID": "dota86",
    "DOTA86_OIDC_CLIENT_SECRET": "s" * 40,
    "DOTA86_FEDERATION_TOKEN_KEY": "k" * 44,
    "DOTA86_WALLET_ENABLED": "0",
    "DOTA86_ART": "official",  # o que o docker-compose.prod.yml passa (decisão do dono, 2026-12-01)
}

PROBE = (
    "import json, django; from django.conf import settings; django.setup();"
    "print(json.dumps({k: getattr(settings, k, None) for k in ('DEBUG', 'DOTA86_DEV_LOGIN', 'SESSION_COOKIE_SECURE',"
    " 'CSRF_COOKIE_SECURE', 'CSRF_TRUSTED_ORIGINS', 'SECURE_PROXY_SSL_HEADER', 'ALLOWED_HOSTS', 'DOTA86_ART')}))"
)


def load_settings(**over):
    """Carrega o settings num processo novo com o ambiente dado. Devolve (código de saída, stdout, stderr)."""
    env = {k: v for k, v in os.environ.items() if not k.startswith(("DJANGO_", "DOTA86_", "POSTGRES_"))}
    env.update(GOOD)
    for k, v in over.items():
        if v is None:
            env.pop(k, None)
        else:
            env[k] = v
    env["DJANGO_SETTINGS_MODULE"] = "dota86_api.settings"
    r = subprocess.run([sys.executable, "-c", PROBE], cwd=API_DIR, env=env, capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout, r.stderr


class ProdSettingsTests(SimpleTestCase):
    def test_perfil_de_producao(self):
        code, out, err = load_settings()
        self.assertEqual(code, 0, err)
        s = json.loads(out.strip().splitlines()[-1])
        self.assertIs(s["DEBUG"], False)
        self.assertIs(s["DOTA86_DEV_LOGIN"], False)
        self.assertIs(s["SESSION_COOKIE_SECURE"], True)
        self.assertIs(s["CSRF_COOKIE_SECURE"], True)
        self.assertEqual(s["CSRF_TRUSTED_ORIGINS"], ["https://dota86-dev.marizverso.com"])
        self.assertEqual(s["SECURE_PROXY_SSL_HEADER"], ["HTTP_X_FORWARDED_PROTO", "https"])
        self.assertEqual(s["ALLOWED_HOSTS"], ["dota86-dev.marizverso.com", "api"])
        self.assertEqual(s["DOTA86_ART"], "official")

    def test_nao_sobe_sem_segredo_ou_com_segredo_de_dev(self):
        casos = {
            "DJANGO_SECRET_KEY": "dev-only-not-a-secret",
            "POSTGRES_PASSWORD": "dota86-dev-only",
            "DOTA86_OIDC_CLIENT_SECRET": None,
            "DOTA86_FEDERATION_TOKEN_KEY": "",
            "DOTA86_PUBLIC_URL": "http://dota86-dev.marizverso.com",
        }
        for k, v in casos.items():
            with self.subTest(k):
                code, _, err = load_settings(**{k: v})
                self.assertNotEqual(code, 0)
                self.assertIn("RuntimeError", err)

    def test_carteira_ligada_exige_segredo_do_projetor(self):
        code, _, err = load_settings(DOTA86_WALLET_ENABLED="1", DOTA86_WALLET_PROJECTOR_SECRET=None)
        self.assertNotEqual(code, 0)
        self.assertIn("DOTA86_WALLET_PROJECTOR_SECRET", err)


@override_settings(DOTA86_DEV_LOGIN=False)
class DevLoginOffTests(TestCase):
    def test_login_de_dev_recusado_sem_criar_conta(self):
        c = Client()
        r = c.post("/api/auth/dev-login", json.dumps({"username": "intruso"}), content_type="application/json")
        self.assertEqual(r.status_code, 403)
        self.assertFalse(get_user_model().objects.filter(username="intruso").exists())
        self.assertEqual(c.get("/api/me").status_code, 401)
        self.assertIs(c.get("/api/auth/mode").json()["dev"], False)


class HealthTests(TestCase):
    def test_health_sem_login_e_sem_banco(self):
        with self.assertNumQueries(0):
            r = Client().get("/api/health", HTTP_HOST="api")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json(), {"ok": True})
