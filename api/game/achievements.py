"""Conquistas, títulos e as travas da Carreira e do Competitivo (PLAN-DOTA86-013 D6–D11, K1; PLAN-DOTA86-073 §9-B).

Os fatos saem do estado e do histórico do jogador (casual e sandbox não contam). `evaluate` grava as conquistas
novas; elas nunca se perdem (D9). A conquista dá só título (D8): nada aqui mexe em moeda nem no Ledger.
"""
from __future__ import annotations

from django.db.models import Max
from django.db.models.functions import TruncDate

from dota86 import achievements as A
from dota86 import collector
from dota86 import pve
from dota86 import sets as SE

from .models import Achievement, Card, Ledger, Match, Player


def _days(p: Player, action: str) -> int:
    return (Ledger.progress(p).filter(action=action).annotate(d=TruncDate("created"))
            .values("d").distinct().count())


def _deck_complete(p: Player) -> bool:
    from . import services as S
    for d in p.decks.all():
        try:
            lu, _ = S._lineup(p, d.tactic, d.team_card_id, d.slots)
        except S.GameError:
            continue
        if collector.lineup_complete(S.catalog(), lu):
            return True
    return False


def _comebacks(p: Player) -> int:
    n = 0
    for rep in Match.objects.filter(owner=p, won=True, casual=False).values_list("replay", flat=True):
        bars = {ph.get("phase"): ph.get("bar_end", 0) for ph in (rep or {}).get("phases", [])}
        n += A.is_comeback(bars, "A")         # o dono da partida é sempre o lado A (PvE e atacante do PvP)
    return n


def facts(p: Player, skip: set[str] = frozenset()) -> dict:
    """Fatos para as condições de dota86.achievements. `skip`: conquistas já gravadas (pula os fatos caros)."""
    from . import services as S
    cat = S.catalog()
    cards = Card.objects.filter(owner=p)
    kinds = {k: set(cards.filter(kind=k).values_list("card_id", flat=True)) for k in ("hero", "pro", "team")}
    items = set(p.discoveries.values_list("item_id", flat=True))
    total = len(cat.heroes) + len(cat.pros) + len(cat.teams) + len(cat.items)
    found = len(kinds["hero"]) + len(kinds["pro"]) + len(kinds["team"]) + len(items & set(cat.items))
    rar = set(cards.values_list("rarity", flat=True))
    rating = getattr(p, "rating", None)
    # coleções completas (PLAN-019 B-003): conta as completas por grupo; o álbum é o mesmo de `album_pct`
    sets = S.card_sets()
    done = SE.complete_ids(sets, {(k, i) for k, ids in kinds.items() for i in ids} | {("item", i) for i in items})
    by = lambda g: [s for s in sets if s.group == g]            # noqa: E731
    count = lambda g: sum(s.id in done for s in by(g))          # noqa: E731
    f = {
        "starter_opened": p.starter_chests_left == 0 and Ledger.progress(p).filter(action="chest_starter").exists(),
        "deck_complete": "deck-completo" in skip or _deck_complete(p),
        "decks_saved": p.decks.count(),
        "album_pct": 100.0 * found / total if total else 0.0,
        "has_epic": bool(rar & {"epic", "legendary"}),
        "has_legendary": "legendary" in rar,
        "teams_found": len(kinds["team"]), "teams_total": len(cat.teams),
        "sets_team": count("team"), "sets_team_total": len(by("team")), "sets_ti": "edition:ti" in done,
        "sets_position": count("position"), "sets_position_total": len(by("position")),
        "sets_attr": count("attr"), "sets_attr_total": len(by("attr")),
        "sets_shop": count("shop"), "sets_shop_total": len(by("shop")),
        "sets_done": len(done), "sets_total": len(sets),
        "requests_approved": p.char_requests.filter(status__in=("approved", "added")).count(),
        "forges": Ledger.progress(p).filter(action="forge").count(),
        "forge_days": _days(p, "forge"),
        "fusions": Ledger.progress(p).filter(action="fuse").count(),
        "fused_legendary": Ledger.progress(p).filter(action="fuse", detail__to="legendary").exists(),
        "max_pro_level": cards.filter(kind="pro").aggregate(m=Max("level"))["m"] or 0,
        "pve_wins": Match.objects.filter(owner=p, mode__in=("pve", "career"), won=True, casual=False).count(),
        "pve_cleared": max(p.pve_cleared, len(pve.CIRCUITS[0].stages)
                            if (p.career_progress or {}).get("amateur_complete") else 0),
        "arena_wins": rating.wins if rating else 0,
        "defense_wins": rating.defense_wins if rating else 0,
        "peak_rating": rating.rating if rating and (rating.wins or rating.losses) else 0,
        "free_chest_days": _days(p, "chest_free"),
        "comeback_wins": 1 if "virada-no-late" in skip else _comebacks(p),
    }
    return f


def unlocked_ids(p: Player) -> set[str]:
    return set(p.achievements.values_list("achievement_id", flat=True))


def evaluate(p: Player, mark_seen: bool = False) -> list[str]:
    """Grava as conquistas que o jogador acabou de cumprir. Idempotente. Conta playtester não ganha conquistas:
    todas as partidas dela são casuais (o resto da conta também é de teste)."""
    if p.playtester:
        return []
    have = unlocked_ids(p)
    new = [i for i in A.unlocked(facts(p, have)) if i not in have]
    Achievement.objects.bulk_create([Achievement(player=p, achievement_id=i, seen=mark_seen) for i in new],
                                    ignore_conflicts=True)
    return new


def _view(row_or_none, a: A.Achievement, fx: dict) -> dict:
    return A.view(a, fx, at=row_or_none.unlocked_at.isoformat() if row_or_none else None)


def state(p: Player) -> dict:
    """GET /api/achievements: a lista por categoria, com progresso, e o título atual."""
    evaluate(p)
    rows = {a.achievement_id: a for a in p.achievements.all()}
    fx = facts(p, set(rows))
    items = [_view(rows.get(a.id), a, fx) for a in A.ACHIEVEMENTS]
    return {
        "categories": [{"id": c, "label": A.CATEGORY_LABEL[c],
                        "items": [x for x in items if x["category"] == c]} for c in A.CATEGORIES],
        "count": {"done": len(rows), "total": len(A.ACHIEVEMENTS)},
        "title": title_of(p),
        "arena": has_arena(p),
    }


def unseen(p: Player) -> list[dict]:
    """Avisos de desbloqueio ainda não vistos (o topo mostra e manda POST seen)."""
    evaluate(p)
    out = []
    for row in p.achievements.filter(seen=False).order_by("unlocked_at", "pk"):
        a = A.BY_ID.get(row.achievement_id)
        if a:
            out.append({"id": a.id, "name": a.name, "title": a.title, "title_rarity": a.title_rarity})
    return out


def mark_seen(p: Player, ids: list[str] | None = None) -> None:
    qs = p.achievements.filter(seen=False)
    if ids is not None:
        qs = qs.filter(achievement_id__in=ids)
    qs.update(seen=True)


def title_of(p: Player) -> dict | None:
    from . import founder as F
    if p.title == F.TITLE_ID:
        return dict(F.TITLE) if p.founder_since else None
    a = A.BY_ID.get(p.title) if p.title else None
    return {"id": a.id, "text": a.title, "rarity": a.title_rarity} if a else None


def set_title(p: Player, achievement_id: str | None) -> dict | None:
    from . import founder as F
    from .services import GameError
    if achievement_id and not (achievement_id == F.TITLE_ID and p.founder_since):
        if achievement_id not in A.BY_ID:
            raise GameError("Título desconhecido")
        if not p.achievements.filter(achievement_id=achievement_id).exists():
            raise GameError("Desbloqueie a conquista para usar este título")
    p.title = achievement_id or ""
    p.save(update_fields=["title"])
    return title_of(p)


# O Competitivo continua trancado pela conquista "Pronto para a Arena".
GATES = {"pvp": A.ARENA}


def has(p: Player, achievement_id: str) -> bool:
    """Conta playtester entra sempre (as partidas dela são casuais)."""
    if p.playtester:
        return True
    if p.achievements.filter(achievement_id=achievement_id).exists():
        return True
    return achievement_id in evaluate(p)


def require(p: Player, achievement_id: str) -> None:
    from .services import GameError
    if not has(p, achievement_id):
        a = A.BY_ID[achievement_id]
        raise GameError(f"Conquista necessária: {a.name}. {a.condition}")


def career_open(p: Player) -> bool:
    """Modo Carreira (PLAN-DOTA86-073 §9-B): abre ao salvar o primeiro deck (pro-player e herói nas 5 posições) e não
    tranca de novo. Conta que já jogou a Carreira antes da trava continua aberta."""
    if p.playtester or p.decks_saved or p.pve_cleared:
        return True
    progress = p.career_progress or {}
    if any(progress.get(k) for k in ("legacy_migrated", "pro_net_cleared", "regional_cleared", "tracks",
                                     "competition_clears", "amateur_complete")):
        return True
    if Match.objects.filter(owner=p, mode__in=("pve", "career"), casual=False).exists():
        return True
    return has(p, A.PVE)


CAREER_LOCKED = "Modo Carreira trancado: salve um deck com pro-player e herói nas cinco posições."


def require_career(p: Player) -> None:
    from .services import GameError
    if not career_open(p):
        raise GameError(CAREER_LOCKED)


def has_arena(p: Player) -> bool:
    return has(p, A.ARENA)


def require_arena(p: Player) -> None:
    require(p, A.ARENA)


def _steps(p: Player, achievement_id: str) -> list[dict]:
    """O que falta para a conquista que tranca a página, passo a passo (value/target quando há contagem)."""
    from dota86 import pve

    from .guide import deck_tips
    amateur = len(pve.CIRCUITS[0].stages)
    complete = p.achievements.filter(achievement_id="deck-completo").exists() or _deck_complete(p)
    step = {"label": "Salvar um deck completo (pro-player da posição, herói apto e item nas 5 lanes)", "done": complete}
    if not complete:
        step["missing"] = len(deck_tips(p)["gaps"])
    amateur_done = p.pve_cleared >= amateur or (p.career_progress or {}).get("amateur_complete", False)
    return [step, {"label": "Vencer o Campeonato Regional", "value": amateur if amateur_done else min(p.pve_cleared, amateur), "target": amateur,
                   "done": amateur_done}]


CAREER_TEAM = 5          # pro-players e heróis diferentes para montar o primeiro time


def _career_steps(p: Player) -> list[dict]:
    owned = {k: Card.objects.filter(owner=p, kind=k).values("card_id").distinct().count() for k in ("pro", "hero")}
    return [{"label": f"Ter {CAREER_TEAM} {name} diferentes", "value": min(owned[k], CAREER_TEAM), "target": CAREER_TEAM,
             "done": owned[k] >= CAREER_TEAM} for k, name in (("pro", "pro-players"), ("hero", "heróis"))] + [
            {"label": "Salvar um deck com pro-player e herói nas cinco posições", "done": False}]


def _lock(achievement_id: str, steps: list[dict]) -> dict:
    a = A.BY_ID[achievement_id]
    return {"achievement": a.id, "name": a.name, "condition": a.condition, "title": a.title,
            "title_rarity": a.title_rarity, "steps": steps,
            "done": sum(s["done"] for s in steps), "total": len(steps)}


def locks(p: Player) -> dict:
    """GET /api/me: para cada página trancada, a conquista que abre e quanto falta (None = aberta)."""
    out = {"pve": None if career_open(p) else _lock(A.PVE, _career_steps(p))}
    for page, aid in GATES.items():
        out[page] = None if has(p, aid) else _lock(aid, _steps(p, aid))
    return out
