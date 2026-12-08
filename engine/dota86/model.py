"""Modelos de dados do Dota86."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Hero:
    id: str
    name: str
    attr: str                 # "str" | "agi" | "int" | "uni"
    positions: tuple[int, ...]
    profile: str              # "early" | "mid" | "late" | "push"
    base: dict                # {"early": float, "mid": float, "late": float}
    push: float
    farm: float = 1.0         # multiplicador de ouro da partida
    required_rarity: str = "common"   # raridade para render 100%
    art_key: str | None = None        # nome interno no Dota 2: chave da imagem oficial (PLAN-009 C3)


@dataclass(frozen=True)
class Item:
    """Definição do item. Igual em todas as edições: a raridade é da carta (ItemInstance)."""
    id: str
    name: str
    category: str             # "str" | "agi" | "int" | "universal"
    tier: str                 # "initial" | "complete"; elegibilidade das filas em catalog.item_fits_build_list
    cost: int                 # ouro da partida
    attrs: dict               # {"str": n, "agi": n, "int": n}
    push: float
    passive: dict | None = None
    required_rarity: str = "common"
    art_key: str | None = None        # nome interno no Dota 2: chave da imagem oficial (PLAN-009 C3)
    sell: int | None = None   # venda: só iniciais, com R.COMBAT_V2 (PLAN-075 D2)
    positions: tuple | None = None   # posições que equipam o item, com R.COMBAT_V2 (PLAN-075 §10)


@dataclass(frozen=True)
class Pro:
    id: str
    name: str
    team: str
    position: int
    signature_pool: tuple[str, ...]
    edition: str = "historic"         # "current" | "historic" | "commemorative"
    required_rarity: str = "epic"
    art_key: str | None = None        # chave da foto do pro (só em testes, atrás da chave; decisão do dono 2026-12-01)
    circulation: str = "beta"         # "beta" | "lenda" (PLAN-DOTA86-025 R3a); a Lenda segue em drops e pedidos
    position_source: str = "jogada"   # "jogada" (mais jogada na competição) | "curado" (resolvida na curadoria)


@dataclass(frozen=True)
class Team:
    id: str
    name: str
    edition: str
    signature_tactic: str
    required_rarity: str = "epic"
    art_key: str | None = None        # id do time no OpenDota: chave do logo oficial (PLAN-DOTA86-015)
    colors: tuple[str, ...] = ()      # cores originais (primária, secundária), #RRGGBB
    circulation: str = "beta"         # "beta" | "lenda" (PLAN-DOTA86-025 R3a)
    level: str = "ti"                 # "aberta" | "regional" | "tier1" | "ti" (nível da competição; define etapas e raridade)
    region: str = "WORLD"             # "SA" | "EU" | "CN" | "SEA" | "NA" | "WORLD" (informativo)


@dataclass
class ItemInstance:
    """Carta de item possuída. A raridade define o potencial e a faixa da durabilidade máxima (PLAN-DOTA86-017)."""
    item_id: str
    rarity: str               # "common" | "rare" | "epic" | "legendary"
    durability: int
    max_durability: int | None = None   # sorteado na criação; None → meio da faixa da raridade

    def __post_init__(self):
        if self.max_durability is None:
            from .rules import RARITY_DURABILITY
            self.max_durability = RARITY_DURABILITY.get(self.rarity, self.durability)


@dataclass
class Slot:
    position: int
    pro_id: str
    hero_id: str
    items: list[ItemInstance] = field(default_factory=list)      # completos, em ordem de compra
    pro_level: int = 1
    starting: list[ItemInstance] = field(default_factory=list)   # iniciais, em ordem de compra
    pro_rarity: str = "legendary"     # raridade das cartas possuídas (padrão: máxima = 100%)
    hero_rarity: str = "legendary"
    mid_items: list[ItemInstance] = field(default_factory=list)
    sales: list[tuple[str, str]] = field(default_factory=list)   # (item vendido, item que a venda ajuda a comprar)


@dataclass
class Lineup:
    slots: list[Slot]          # um por posição 1–5
    team_id: str | None = None
    tactic: str = "balanced"
    name: str = ""
    team_rarity: str = "legendary"

    def slot(self, position: int) -> Slot:
        for s in self.slots:
            if s.position == position:
                return s
        raise KeyError(position)
