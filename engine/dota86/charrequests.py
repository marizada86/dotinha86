"""Pedir personagem (PLAN-DOTA86-019 B-007, SPEC-DOTA86-017): regras puras do pedido de carta que falta no catálogo.

Limites, normalização de nome, limpeza de texto e validação do link de referência. Sem Django: a API só aplica estas
regras. Nenhuma moeda aqui (o pedido não paga nada; o aprovado dá só um título).
"""
from __future__ import annotations

import re
import unicodedata

KINDS = ("pro", "hero", "item", "team")
KIND_LABEL = {"pro": "Pro", "hero": "Herói", "item": "Item", "team": "Time"}
STATUSES = ("pending", "reviewing", "approved", "rejected", "exists", "added")
OPEN = ("pending", "reviewing")                      # ainda na fila do dono
LIVE = ("pending", "reviewing", "approved")          # aceitam +1 e juntam pedidos repetidos
FINAL = ("approved", "rejected", "exists", "added")  # o autor é avisado quando o pedido chega aqui

NEW_PER_DAY = 3          # pedidos novos por dia e por conta (igual para o VIP)
OPEN_MAX = 10            # pedidos abertos ao mesmo tempo por conta
VOTES_PER_DAY = 20       # +1 por dia e por conta
NAME_MAX = 60
NOTE_MAX = 200
REF_MAX = 200
REASON_MAX = 200
SEASON_MAX = 40

# link de referência: só estes formatos (SPEC-017 §4 / Q2)
_REF_PATTERNS = (
    re.compile(r"^https://liquipedia\.net/dota2/[A-Za-z0-9_%.()\-]{1,100}$"),
    re.compile(r"^https://www\.opendota\.com/players/\d{1,12}$"),
    re.compile(r"^opendota:\d{1,12}$"),
)
_LINK = re.compile(r"(?i)https?|www\.|@")


def clean_text(s, limit: int) -> str:
    """Sem caracteres de controle, espaços repetidos viram um só, cortado no limite."""
    s = "".join(ch for ch in str(s or "") if unicodedata.category(ch)[0] != "C" or ch in " \t")
    return re.sub(r"\s+", " ", s).strip()[:limit]


def has_link(s: str) -> bool:
    return bool(_LINK.search(s or ""))


def normalize_name(s: str) -> str:
    """Minúsculas, sem acento, sem pontuação e sem espaços: base da comparação de nomes (Q5). "Anti-Mage", "anti mage" e
    "antimage" são o mesmo pedido."""
    s = unicodedata.normalize("NFKD", str(s or "")).casefold()
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", s)


def norm_key(kind: str, name: str) -> str:
    return f"{kind}:{normalize_name(name)}"[:80]


def valid_ref(ref: str) -> bool:
    """Vazio vale (o link é opcional); preenchido, só nos três formatos."""
    return not ref or any(p.match(ref) for p in _REF_PATTERNS)
