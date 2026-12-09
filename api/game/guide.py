"""Guia do jogador (PLAN-DOTA86-010 r2, SPEC-DOTA86-011 G2; capítulos r3 do PLAN-DOTA86-013 D4–D5).

"Feita" é calculado do estado do jogador no servidor (GT4): pacote inicial, decks, partidas, circuito e o Ledger
por tipo de ação. `Player.guide` guarda só o que não dá para derivar: tarefas de leitura vistas até o fim e
convites dispensados.

Os ids das tarefas são os mesmos de web/src/guide/tasks.js (conferido nos testes da API e no check_guide.mjs).
"""
from __future__ import annotations

import logging

from dota86 import achievements as DA
from dota86 import pve
from dota86 import rules as R

from . import achievements as AC
from . import sponsorship as SPN
from .models import Ledger, Player

log = logging.getLogger(__name__)

# Ordem recomendada (PLAN-DOTA86-013 D4): o 1º objetivo é montar o deck pelo caminho do colecionador; a Missão 1
# é só combate e termina na Arena. O guia recomenda, não bloqueia.
CHAPTERS = [
    ("colecionavel", ["open-starter", "know-cards", "draft-deck", "fill-deck", "save-deck"]),
    ("missao-1", ["first-battle", "amateur", "arena"]),
    ("rotina", ["free-chest", "forge", "fuse", "economy", "sets", "repair", "train", "themed", "requests", "sponsorship", "combat-v2"]),
]
TASK_IDS = [t for _, ts in CHAPTERS for t in ts]
# Tarefas de um recurso com interruptor (PLAN-DOTA86-064 B-005): só existem para quem tem o recurso. Ficam fora da contagem,
# do "próximo" e das métricas `guide_done` (o contrato metrics/v1 segue com as 17 tarefas até o dono pedir as linhas novas).
FEATURE_TASKS = {"sponsorship": lambda p: SPN.enabled() and not p.playtester,
                 "combat-v2": lambda p: bool(R.COMBAT_V2)}      # PLAN-DOTA86-075: só com o combate novo ligado
CORE_TASK_IDS = [t for t in TASK_IDS if t not in FEATURE_TASKS]


def active_ids(p: Player) -> list[str]:
    return [t for t in TASK_IDS if t not in FEATURE_TASKS or FEATURE_TASKS[t](p)]
SEEN_TASKS = {"know-cards", "draft-deck", "fuse", "economy", "sets", "requests", "combat-v2"}   # tarefas de leitura: feitas quando o roteiro chega ao fim
DISMISSABLE = {"invite", "next-card"}


def deck_tips(p: Player) -> dict:
    """D5: o que falta para o deck completo e a dica de cada buraco (dota86.collector)."""
    from dota86 import collector
    from dota86 import economy as E

    from . import services as S
    S._roll_day(p)
    lim = E.limits(p.is_subscriber)
    cards = list(p.cards.order_by("pk"))
    rows = [(c.kind, c.card_id, c.rarity, c.durability, c.durability_max) for c in cards]
    cat = S.catalog()
    gaps = collector.deck_gaps(cat, rows)
    tips = collector.tips(
        cat, rows, discovered=S.real_item_ids(p),                 # a Forja exige a posse (PLAN-DOTA86-022)
        forges_left=max(0, lim["forges"] - p.forges_today), points=p.points, fragments=p.fragments,
        singles_left=max(0, lim["singles"] - p.singles_bought), chests_left=max(0, lim["chests"] - p.chests_bought),
        free_chest_left=p.free_chests_claimed < lim["free_chests"],
        forged={n for n, c in enumerate(cards) if c.forged}) if cards else []
    return {"gaps": gaps, "tips": tips, "complete": bool(cards) and not gaps}


def _ledger_actions(p: Player) -> set[str]:
    return set(Ledger.progress(p).values_list("action", flat=True).distinct())


def _done_map(p: Player, evaluate: bool) -> tuple[dict, dict]:
    """(tarefas feitas, dicas do deck). `evaluate=False` não grava nada (leitura das métricas, `done_batch`): usa só as
    conquistas já gravadas, então pode estar uma visita atrás de `progress`, que avalia antes."""
    acts = _ledger_actions(p)
    seen = set(p.guide.get("seen", []))
    amateur = len(pve.CIRCUITS[0].stages)
    has_cards = p.cards.exists()
    played_pve = p.matches.filter(mode__in=("pve", "career"), casual=False).exists()   # casual não conclui tarefa (PC4)
    deck = deck_tips(p) if has_cards else {"gaps": [], "tips": [], "complete": False}
    if evaluate:
        AC.evaluate(p)
    got = AC.unlocked_ids(p)            # conquistas não se perdem: item que quebra depois não desfaz a tarefa
    done = {
        "open-starter": p.starter_chests_left == 0 and has_cards,
        "know-cards": "know-cards" in seen,
        "draft-deck": "draft-deck" in seen or p.decks.exists(),
        "fill-deck": deck["complete"] or "deck-completo" in got,
        "save-deck": "deck-completo" in got or AC._deck_complete(p),
        "first-battle": played_pve,
        "amateur": p.pve_cleared >= amateur or (p.career_progress or {}).get("amateur_complete", False),
        "arena": AC.has_arena(p) if evaluate else (p.playtester or DA.ARENA in got),   # playtester: aberta sem conquista
        "free-chest": "chest_free" in acts,
        "forge": "forge" in acts,
        "fuse": "fuse" in seen or "fuse" in acts,
        "economy": "economy" in seen,
        "sets": "sets" in seen,            # PLAN-DOTA86-020: tarefas de leitura (coleções completas e Pedir personagem)
        "requests": "requests" in seen,
        "repair": bool(acts & {"repair", "burn", "auto_repair"}),
        "train": "train" in acts,
        "themed": "chest_themed" in acts,
        "sponsorship": SPN.ACTION in acts,
        "combat-v2": "combat-v2" in seen,
    }
    return done, deck


def done_batch(players) -> dict[str, int]:
    """Métricas (`guide_done`): quantas contas já concluíram cada tarefa agora. Só leitura; uma consulta por jogador,
    pensada para o lote por dia (a escala do dev é pequena)."""
    core = CORE_TASK_IDS
    count = dict.fromkeys(core, 0)
    for p in players:
        try:
            done, _ = _done_map(p, evaluate=False)
        except KeyError:        # carta de um catálogo antigo: uma conta estranha não derruba a métrica do dia inteiro
            log.warning("guia: conta com carta fora do catálogo ficou de fora de guide_done")
            continue
        for t in core:
            count[t] += bool(done[t])
    return count


def progress(p: Player) -> dict:
    done, deck = _done_map(p, evaluate=True)
    has_cards = p.cards.exists()
    seen = set(p.guide.get("seen", []))
    active = active_ids(p)
    nxt = next((t for t in active if not done[t]), None)
    chapters = [{"id": cid, "done": sum(done[t] for t in ts if t in active), "total": sum(t in active for t in ts)}
                for cid, ts in CHAPTERS]
    return {
        "done": done,
        "next": nxt,
        "chapters": chapters,
        "count": {"done": sum(done[t] for t in active), "total": len(active)},
        "hidden": [t for t in TASK_IDS if t not in active],
        "dismissed": sorted(set(p.guide.get("dismissed", []))),
        # convite no 1º acesso (Q2): só para quem ainda não fez nada e não dispensou
        "invite": not p.guide.get("dismissed") and not seen and not any(done.values()),
        "facts": {"fragments": p.fragments, "starter_left": p.starter_chests_left, "has_cards": has_cards},
        "deck": deck,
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
