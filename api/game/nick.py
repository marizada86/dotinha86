"""Nick público do jogador (PLAN-DOTA86-022 N1).

O nick é o único nome que outras pessoas veem (ranking, Arena, defesas, replays) e o que aparece para o próprio jogador
("Olá, …" e menu). O e-mail da conta Marizverso nunca sai do servidor. Regras:

- 3 a 16 caracteres: letras sem acento, números, `_` e `-`; começa e termina com letra ou número; pelo menos uma letra;
- único sem diferenciar maiúsculas (restrição no banco sobre `Player.nick_key`);
- não pode parecer nome do sistema ("Jogador 7", "admin", prefixos internos `mz_` e `pvp_`) nem estar na lista de bloqueio;
- a 1ª escolha é livre; depois, 1 troca a cada 30 dias (na 1ª hora o jogador ainda pode corrigir um erro de digitação);
- as últimas trocas ficam em `Player.nick_history` (admin), para moderação.
"""
from __future__ import annotations

import re
import unicodedata
from datetime import timedelta

from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import Player
from .services import GameError

NICK_MIN, NICK_MAX = 3, 16
CHANGE_DAYS = 30                    # intervalo entre trocas
FIX_WINDOW = timedelta(hours=1)     # logo depois da 1ª escolha ainda dá para corrigir
HISTORY_MAX = 10

_SHAPE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9_-]*[A-Za-z0-9])?$")
# Nomes que se passariam pelo sistema ou pela equipe (comparados sem dígitos, `_` e `-`).
RESERVED = {"admin", "administrador", "adm", "moderador", "mod", "gm", "suporte", "staff", "sistema", "system", "bot",
            "marizverso", "marizete", "marizetes", "dota", "dota86", "atena", "valve", "jogador", "player", "voce", "eu"}
RESERVED_PREFIXES = ("mz_", "pvp_", "dev_", "e2e")
# Lista de bloqueio de palavras ofensivas: o dono acrescenta aqui (comparação sem `_`, `-` e dígitos, por trecho).
BLOCKED_SUBSTRINGS: tuple[str, ...] = ()


def normalize(raw) -> str:
    if not isinstance(raw, str):
        raise GameError("Escolha um nick.")
    return unicodedata.normalize("NFC", raw).strip()


def _flat(s: str) -> str:
    return re.sub(r"[\d_-]", "", s.lower())


def validate(raw) -> str:
    """Devolve o nick normalizado ou levanta GameError com a razão em português."""
    nick = normalize(raw)
    if not (NICK_MIN <= len(nick) <= NICK_MAX):
        raise GameError(f"O nick precisa ter de {NICK_MIN} a {NICK_MAX} caracteres.")
    if not _SHAPE.match(nick):
        raise GameError("Use só letras sem acento, números, _ e -, começando e terminando com letra ou número.")
    if not re.search(r"[A-Za-z]", nick):
        raise GameError("O nick precisa ter pelo menos uma letra.")
    low, flat = nick.lower(), _flat(nick)
    if flat in RESERVED or low.startswith(RESERVED_PREFIXES) or re.fullmatch(r"jogador[\d_-]*", low):
        raise GameError("Esse nick é reservado. Escolha outro.")
    if any(w and w in flat for w in BLOCKED_SUBSTRINGS):
        raise GameError("Esse nick não é permitido. Escolha outro.")
    return nick


def is_taken(nick: str, exclude_pk: int | None = None) -> bool:
    qs = Player.objects.filter(nick_key=nick.lower())
    if exclude_pk is not None:
        qs = qs.exclude(pk=exclude_pk)
    return qs.exists()


def next_change(p: Player):
    """Quando o jogador pode trocar o nick de novo; None = já pode (ou ainda não escolheu)."""
    if not p.nick or not p.nick_changed:
        return None
    now = timezone.now()
    if len(p.nick_history or []) <= 1 and now - p.nick_changed < FIX_WINDOW:
        return None
    until = p.nick_changed + timedelta(days=CHANGE_DAYS)
    return until if until > now else None


def check(p: Player, raw) -> dict:
    """Disponibilidade para a tela, sem gravar nada."""
    try:
        nick = validate(raw)
    except GameError as e:
        return {"ok": False, "reason": str(e)}
    if is_taken(nick, p.pk):
        return {"ok": False, "reason": "Esse nick já está em uso."}
    return {"ok": True, "nick": nick}


def set_nick(p: Player, raw) -> dict:
    nick = validate(raw)
    if nick == p.nick:
        return {"nick": p.nick, "next_change": _iso(next_change(p))}
    wait = next_change(p)
    if wait:
        raise GameError(f"Você trocou o nick há pouco. A próxima troca é em {wait.astimezone().strftime('%d/%m/%Y')}.")
    try:
        with transaction.atomic():
            if is_taken(nick, p.pk):
                raise GameError("Esse nick já está em uso.")
            now = timezone.now()
            p.nick, p.nick_changed = nick, now
            p.nick_history = [*(p.nick_history or []), {"nick": nick, "at": now.isoformat()}][-HISTORY_MAX:]
            p.save(update_fields=["nick", "nick_key", "nick_changed", "nick_history"])
    except IntegrityError as e:           # corrida entre duas escolhas do mesmo nick
        raise GameError("Esse nick já está em uso.") from e
    return {"nick": p.nick, "next_change": _iso(next_change(p))}


def _iso(dt):
    return dt.isoformat() if dt else None
