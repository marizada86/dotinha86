"""Carga e validação do catálogo (R2)."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field, replace
from pathlib import Path

from . import rules as R
from .model import Hero, Item, Lineup, Pro, Team
from .itemfx import load_item_fx

DEFAULT_SEED = Path(__file__).resolve().parents[2] / "data" / "seed"


CIRCULATIONS = ("beta", "lenda")
TEAM_LEVELS = ("aberta", "regional", "tier1", "ti")
REGIONS = ("SA", "EU", "CN", "SEA", "NA", "WORLD")
POSITION_SOURCES = ("jogada", "curado")


RESERVES = {f"reserva_{n}": Pro(f"reserva_{n}", "Reserva", "", n, (), "current", "common") for n in R.POSITIONS}


class CatalogError(ValueError):
    pass


def item_fits_build_list(item: Item, queue: str) -> bool:
    if queue == "starting":
        return item.tier == "initial"
    if queue == "mid_items":      # com o combate novo (item com funções) o Mid aceita qualquer completo
        return item.tier == "initial" or item.positions is not None or item.id in R.MID_COMPLETE_ITEMS
    return queue == "items" and item.tier == "complete"


@dataclass
class Catalog:
    heroes: dict[str, Hero]
    items: dict[str, Item]
    pros: dict[str, Pro]
    teams: dict[str, Team]
    combat_v2: bool = False       # preços e regras de build do PLAN-DOTA86-075
    item_fx: dict = field(default_factory=dict)    # mecânicas dos itens na luta (lotes G e H, só com combat_v2)
    counters: dict = field(default_factory=dict)   # (herói com vantagem, herói contra) -> força (E-F, só com combat_v2)
    farm_profile: dict = field(default_factory=dict)   # herói -> (índice de last hits, índice de XP) (PLAN-077 N1, só com combat_v2)
    counter_notes: dict = field(default_factory=dict)  # (herói com vantagem, herói contra) -> motivo, para as telas (só com combat_v2)

    # Circulação (PLAN-DOTA86-025 R3a): `pros`/`teams` seguem com tudo (contas antigas, drops, pedidos, replays);
    # `visible_*` é só o que está em circulação "beta", para telas e contagens que escondem as Lendas.
    def visible_pros(self) -> dict[str, Pro]:
        return {k: p for k, p in self.pros.items() if p.circulation == "beta"}

    def visible_teams(self) -> dict[str, Team]:
        return {k: t for k, t in self.teams.items() if t.circulation == "beta"}

    def pro(self, pro_id: str) -> Pro:
        """Pro-player do catálogo ou a "Reserva" anônima de um bot (não é carta: fora de `pros`)."""
        return self.pros.get(pro_id) or RESERVES[pro_id]

    # Sorteios soltos (Amador, line-ups prontos): os times da Aberta e da Regional podem ter posição vaga, então ficam
    # fora; na Carreira eles entram com time fixo (SPEC-DOTA86-033).
    def bot_teams(self) -> dict[str, Team]:
        return {k: t for k, t in self.teams.items() if t.level not in ("aberta", "regional")}

    def bot_pros(self) -> dict[str, Pro]:
        teams = self.bot_teams()
        return {k: p for k, p in self.pros.items() if p.team in teams}

    def validate_lineup(self, lineup: Lineup) -> None:
        positions = sorted(s.position for s in lineup.slots)
        if positions != list(R.POSITIONS):
            raise CatalogError(f"lineup precisa das posições 1–5, recebeu {positions}")
        heroes = [s.hero_id for s in lineup.slots]
        if len(set(heroes)) != len(heroes):
            raise CatalogError("o mesmo herói não pode aparecer duas vezes no time")
        if lineup.tactic not in R.TACTICS:
            raise CatalogError(f"tática desconhecida: {lineup.tactic}")
        if lineup.team_id is not None and lineup.team_id not in self.teams:
            raise CatalogError(f"time desconhecido: {lineup.team_id}")
        if lineup.team_rarity not in R.RARITIES:
            raise CatalogError(f"raridade inválida do time: {lineup.team_rarity}")
        for s in lineup.slots:
            if s.pro_id not in self.pros and s.pro_id not in RESERVES:
                raise CatalogError(f"pro desconhecido: {s.pro_id}")
            if s.hero_id not in self.heroes:
                raise CatalogError(f"herói desconhecido: {s.hero_id}")
            if len(s.sales) > R.MAX_SALES or any(
                    len(x) != 2 or not all(isinstance(i, str) for i in x) for x in s.sales):
                raise CatalogError(f"slot {s.position}: sequência de venda inválida")
            if len(s.items) > R.MAX_ITEMS:
                raise CatalogError(f"slot {s.position}: mais de {R.MAX_ITEMS} itens completos")
            if len(s.starting) + len(s.mid_items) > R.MAX_ITEMS:
                raise CatalogError(f"slot {s.position}: mais de {R.MAX_ITEMS} itens somados no Início e Mid")
            if not 1 <= s.pro_level <= R.MAX_LEVEL:
                raise CatalogError(f"slot {s.position}: nível inválido {s.pro_level}")
            if s.pro_rarity not in R.RARITIES or s.hero_rarity not in R.RARITIES:
                raise CatalogError(f"slot {s.position}: raridade inválida de pro/herói")
            for queue in R.BUILD_LISTS:
                for inst in getattr(s, queue):
                    if inst.item_id not in self.items:
                        raise CatalogError(f"item desconhecido: {inst.item_id}")
                    if not item_fits_build_list(self.items[inst.item_id], queue):
                        raise CatalogError(f"slot {s.position}: {inst.item_id} não é elegível para {queue}")
                    rng = R.RARITY_DURABILITY_RANGE.get(inst.rarity)
                    if rng is None:
                        raise CatalogError(f"{inst.item_id}: raridade inválida {inst.rarity}")
                    cap = inst.max_durability
                    if not rng[0] <= cap <= rng[1]:
                        raise CatalogError(f"{inst.item_id}: durabilidade máxima {cap} fora de {rng[0]}..{rng[1]}")
                    if not 0 <= inst.durability <= cap:
                        raise CatalogError(f"{inst.item_id}: durabilidade fora de 0..{cap}")


def _load(path: Path, name: str) -> list[dict]:
    with open(path / f"{name}.json", encoding="utf-8") as f:
        return json.load(f)


def _unique(rows: list[dict], kind: str) -> None:
    seen = set()
    for r in rows:
        if r["id"] in seen:
            raise CatalogError(f"{kind}: id duplicado {r['id']}")
        seen.add(r["id"])


def _required(row: dict, kind: str) -> str:
    r = row.get("required_rarity")
    if r not in R.RARITIES:
        raise CatalogError(f"{kind} {row['id']}: required_rarity ausente ou inválida")
    return r


def _combat_v2(path: Path, items: dict[str, Item]) -> dict[str, Item]:
    """Itens do combate novo (SPEC-DOTA86-075): preço, venda dos iniciais, funções e passivas que nunca ativavam."""
    with open(path / "prices_742.json", encoding="utf-8") as f:
        cost = json.load(f)["cost"]
    if set(cost) != set(items):
        raise CatalogError(f"prices_742: itens sem preço ou desconhecidos: {sorted(set(cost) ^ set(items))}")
    if any(not isinstance(v, int) or v <= 0 for v in cost.values()):
        raise CatalogError("prices_742: custo inválido")
    with open(path / "item_roles.json", encoding="utf-8") as f:
        roles = json.load(f)["positions"]
    if set(roles) != set(items):
        raise CatalogError(f"item_roles: itens sem função ou desconhecidos: {sorted(set(roles) ^ set(items))}")
    if any(not v or any(p not in R.POSITIONS for p in v) for v in roles.values()):
        raise CatalogError("item_roles: posições inválidas")

    def passive(i: Item):          # completo não existe no early: a passiva passa para o mid (lote A)
        if i.tier == "complete" and i.passive and i.passive["phase"] == "early":
            return {**i.passive, "phase": "mid"}
        return i.passive

    return {k: replace(i, cost=cost[k], sell=cost[k] // 2 if i.tier == "initial" else None,
                       positions=tuple(roles[k]), passive=passive(i)) for k, i in items.items()}


def _farm_profile(path: Path, heroes) -> dict:
    """PLAN-077 N1: quanto cada herói farma em relação à posição dele: { herói: (lh_index, xp_index) }."""
    with open(path / "farm_profile.json", encoding="utf-8") as f:
        rows = json.load(f)["heroes"]
    out = {}
    for hid, v in rows.items():
        if hid not in heroes:
            raise CatalogError(f"farm_profile: herói desconhecido {hid}")
        if not (0.5 <= v["lh_index"] <= 1.5 and 0.8 <= v["xp_index"] <= 1.2):
            raise CatalogError(f"farm_profile: índice fora da faixa em {hid}")
        out[hid] = (float(v["lh_index"]), float(v["xp_index"]))
    return out


def _counters(path: Path, heroes) -> dict:
    """Vantagens entre heróis (PLAN-075 §5): { (quem tem vantagem, contra quem): 0,03 leve ou 0,06 forte }."""
    with open(path / "counters.json", encoding="utf-8") as f:
        pairs = json.load(f)["pairs"]
    out = {}
    for p in pairs:
        if p["adv"] not in heroes or p["vs"] not in heroes or p["adv"] == p["vs"]:
            raise CatalogError(f"counters: herói desconhecido ou repetido em {p}")
        if p["force"] not in R.COUNTER_FORCE:
            raise CatalogError(f"counters: força inválida em {p}")
        if (p["vs"], p["adv"]) in out:
            raise CatalogError(f"counters: relação contraditória em {p}")
        out[(p["adv"], p["vs"])] = R.COUNTER_FORCE[p["force"]]
    return out


def _counter_notes(path: Path) -> dict:
    """Motivo de cada vantagem de `counters.json`, só para mostrar ao jogador."""
    with open(path / "counters.json", encoding="utf-8") as f:
        return {(p["adv"], p["vs"]): p.get("reason", "") for p in json.load(f)["pairs"]}


def load_catalog(path: str | Path = DEFAULT_SEED, combat_v2: bool | None = None) -> Catalog:
    """`combat_v2` None segue a chave R.COMBAT_V2 (preços e regras de build novos só com ela)."""
    path = Path(path)
    raw = {n: _load(path, n) for n in ("heroes", "items", "pros", "teams")}
    for kind, rows in raw.items():
        _unique(rows, kind)

    heroes = {}
    for h in raw["heroes"]:
        if h["attr"] not in ("str", "agi", "int", "uni"):
            raise CatalogError(f"herói {h['id']}: atributo inválido {h['attr']}")
        if set(h["base"]) != set(R.PHASES):
            raise CatalogError(f"herói {h['id']}: base precisa de early/mid/late")
        if not h["positions"] or any(p not in R.POSITIONS for p in h["positions"]):
            raise CatalogError(f"herói {h['id']}: posições inválidas")
        if not 0.5 <= float(h.get("farm", 1.0)) <= 1.5:
            raise CatalogError(f"herói {h['id']}: farm fora de 0,5..1,5")
        heroes[h["id"]] = Hero(h["id"], h["name"], h["attr"], tuple(h["positions"]),
                               h["profile"], dict(h["base"]), float(h["push"]), float(h.get("farm", 1.0)),
                               _required(h, "herói"), h.get("art_key"))

    items = {}
    for i in raw["items"]:
        if "rarity" in i:
            raise CatalogError(f"item {i['id']}: raridade é da carta possuída, não da definição")
        if int(i.get("cost", 0)) <= 0:
            raise CatalogError(f"item {i['id']}: custo ausente ou inválido")
        if i.get("tier") not in ("initial", "complete"):
            raise CatalogError(f"item {i['id']}: tier precisa ser initial ou complete")
        p = i.get("passive")
        if p and (p["type"] not in ("phase_flat", "phase_mult") or p["phase"] not in R.PHASES):
            raise CatalogError(f"item {i['id']}: passiva inválida")
        items[i["id"]] = Item(i["id"], i["name"], i["category"], i["tier"], int(i["cost"]), dict(i["attrs"]),
                              float(i["push"]), p, _required(i, "item"), i.get("art_key"))

    teams = {}
    for t in raw["teams"]:
        if t["signature_tactic"] not in R.TACTICS:
            raise CatalogError(f"time {t['id']}: tática assinatura inválida")
        colors = tuple(t.get("colors", ()))
        if colors and (len(colors) != 2 or not all(re.fullmatch(r"#[0-9A-Fa-f]{6}", c) for c in colors)):
            raise CatalogError(f"time {t['id']}: colors precisa de 2 cores #RRGGBB")
        circ, level, region = t.get("circulation", "beta"), t.get("level", "ti"), t.get("region", "WORLD")
        if circ not in CIRCULATIONS:
            raise CatalogError(f"time {t['id']}: circulation inválida {circ}")
        if level not in TEAM_LEVELS:
            raise CatalogError(f"time {t['id']}: level inválido {level}")
        if region not in REGIONS:
            raise CatalogError(f"time {t['id']}: region inválida {region}")
        teams[t["id"]] = Team(t["id"], t["name"], t["edition"], t["signature_tactic"], _required(t, "time"),
                              t.get("art_key"), colors, circ, level, region)

    pros = {}
    for p in raw["pros"]:
        if p["team"] not in teams:
            raise CatalogError(f"pro {p['id']}: time inexistente {p['team']}")
        if p["position"] not in R.POSITIONS:
            raise CatalogError(f"pro {p['id']}: posição inválida")
        for h in p["signature_pool"]:
            if h not in heroes:
                raise CatalogError(f"pro {p['id']}: herói assinatura inexistente {h}")
        if p.get("edition", "historic") not in ("current", "historic", "commemorative"):
            raise CatalogError(f"pro {p['id']}: edição inválida")
        circ = p.get("circulation", teams[p["team"]].circulation)      # o pro herda a circulação do time
        if circ not in CIRCULATIONS:
            raise CatalogError(f"pro {p['id']}: circulation inválida {circ}")
        psrc = p.get("position_source", "jogada")
        if psrc not in POSITION_SOURCES:
            raise CatalogError(f"pro {p['id']}: position_source inválido {psrc}")
        pros[p["id"]] = Pro(p["id"], p["name"], p["team"], p["position"], tuple(p["signature_pool"]),
                            p.get("edition", "historic"), _required(p, "pro"), p.get("art_key"), circ, psrc)

    v2 = R.COMBAT_V2 if combat_v2 is None else combat_v2
    if v2:
        items = _combat_v2(path, items)

    return Catalog(heroes, items, pros, teams, v2, load_item_fx(path, items) if v2 else {},
                   _counters(path, heroes) if v2 else {}, _farm_profile(path, heroes) if v2 else {},
                   _counter_notes(path) if v2 else {})
