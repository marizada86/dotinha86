"""Retrato congelado de um deck (SPEC-DOTA86-008, M2): deck de defesa do PvP e replay pela seed.

O retrato guarda valores, não referências a cartas: raridade, nível, durabilidade (atual e máxima) e tática do momento em que foi salvo.
Mudanças na coleção não alteram a defesa até o jogador salvar de novo. `play_match` com os dois retratos e a seed
reproduz a partida (MM2).
"""
from __future__ import annotations

import hashlib
import json

from . import rules as R
from .model import ItemInstance, Lineup, Slot

SNAPSHOT_VERSION = 2      # v2 (PLAN-DOTA86-017): item = [id, raridade, atual, máximo]; v1 = [id, raridade, atual]
MID_SNAPSHOT_VERSION = 3
READABLE_VERSIONS = (1, 2, MID_SNAPSHOT_VERSION)


def _items(lst: list[ItemInstance]) -> list[list]:
    return [[i.item_id, i.rarity, i.durability, i.max_durability] for i in lst]


def lineup_to_json(lineup: Lineup) -> dict:
    return {
        "v": MID_SNAPSHOT_VERSION if any(s.mid_items for s in lineup.slots) else SNAPSHOT_VERSION,
        "name": lineup.name,
        "tactic": lineup.tactic,
        "team": lineup.team_id,
        "team_rarity": lineup.team_rarity,
        "slots": [{"pos": s.position, "pro": s.pro_id, "pro_rarity": s.pro_rarity, "level": s.pro_level,
                   "hero": s.hero_id, "hero_rarity": s.hero_rarity,
                   "starting": _items(s.starting), "items": _items(s.items),
                   **({"mid_items": _items(s.mid_items)} if s.mid_items else {}),
                   **({"sales": [list(x) for x in s.sales]} if s.sales else {})}
                  for s in sorted(lineup.slots, key=lambda s: s.position)],
    }


def _read_item(i: list) -> ItemInstance:
    """Retrato salvo antes de uma mudança de faixa de durabilidade: o máximo sobe/desce para a faixa atual da raridade
    (o desgaste atual nunca passa do máximo), senão a partida seria recusada pela validação do catálogo."""
    inst = ItemInstance(*i)
    rng = R.RARITY_DURABILITY_RANGE.get(inst.rarity)
    if rng:
        inst.max_durability = min(max(inst.max_durability, rng[0]), rng[1])
        inst.durability = min(inst.durability, inst.max_durability)
    return inst


def lineup_from_json(data: dict) -> Lineup:
    if data.get("v") not in READABLE_VERSIONS:
        raise ValueError(f"versão de retrato desconhecida: {data.get('v')}")
    slots = [Slot(s["pos"], s["pro"], s["hero"], [_read_item(i) for i in s["items"]], s["level"],
                  [_read_item(i) for i in s["starting"]], s["pro_rarity"], s["hero_rarity"],
                  mid_items=[_read_item(i) for i in s.get("mid_items", [])],
                  sales=[tuple(x) for x in s.get("sales", [])])
             for s in data["slots"]]
    return Lineup(slots, data["team"], data["tactic"], data["name"], data["team_rarity"])


def snapshot_hash(data: dict) -> str:
    """Impressão digital do retrato (JSON compacto e ordenado): detecta defesa alterada e retratos repetidos."""
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
