"""Impressão digital do motor e do catálogo (hash curto do código e dos JSON de data/seed).

Mesmo par de hashes + mesmos decks + mesma seed → mesmo log. Serve ao pacote de reprodução do playtester
(SPEC-DOTA86-012 PT4) e aos caches que dependem do motor, como o índice de força dos bots (pvp.bot_indexes).
"""
from __future__ import annotations

import hashlib
from functools import lru_cache
from pathlib import Path

from . import rules as R
from .catalog import DEFAULT_SEED as CAT_DIR


def _digest(files, extra: str = "") -> str:
    h = hashlib.sha256(extra.encode())
    for f in sorted(files):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


@lru_cache(maxsize=1)
def versions() -> dict:
    """{"engine": hash do código do motor, "catalog": hash dos JSON do catálogo (inclui os bots do circuito)}."""
    key = "" if R.MATCH_ENGINE == "duels" else R.MATCH_ENGINE        # motor trocado sem mudar o código
    key += "+combat_v2" if R.COMBAT_V2 else ""                       # idem para a chave do combate novo
    return {"engine": _digest(Path(__file__).resolve().parent.glob("*.py"), key), "catalog": _digest(CAT_DIR.glob("*.json"))}
