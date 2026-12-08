"""Conquistas e títulos (PLAN-DOTA86-013 §3, D8–D11). Só dados e condições; quem grava é a API.

Cada conquista lê um dicionário de fatos do jogador (`facts`), montado pela API a partir do estado e do
histórico. A conquista dá só um **título** (nunca moeda, D8) e, depois de gravada, nunca se perde (D9).
Partidas casuais e de sandbox não entram nos fatos.

Fatos usados (todos opcionais; ausente = 0/False):
  starter_opened, deck_complete, album_pct (0–100), has_epic, has_legendary, teams_found, teams_total,
  forges, forge_days, fusions, fused_legendary, max_pro_level, pve_wins, pve_cleared, arena_wins,
  defense_wins, peak_rating, free_chest_days, comeback_wins,
  sets_team, sets_team_total, sets_ti, sets_position, sets_position_total, sets_attr, sets_attr_total, sets_shop,
  sets_shop_total, sets_done, sets_total   (coleções completas; `dota86.sets`),
  requests_approved   (pedidos de personagem aprovados ou adicionados; `dota86.charrequests`)
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from . import pve
from . import strength as ST

CATEGORIES = ("colecionador", "oficina", "circuito", "arena", "rotina", "secreta")
CATEGORY_LABEL = {"colecionador": "Colecionador", "oficina": "Oficina", "circuito": "Circuito",
                  "arena": "Competitivo", "rotina": "Rotina", "secreta": "Secretas"}

# números ajustáveis (§3: "ficam numa tabela de dados no motor")
ALBUM_STEPS = (25, 50, 100)
FORGE_DAYS = 30
PRO_LEVEL = 10
DEFENSE_WINS = 10
FREE_CHEST_DAYS = 7

ARENA = "pronto-arena"          # a conquista que destrava o PvP (D6)
PVE = "primeiro-deck"           # abre o Modo Carreira (PLAN-DOTA86-073 §9-B)


def _circuit_end(n: int) -> int:
    """Etapas vencidas ao fechar o circuito n (1 = Amador)."""
    return sum(len(c.stages) for c in pve.CIRCUITS[:n])


def _rank_floor(name: str) -> float:
    return next(floor for floor, label in ST.RANKS if label == name)


@dataclass(frozen=True)
class Achievement:
    id: str
    category: str
    name: str
    condition: str              # texto para o jogador
    title: str
    title_rarity: str           # common | rare | epic | legendary (cor do título, sempre com o nome escrito)
    test: Callable[[dict], bool]
    secret: bool = False        # nome "???" até desbloquear (D11)
    progress: Callable[[dict], tuple[float, float]] | None = None   # (atual, alvo) para a barra


def f(facts: dict, key: str):
    return facts.get(key) or 0


def _count(key: str, target: float):
    return (lambda x: f(x, key) >= target), (lambda x: (min(f(x, key), target), target))


def _all_of(done: str, total: str):
    """Chegar ao total (fato `total` > 0): a barra mostra `done`/`total`."""
    return (lambda x: f(x, total) > 0 and f(x, done) >= f(x, total)), (lambda x: (f(x, done), f(x, total)))


def _a(id, category, name, condition, title, rarity, test, progress=None, secret=False):
    return Achievement(id, category, name, condition, title, rarity, test, secret, progress)


def _album(pct: int, title: str, rarity: str):
    t, p = _count("album_pct", pct)
    name = "Álbum completo" if pct == 100 else f"Álbum {pct}%"
    return _a(f"album-{pct}", "colecionador", name, f"Descobrir {pct}% das cartas do álbum.", title, rarity, t, p)


_amateur = _circuit_end(1)

ACHIEVEMENTS: tuple[Achievement, ...] = (
    _a("primeiros-baus", "colecionador", "Primeiros baús", "Abrir os 5 baús do pacote inicial.",
       "Novato", "common", lambda x: bool(f(x, "starter_opened"))),
    _a(PVE, "colecionador", "Primeiro deck", "Salvar o seu primeiro deck. Destrava o Modo Carreira.",
       "Estrategista", "common", *_count("decks_saved", 1)),
    _a("deck-completo", "colecionador", "Deck completo",
       "Salvar um deck com pro-player da posição, herói apto e item em todas as 5 lanes.",
       "Colecionador", "common", lambda x: bool(f(x, "deck_complete"))),
    _album(ALBUM_STEPS[0], "Curador", "common"),
    _album(ALBUM_STEPS[1], "Arquivista", "rare"),
    _album(ALBUM_STEPS[2], "Enciclopédia", "legendary"),
    _a("primeira-epica", "colecionador", "Primeira Épica", "Ter uma carta Épica.",
       "Afortunado", "rare", lambda x: bool(f(x, "has_epic"))),
    _a("primeira-lendaria", "colecionador", "Primeira Lendária", "Ter uma carta Lendária.",
       "Lendário", "epic", lambda x: bool(f(x, "has_legendary"))),
    _a("todos-os-times", "colecionador", "Todos os times", "Descobrir todos os times.",
       "Torcedor", "rare", lambda x: f(x, "teams_total") > 0 and f(x, "teams_found") >= f(x, "teams_total"),
       lambda x: (f(x, "teams_found"), f(x, "teams_total"))),
    # Coleções completas (PLAN-DOTA86-019 B-003): só dão título; o prêmio em moeda é o resgate do conjunto (API).
    _a("time-completo", "colecionador", "Time completo", "Completar um time: a carta do time e os 5 pro-players dele.",
       "Gerente", "common", *_count("sets_team", 1)),
    _a("dinastia", "colecionador", "Dinastia", "Completar todos os times.",
       "Dinastia", "legendary", *_all_of("sets_team", "sets_team_total")),
    _a("campeoes-do-ti", "colecionador", "Campeões do TI", "Ter a carta de time de todos os campeões do TI.",
       "Historiador", "rare", lambda x: bool(f(x, "sets_ti"))),
    _a("posicao-completa", "colecionador", "Posição completa", "Ter todos os pro-players de uma posição.",
       "Especialista", "rare", *_count("sets_position", 1)),
    _a("todas-as-posicoes", "colecionador", "Todas as posições", "Ter todos os pro-players das 5 posições.",
       "Capitão", "epic", *_all_of("sets_position", "sets_position_total")),
    _a("atributo-completo", "colecionador", "Atributo completo", "Ter todos os heróis de um atributo.",
       "Estudioso", "rare", *_count("sets_attr", 1)),
    _a("todos-os-atributos", "colecionador", "Todos os atributos", "Ter todos os heróis dos 4 atributos.",
       "Sábio", "epic", *_all_of("sets_attr", "sets_attr_total")),
    _a("loja-completa", "colecionador", "Loja completa", "Descobrir todos os itens de uma loja.",
       "Comprador", "rare", *_count("sets_shop", 1)),
    _a("arsenal", "colecionador", "Arsenal", "Descobrir todos os itens de todas as lojas.",
       "Armeiro", "epic", *_all_of("sets_shop", "sets_shop_total")),
    _a("completista", "colecionador", "Completista", "Completar todas as coleções do álbum.",
       "Completista", "legendary", *_all_of("sets_done", "sets_total")),
    _a("olheiro", "colecionador", "Olheiro", "Ter um pedido de personagem aprovado pelo dono.",
       "Olheiro", "rare", *_count("requests_approved", 1)),
    _a("primeira-forja", "oficina", "Primeira forja", "Forjar um item.",
       "Ferreiro", "common", *_count("forges", 1)),
    _a("forja-diaria", "oficina", "Forja diária", f"Forjar em {FORGE_DAYS} dias diferentes.",
       "Mestre da Forja", "epic", *_count("forge_days", FORGE_DAYS)),
    _a("primeira-fusao", "oficina", "Primeira fusão", "Fundir duas cartas iguais.",
       "Fundidor", "common", *_count("fusions", 1)),
    _a("alquimia", "oficina", "Alquimia", "Fundir uma carta até Lendária.",
       "Alquimista", "epic", lambda x: bool(f(x, "fused_legendary"))),
    _a("treinador", "oficina", "Treinador", f"Ter um pro-player no nível {PRO_LEVEL}.",
       "Treinador", "rare", *_count("max_pro_level", PRO_LEVEL)),
    _a("primeira-vitoria", "circuito", "Primeira vitória", "Vencer uma etapa do Modo Carreira.",
       "Estreante", "common", *_count("pve_wins", 1)),
    _a(ARENA, "circuito", "Pronto para o Competitivo",
       "Ter um deck completo e vencer o Campeonato Regional. Destrava o Competitivo.",
       "Desafiante", "common",
       lambda x: bool(f(x, "deck_complete")) and f(x, "pve_cleared") >= _amateur,
       lambda x: (min(f(x, "pve_cleared"), _amateur) + bool(f(x, "deck_complete")), _amateur + 1)),
    _a("regional", "circuito", "Regional", "Vencer a Qualificatória Regional.",
       "Semiprofissional", "rare", *_count("pve_cleared", _circuit_end(3))),
    _a("profissional", "circuito", "Tier 1", "Vencer o Tier 1.",
       "Profissional", "epic", *_count("pve_cleared", _circuit_end(4))),
    _a("mundial", "circuito", "The International", "Vencer o The International.",
       "Campeão Mundial", "legendary", *_count("pve_cleared", _circuit_end(5))),
    _a("primeiro-duelo", "arena", "Primeiro duelo", "Vencer uma partida no Competitivo.",
       "Gladiador", "common", *_count("arena_wins", 1)),
    _a("muralha", "arena", "Muralha", f"A sua defesa vencer {DEFENSE_WINS} vezes.",
       "Muralha", "rare", *_count("defense_wins", DEFENSE_WINS)),
    _a("ancestral", "arena", "Ancestral", "Chegar ao rank Ancestral.",
       "Ancestral", "epic", lambda x: f(x, "peak_rating") >= _rank_floor("Ancestral")),
    _a("imortal", "arena", "Imortal", "Chegar ao rank Imortal.",
       "Imortal", "legendary", lambda x: f(x, "peak_rating") >= _rank_floor("Imortal")),
    _a("fiel", "rotina", "Fiel", f"Abrir o baú grátis em {FREE_CHEST_DAYS} dias diferentes.",
       "Fiel", "common", *_count("free_chest_days", FREE_CHEST_DAYS)),
    _a("virada-no-late", "secreta", "Virada no late", "Vencer uma partida perdendo o early e o mid.",
       "Comeback", "epic", *_count("comeback_wins", 1), secret=True),
)

BY_ID = {a.id: a for a in ACHIEVEMENTS}
TITLES = {a.id: a.title for a in ACHIEVEMENTS}


def unlocked(facts: dict) -> list[str]:
    """Ids das conquistas cujas condições os fatos satisfazem (a API grava as que ainda não tem)."""
    return [a.id for a in ACHIEVEMENTS if a.test(facts)]


def view(a: Achievement, facts: dict, at=None) -> dict:
    """Como a página de conquistas mostra uma conquista. Secreta e bloqueada: nome e condição escondidos."""
    hidden = a.secret and at is None
    prog = a.progress(facts) if a.progress and at is None else None
    return {
        "id": a.id, "category": a.category,
        "name": "???" if hidden else a.name,
        "condition": "Conquista secreta." if hidden else a.condition,
        "title": None if hidden else a.title, "title_rarity": a.title_rarity,
        "secret": a.secret, "unlocked_at": at,
        "progress": None if prog is None else {"value": prog[0], "target": prog[1]},
    }


def is_comeback(bar_after_phase: dict, winner: str, side: str = "A") -> bool:
    """`side` venceu perdendo o early e o mid: a barra (positiva = lado A) andou contra ele nas duas fases.
    bar_after_phase = MatchResult.bar_after_phase ({"early": x, "mid": y, ...})."""
    if winner != side or "early" not in bar_after_phase or "mid" not in bar_after_phase:
        return False
    sign = 1 if side == "A" else -1
    early, mid = bar_after_phase["early"] * sign, bar_after_phase["mid"] * sign
    return early < 0 and mid - early < 0
