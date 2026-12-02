"""Aviso da renovação semanal de Marizetes (SPEC-DOTA86-018, contrato B-D0 §6 do site).

Enquanto o Marizverso está em testes, toda quinta 00:00 (Brasília) o saldo de toda conta volta a 100. A Central faz isso;
o Dota86 só mostra um aviso, uma vez por semana. O aviso NUNCA bloqueia o jogo: qualquer falha vira "sem aviso", e nada
aqui derruba a sessão (usa `token_for`, sem `logout`). O token fica no servidor e nunca vai ao navegador.
"""
from __future__ import annotations

import json
import re
from datetime import datetime
from urllib.parse import urlsplit

from django.conf import settings

from . import federation

PATH = "/api/wallet/weekly-reset"
ACK_PATH = PATH + "/ack"
MAX_BODY = 65536
WEEK = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")        # só dígitos ASCII (nada de \d, que aceita outros alfabetos)
NONE = {"pending": False}


def available(request) -> bool:
    """Só para conta federada, com a federação ligada. Conta de desenvolvimento não tem token da Central."""
    return bool(federation.enabled() and getattr(request.user, "is_authenticated", False)
                and hasattr(request.user, "federated"))


def _url(path: str) -> str:
    """Mesma origem do emissor OIDC (nunca um endereço vindo do navegador)."""
    issuer = urlsplit(settings.OIDC_ISSUER)
    return f"{issuer.scheme}://{issuer.netloc}{path}"


def _call(request, path: str, data=None):
    """Chamada ao Central: só do servidor, HTTPS fora do local, sem proxy, sem redirecionamento, resposta limitada."""
    _, token = federation.configured().token_for(request)
    target = urlsplit(_url(path))
    local_http = settings.LOCAL and target.scheme == "http" and target.hostname in ("127.0.0.1", "host.docker.internal")
    if target.scheme != "https" and not local_http:
        raise ValueError("HTTPS required")
    if federation.origin(_url(path)) != federation.origin(settings.OIDC_ISSUER):
        raise ValueError("Same origin required")
    payload = None if data is None else json.dumps(data, separators=(",", ":")).encode()
    headers = {"Authorization": "Bearer " + token, "Accept": "application/json"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    import requests
    with requests.Session() as session:
        session.trust_env = False
        with session.request("GET" if payload is None else "POST", _url(path), data=payload, headers=headers,
                             timeout=(3, 5), allow_redirects=False, verify=True, stream=True) as response:
            if response.status_code != 200:
                raise ValueError("refused")
            chunks, size = [], 0
            for chunk in response.iter_content(8192):
                size += len(chunk)
                if size > MAX_BODY:
                    raise ValueError("too large")
                chunks.append(chunk)
            value = json.loads(b"".join(chunks))
    if not isinstance(value, dict):
        raise ValueError("shape")
    return value


def _int(value, low, high):
    if type(value) is not int or not low <= value <= high:
        raise ValueError("int")
    return value


def clean(raw: dict) -> dict:
    """Só o que o navegador precisa, com os tipos conferidos; qualquer desvio vira `ValueError` (= sem aviso)."""
    if raw.get("enabled") is not True or raw.get("pending") is not True:
        return dict(NONE)
    week = raw.get("week")
    if not isinstance(week, str) or not WEEK.fullmatch(week):
        raise ValueError("week")
    next_reset = raw.get("next_reset_at")
    if not isinstance(next_reset, str) or len(next_reset) > 40:
        raise ValueError("next_reset_at")
    datetime.fromisoformat(next_reset.replace("Z", "+00:00"))
    first_time = raw.get("first_time")
    if type(first_time) is not bool:
        raise ValueError("first_time")
    return {"pending": True, "week": week, "next_reset_at": next_reset, "first_time": first_time,
            "amount": _int(raw.get("amount"), 0, 1_000_000), "balance": _int(raw.get("balance"), 0, 1_000_000)}


def notice(request) -> dict:
    """Aviso desta semana ou `{"pending": false}`. Nunca levanta."""
    if not available(request):
        return dict(NONE)
    try:
        return clean(_call(request, PATH))
    except Exception:
        return dict(NONE)


def acknowledge(request, week) -> dict:
    """Marca como visto. A semana é validada ANTES de qualquer chamada. Nunca levanta."""
    if not isinstance(week, str) or not WEEK.fullmatch(week) or not available(request):
        return {"ok": False}
    try:
        return {"ok": _call(request, ACK_PATH, {"week": week}).get("ok") is True}
    except Exception:
        return {"ok": False}
