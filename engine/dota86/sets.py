"""Coleções completas do álbum (PLAN-DOTA86-019 B-003, D4–D5): conjuntos e o prêmio único de cada um.

Um conjunto está completo quando o jogador tem **ao menos uma carta de cada membro** (qualquer raridade), como o
álbum: item vale pelo registro permanente de descoberta; herói, pro e time, pela cópia que ele tem agora.
Os conjuntos publicados de times, edições e posições usam o elenco da edição de lançamento. A Carreira pode
receber novos elencos sem reabrir conjuntos ou mudar o prêmio prometido ao jogador.

Grupos: `team` (a carta do time e os 5 pros), `edition` (as cartas de time de uma edição), `position` (os pros de uma
posição), `attr` (os heróis de um atributo) e `shop` (os itens de uma loja: inicial, ou completos por atributo).
"""
from __future__ import annotations

import json
from dataclasses import dataclass

from . import economy as E
from .catalog import DEFAULT_SEED, Catalog

GROUPS = ("team", "edition", "position", "attr", "shop")
GROUP_LABEL = {"team": "Times", "edition": "Edições", "position": "Posições", "attr": "Atributos", "shop": "Lojas"}
ATTR_LABEL = {"str": "Força", "agi": "Agilidade", "int": "Inteligência", "uni": "Universal"}
SHOP_LABEL = {"initial": "Loja inicial", "str": "Loja late: Força", "agi": "Loja late: Agilidade",
              "int": "Loja late: Inteligência", "universal": "Loja late: Universal"}
COLLECTION_ROSTER = json.loads((DEFAULT_SEED / "collection_roster.json").read_text(encoding="utf-8"))


@dataclass(frozen=True)
class CardSet:
    id: str
    group: str
    label: str
    members: tuple[tuple[str, str], ...]        # (tipo, id), tipo em hero | pro | item | team

    @property
    def size(self) -> int:
        return len(self.members)

    @property
    def reward(self) -> tuple[int, int]:
        return E.set_reward(self.size)


def build_sets(catalog: Catalog) -> list[CardSet]:
    out: list[CardSet] = []
    teams = [catalog.teams[team_id] for team_id in COLLECTION_ROSTER["teams"] if team_id in catalog.teams]
    roster = [catalog.pros[pro_id] for pro_id in COLLECTION_ROSTER["pros"] if pro_id in catalog.pros]
    for t in teams:
        pros = sorted((p for p in roster if p.team == t.id), key=lambda p: (p.position, p.id))
        out.append(CardSet(f"team:{t.id}", "team", f"Time completo: {t.name}",
                           (("team", t.id), *(("pro", p.id) for p in pros))))
    ti = [t.id for t in teams if t.edition.startswith("TI")]
    now = [t.id for t in teams if not t.edition.startswith("TI")]
    if ti:
        out.append(CardSet("edition:ti", "edition", "Campeões do TI", tuple(("team", i) for i in ti)))
    if now:
        out.append(CardSet("edition:atual", "edition", "Times atuais", tuple(("team", i) for i in now)))
    for pos in (1, 2, 3, 4, 5):
        pros = sorted(p.id for p in roster if p.position == pos)
        if pros:
            out.append(CardSet(f"position:{pos}", "position", f"Pos {pos}: todos os pros", tuple(("pro", i) for i in pros)))
    for attr in ("str", "agi", "int", "uni"):
        heroes = sorted(h.id for h in catalog.heroes.values() if h.attr == attr)
        if heroes:
            out.append(CardSet(f"attr:{attr}", "attr", f"Heróis de {ATTR_LABEL[attr]}", tuple(("hero", i) for i in heroes)))
    initial = sorted(i.id for i in catalog.items.values() if i.tier == "initial")
    if initial:
        out.append(CardSet("shop:initial", "shop", SHOP_LABEL["initial"], tuple(("item", i) for i in initial)))
    for cat in ("str", "agi", "int", "universal"):
        items = sorted(i.id for i in catalog.items.values() if i.tier == "complete" and i.category == cat)
        if items:
            out.append(CardSet(f"shop:{cat}", "shop", SHOP_LABEL[cat], tuple(("item", i) for i in items)))
    return out


def have_keys(cards, discovered_items=()) -> set[tuple[str, str]]:
    """Chaves (tipo, id) que o jogador tem no álbum: cópias de herói, pro e time, e itens já descobertos.
    `cards`: iterável de (tipo, id) (ou de tuplas maiores, só os dois primeiros valores importam)."""
    keys = {(c[0], c[1]) for c in cards if c[0] != "item"}
    keys |= {("item", i) for i in discovered_items}
    return keys


def have_count(cs: CardSet, have: set[tuple[str, str]]) -> int:
    return sum(1 for m in cs.members if m in have)


def complete_ids(sets: list[CardSet], have: set[tuple[str, str]]) -> set[str]:
    return {cs.id for cs in sets if have_count(cs, have) == cs.size}


def collection_value(rarities) -> int:
    """Pontos da coleção (D4): soma do valor das cartas (`economy.card_value`) por raridade."""
    return sum(E.card_value(r) for r in rarities)
