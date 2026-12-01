"""Guia do jogador (PLAN-DOTA86-010 r2, SPEC-DOTA86-011 G2).

"Feita" é calculado do estado do jogador no servidor (GT4): pacote inicial, decks, partidas, circuito e o Ledger
por tipo de ação. `Player.guide` guarda só o que não dá para derivar: tarefas de leitura vistas até o fim e
convites dispensados.

Os ids das tarefas são os mesmos de web/src/guide/tasks.js (conferido nos testes da API e no check_guide.mjs).
"""
from __future__ import annotations

from dota86 import pve

from .models import Ledger, Player

# Ordem recomendada (D7 do COORD-DOTA86-001): o guia recomenda, não bloqueia.
CHAPTERS = [
    ("colecionavel", ["open-starter", "know-cards", "forge", "fuse", "economy"]),
    ("missao-1", ["first-deck", "first-battle", "amateur"]),
    ("rotina", ["free-chest", "repair", "train", "fuse-real", "themed"]),
]
TASK_IDS = [t for _, ts in CHAPTERS for t in ts]
SEEN_TASKS = {"know-cards", "fuse", "economy"}          # tarefas de leitura: feitas quando o roteiro chega ao fim
DISMISSABLE = {"invite", "next-card"}


def _ledger_actions(p: Player) -> set[str]:
    return set(Ledger.objects.filter(player=p).values_list("action", flat=True).distinct())


def _decks_complete(p: Player) -> bool:
    for d in p.decks.all():
        if len(d.slots) == 5 and all(s.get("pro") and s.get("hero") for s in d.slots):
            return True
    return False


def progress(p: Player) -> dict:
    acts = _ledger_actions(p)
    seen = set(p.guide.get("seen", []))
    amateur = len(pve.CIRCUITS[0].stages)
    has_cards = p.cards.exists()
    played_pve = p.matches.filter(mode="pve").exists()   # PT0 (PLAN-011): partidas casuais ficarão de fora
    done = {
        "open-starter": p.starter_chests_left == 0 and has_cards,
        "know-cards": "know-cards" in seen,
        "forge": "forge" in acts,
        "fuse": "fuse" in seen or "fuse" in acts,
        "economy": "economy" in seen,
        "first-deck": _decks_complete(p),
        "first-battle": played_pve,
        "amateur": p.pve_cleared >= amateur,
        "free-chest": "chest_free" in acts,
        "repair": bool(acts & {"repair", "burn", "auto_repair"}),
        "train": "train" in acts,
        "fuse-real": "fuse" in acts,
        "themed": "chest_themed" in acts,
    }
    nxt = next((t for t in TASK_IDS if not done[t]), None)
    chapters = [{"id": cid, "done": sum(done[t] for t in ts), "total": len(ts)} for cid, ts in CHAPTERS]
    return {
        "done": done,
        "next": nxt,
        "chapters": chapters,
        "count": {"done": sum(done.values()), "total": len(TASK_IDS)},
        "dismissed": sorted(set(p.guide.get("dismissed", []))),
        # convite no 1º acesso (Q2): só para quem ainda não fez nada e não dispensou
        "invite": not p.guide.get("dismissed") and not seen and not any(done.values()),
        "facts": {"fragments": p.fragments, "starter_left": p.starter_chests_left, "has_cards": has_cards},
    }


def mark(p: Player, seen: str | None = None, dismiss: str | None = None) -> None:
    """POST /api/guide: {seen: <tarefa>} ou {dismiss: invite | next-card}. Idempotente."""
    from .services import GameError
    g = dict(p.guide or {})
    if seen is not None:
        if seen not in TASK_IDS:
            raise GameError("Tarefa do guia desconhecida")
        g["seen"] = sorted(set(g.get("seen", [])) | {seen})
    if dismiss is not None:
        if dismiss not in DISMISSABLE:
            raise GameError("Convite do guia desconhecido")
        g["dismissed"] = sorted(set(g.get("dismissed", [])) | {dismiss})
    if seen is None and dismiss is None:
        raise GameError("Informe seen ou dismiss")
    p.guide = g
    p.save(update_fields=["guide"])
