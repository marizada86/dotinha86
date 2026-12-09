"""O que mudou no último patch (PLAN-DOTA86-024 F0, §1.3).

O registro vem de `data/patch_notes.json`, escrito junto de cada pacote publicado, em linguagem de jogador, e aprovado pelo
dono. O jogo só lê e entrega; o que o jogador já viu fica em `Player.patch_seen` (a versão do último patch marcado com "Entendi").

Formato: {"patches": [{"version": "2026-12-02", "date": "2026-12-02", "title": "...", "items": [{"kind": "novidade", "text": "..."}]}]},
do mais novo para o mais antigo. `kind`: novidade · ajuste (balanceamento, com antes e depois) · correcao · em_breve.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .services import GameError

PATH = Path(__file__).resolve().parents[2] / "data" / "patch_notes.json"      # fora de data/seed: a impressão digital do catálogo hasheia os JSON de lá
KINDS = ("novidade", "ajuste", "correcao", "em_breve")
VERSION = re.compile(r"^[0-9A-Za-z._-]{1,32}$")
# Patch de um recurso com interruptor só aparece quando o recurso está ligado (PLAN-DOTA86-064 B-005).
FEATURES = {"sponsorship": lambda: _sponsorship_on(), "community": lambda: _community_on(),
            "posts": lambda: _posts_on(), "vip_shop": lambda: _vip_shop_on(),
            "wheel_diamonds": lambda: _wheel_diamonds_on(), "diamonds_only": lambda: _diamonds_only(),
            "combat_v2": lambda: _combat_v2_on(), "market_feed": lambda: _market_feed_on()}
_cache: dict = {"mtime": None, "patches": []}


def validate(data) -> list[dict]:
    """Confere o arquivo inteiro; erro de formato derruba o carregamento (o jogo segue sem patches, não sem Início)."""
    if not isinstance(data, dict) or not isinstance(data.get("patches"), list):
        raise ValueError("patch_notes: esperado {'patches': [...]}")
    seen, out = set(), []
    for p in data["patches"]:
        version, items = p.get("version"), p.get("items")
        if not isinstance(version, str) or not VERSION.match(version) or version in seen:
            raise ValueError(f"patch_notes: versão inválida ou repetida: {version!r}")
        seen.add(version)
        if not isinstance(p.get("title"), str) or not p["title"].strip() or not isinstance(p.get("date"), str):
            raise ValueError(f"patch_notes: {version} sem título ou data")
        if not isinstance(items, list) or not items:
            raise ValueError(f"patch_notes: {version} sem itens")
        for it in items:
            if it.get("kind") not in KINDS or not isinstance(it.get("text"), str) or not (1 <= len(it["text"]) <= 400):
                raise ValueError(f"patch_notes: item inválido em {version}: {it!r}")
        feature = p.get("feature")
        if feature is not None and feature not in FEATURES:
            raise ValueError(f"patch_notes: {version} com recurso desconhecido: {feature!r}")
        out.append({"version": version, "date": p["date"], "title": p["title"].strip(), "feature": feature,
                    "items": [{"kind": it["kind"], "text": it["text"].strip()} for it in items]})
    return out


def load() -> list[dict]:
    """Patches, do mais novo para o mais antigo. Relê o arquivo se ele mudou; qualquer falha vira lista vazia."""
    try:
        mtime = PATH.stat().st_mtime
        if _cache["mtime"] != mtime:
            _cache.update(mtime=mtime, patches=validate(json.loads(PATH.read_text(encoding="utf-8"))))
        return _cache["patches"]
    except (OSError, ValueError):
        return []


def _sponsorship_on() -> bool:
    from . import sponsorship
    return sponsorship.enabled()


def _community_on() -> bool:
    from . import community
    return community.enabled()


def _posts_on() -> bool:
    from . import posts
    return posts.enabled()


def _vip_shop_on() -> bool:
    from . import vip_shop
    return vip_shop.enabled()


def _wheel_diamonds_on() -> bool:
    from . import wheel
    return wheel.enabled() and wheel.pays_diamonds()


def _combat_v2_on() -> bool:
    from dota86 import rules
    return bool(rules.COMBAT_V2)


def _market_feed_on() -> bool:
    from django.conf import settings

    from . import market_feed
    return market_feed.enabled() and settings.DOTA86_MARKET_ENABLED


def _diamonds_only() -> bool:
    from . import diamond_gate
    return diamond_gate.is_open()


def _visible(patches: list[dict]) -> list[dict]:
    return [{k: v for k, v in p.items() if k != "feature"} for p in patches if not p["feature"] or FEATURES[p["feature"]]()]


def state(player) -> dict:
    patches = _visible(load())
    latest = patches[0]["version"] if patches else None
    return {"patches": patches, "latest": latest, "seen": player.patch_seen,
            "unseen": bool(latest and player.patch_seen != latest)}


def mark_seen(player, version) -> dict:
    if not any(p["version"] == version for p in load()):
        raise GameError("Patch desconhecido")
    player.patch_seen = version
    player.save(update_fields=["patch_seen"])
    return state(player)
