"""Bots da escada legada e da Carreira baseada em manifesto.

`CIRCUITS`/`pve_bots.json` continuam para compatibilidade, simulações e saves antigos. A progressão nova
usa `career_manifest.json`; seus bots são determinísticos por desafio, separados do processo de calibração.
As recompensas continuam em `economy.py` e na camada de serviços.
"""
from __future__ import annotations

import copy
import json
import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from . import rules as R
from .builders import best_items, best_starting, fresh, pick_for
from .builds import compatible, room_sales
from .catalog import Catalog, item_fits_build_list
from .collector import _hero_matching, usable_item
from .model import ItemInstance, Lineup, Slot
from .power import effective_power, item_attr_value


@dataclass(frozen=True)
class BotSpec:
    style: str           # "starter": pros e heróis aleatórios, itens baratos · "team": line-up com critério
    rarity: str          # raridade máxima das cartas do bot (cada carta fica no mínimo entre ela e o requisito)
    level: int           # nível dos pros
    initial: int         # quantos itens iniciais por herói
    complete: int        # quantos itens completos por herói
    team_card: bool      # usa a carta de time
    target: float        # taxa de vitória-alvo do deck de referência contra este bot
    reference: str | None = None   # referência própria da etapa (None = a do circuito)
    team: str | None = None        # time fixo da etapa (None = sorteado; só o Amador, que não mostra time)

    def key(self) -> list:
        return [self.style, self.rarity, self.level, self.initial, self.complete, self.team_card, self.target,
                self.reference, self.team]


@dataclass(frozen=True)
class Circuit:
    id: int
    name: str
    reference: str       # deck de referência da calibração (ver tools/pve_sim.py)
    stages: tuple[BotSpec, ...]


S, T = "starter", "team"
CIRCUITS: tuple[Circuit, ...] = (
    Circuit(1, "Circuito Amador", "novo", (               # vencível com a coleção inicial (meta < 15 min)
        BotSpec(S, "common", 1, 1, 0, True, 0.95),      # amadores agora exibem carta de time
        BotSpec(S, "common", 1, 1, 1, True, 0.93),
        BotSpec(S, "common", 1, 2, 1, True, 0.90),
        BotSpec(S, "common", 1, 2, 2, True, 0.88),
        BotSpec(S, "common", 1, 3, 2, True, 0.85),
    )),
    # Alvos, níveis e itens da calibração do B-008c2 (CANON-DOTA86-B008c2-alvos; PVE-r10).
    Circuit(2, "Qualificatória Aberta", "comum_nv1", (
        BotSpec(T, "common", 1, 3, 3, False, 0.65, "dia3", "rebeldes_2026"),
        BotSpec(T, "common", 1, 3, 4, False, 0.60, "dia3", "team_dk_2026"),
        BotSpec(T, "common", 1, 3, 5, True, 0.55, None, "rising_rage_2026"),
        BotSpec(T, "common", 2, 4, 5, True, 0.50, None, "lindorfitos_2026"),
        BotSpec(T, "common", 3, 4, 5, True, 0.45, None, "red_hot_chilli_pibble_2026"),
    )),
    Circuit(3, "Qualificatória Regional", "comum_nv1", (
        BotSpec(T, "common", 1, 4, 3, True, 0.45, None, "x5gaming_2026"),
        BotSpec(T, "common", 1, 4, 5, True, 0.40, None, "hokori_2026"),
        BotSpec(T, "common", 7, 4, 6, True, 0.35, None, "estar_backs_2026"),
        BotSpec(T, "common", 1, 4, 6, True, 0.30, None, "amaru_2026"),
        BotSpec(T, "common", 7, 4, 6, True, 0.25, None, "playtime_2026"),
    )),
    Circuit(4, "Tier 1", "raro_nv10", (
        BotSpec(T, "rare", 6, 4, 0, True, 0.80, None, "resilience_2026"),
        BotSpec(T, "rare", 11, 4, 4, True, 0.70, None, "vici_2026"),
        BotSpec(T, "rare", 9, 4, 5, True, 0.60, None, "gamerlegion_2026"),
        BotSpec(T, "rare", 16, 4, 5, True, 0.55, None, "aurora_2026"),
        BotSpec(T, "rare", 12, 4, 6, True, 0.50, None, "lgd_2026"),
    )),
    Circuit(5, "The International", "cheio_nv20", (
        BotSpec(T, "legendary", 10, 2, 3, True, 0.80, None, "liquid_2026"),
        BotSpec(T, "legendary", 6, 2, 3, True, 0.70, None, "betboom_2026"),
        BotSpec(T, "legendary", 20, 2, 3, True, 0.60, None, "yandex_2026"),
        BotSpec(T, "legendary", 20, 4, 1, True, 0.55, None, "parivision_2026"),
        BotSpec(T, "legendary", 1, 2, 5, True, 0.50, None, "spirit_2026"),
    )),
)
STAGES: tuple[tuple[Circuit, int, BotSpec], ...] = tuple(
    (c, i + 1, spec) for c in CIRCUITS for i, spec in enumerate(c.stages))
STAGE_COUNT = len(STAGES)          # etapas numeradas de 1 a STAGE_COUNT, em ordem
ITEMS_PER_LIST = 3                 # "Preencher com a coleção": até 3 iniciais e 3 completos por herói
STAGE_MIN_STEP = 0.02              # poder efetivo de cada bot ≥ 2% acima do anterior no circuito (P1)
BOTS_FILE = Path(__file__).resolve().parents[2] / "data" / "seed" / "pve_bots.json"
CAREER_ROSTERS_FILE = Path(__file__).resolve().parents[2] / "data" / "seed" / "career_rosters.json"
CAREER_MANIFEST_FILE = Path(__file__).resolve().parents[2] / "data" / "seed" / "career_manifest.json"
CAREER_ROUTE_START = 11000
CAREER_ROUTE_SPAN = 100


@lru_cache(maxsize=1)
def career_manifest() -> dict:
    return json.loads(CAREER_MANIFEST_FILE.read_text(encoding="utf-8"))


def career_routes(manifest: dict | None = None) -> dict[int, dict]:
    manifest = career_manifest() if manifest is None else manifest
    return {route["stage_group"]: route for route in sorted(manifest["routes"], key=lambda r: r["stage_group"])}


def career_regions(manifest: dict | None = None) -> dict[str, list[str]]:
    """Região → times de 2026 que formam o Pro Net dela (PLAN-DOTA86-069)."""
    manifest = career_manifest() if manifest is None else manifest
    return manifest["pro_net"]["regions"]


def career_region_pros(catalog: Catalog, region: str) -> list:
    """Pros de todos os times da região, em qualquer nível de competição, em ordem estável."""
    teams = set(career_regions().get(region, ()))
    if not teams:
        raise ValueError(f"região {region} inexistente")
    return sorted((x for x in catalog.pros.values() if x.team in teams), key=lambda x: x.id)


def career_stage_number(group: int, local: int) -> int:
    return CAREER_ROUTE_START + group * CAREER_ROUTE_SPAN + local


@lru_cache(maxsize=1)
def _career_bot_rosters() -> tuple[dict[str, str], dict[str, dict[int, str]]]:
    """Mapeia time→snapshot e posição→carta para montar cada bot com o roster do evento."""
    data = json.loads(CAREER_ROSTERS_FILE.read_text(encoding="utf-8"))
    snapshots = {}
    for snapshot in data.get("snapshots", []):
        players = {
            int(player["position"]): player["pro_id"]
            for player in snapshot.get("players", [])
            if player.get("position") is not None and player.get("pro_id")
        }
        snapshots[snapshot["id"]] = players
    return data.get("bot_snapshots", {}), snapshots


def stage_info(n: int) -> tuple[Circuit, int, BotSpec]:
    if not 1 <= n <= STAGE_COUNT:
        raise ValueError(f"etapa {n} inexistente")
    return STAGES[n - 1]


def stage_reference(n: int) -> str:
    c, _, spec = stage_info(n)
    return spec.reference or c.reference


def is_circuit_final(n: int) -> bool:
    c, idx, _ = stage_info(n)
    return idx == len(c.stages)


# --- coleção inicial e decks de jogador novo ----------------------------------

def _cheap_pools(catalog: Catalog) -> tuple[list[str], list[str]]:
    initial = sorted(i for i, it in catalog.items.items() if it.tier == "initial"
                     and it.cost <= R.STARTING_GOLD and sum(it.attrs.values()) > 0)
    complete = sorted(i for i, it in catalog.items.items() if it.tier == "complete"
                      and it.required_rarity == "common")
    return initial, complete


def starter_pack(catalog: Catalog, rng: random.Random, n_initial: int, n_complete: int) -> list[tuple[str, str]]:
    """Baús iniciais garantidos (PLAN-001 §8.1): 5 pros (um por posição), 5 heróis aptos sem repetir,
    1 time e itens baratos. Tudo Comum. Retorna [(tipo, id)]; a raridade é sempre "common"."""
    out, heroes = [], set()
    for pos in R.POSITIONS:
        pro = rng.choice(sorted(x.id for x in catalog.pros.values() if x.position == pos))
        hero = rng.choice(sorted(h.id for h in catalog.heroes.values() if pos in h.positions and h.id not in heroes))
        heroes.add(hero)
        out += [("pro", pro), ("hero", hero)]
    out.append(("team", rng.choice(sorted(catalog.teams))))
    initial, complete = _cheap_pools(catalog)
    out += [("item", i) for i in rng.choices(initial, k=n_initial)]
    out += [("item", i) for i in rng.sample(complete, n_complete)]
    return out


def _starter_bot(catalog: Catalog, rng: random.Random, spec: BotSpec) -> Lineup:
    """Deck como o de um jogador novo: pros e heróis aleatórios, itens baratos."""
    initial, complete = _cheap_pools(catalog)
    slots, heroes = [], set()
    for pos in R.POSITIONS:
        pro = rng.choice(sorted(x.id for x in catalog.bot_pros().values() if x.position == pos))
        hero = rng.choice(sorted(h.id for h in catalog.heroes.values() if pos in h.positions and h.id not in heroes))
        heroes.add(hero)
        if catalog.combat_v2:
            start_ids = pick_for(catalog, pos, rng.sample(initial, len(initial)), spec.initial)
            late_ids = pick_for(catalog, pos, rng.sample(complete, len(complete)), spec.complete, start_ids)
        else:
            start_ids, late_ids = rng.sample(initial, spec.initial), rng.sample(complete, spec.complete)
        st = [fresh(catalog, i, spec.rarity) for i in start_ids]
        it = [fresh(catalog, i, spec.rarity) for i in late_ids]
        slots.append(Slot(pos, pro, hero, it, spec.level, st, spec.rarity, spec.rarity))
    team = rng.choice(sorted(catalog.bot_teams())) if spec.team_card else None
    return Lineup(slots, team, rng.choice(sorted(R.TACTICS)), "bot", spec.rarity)


def career_pronet_level(stage: int) -> int:
    """Nível dos pros no desafio 1 a 40: 1 · 1 a 3 · 4 a 7 · 8 a 12."""
    low, high = ((1, 1), (1, 3), (4, 7), (8, 12))[(stage - 1) // 10]
    return round(low + (high - low) * ((stage - 1) % 10) / 9)


def career_pronet_bot(catalog: Catalog, stage: int, region: str) -> Lineup:
    """Adversário determinístico do Pro Net da região; a fase define itens, funções e alinhamento de pros."""
    if not 1 <= stage <= 40:
        raise ValueError(f"desafio Pro Net {stage} inexistente")
    phase = (stage - 1) // 10
    within = (stage - 1) % 10 + 1
    phase_spec = career_manifest()["pro_net"]["phases"][phase]
    rng = random.Random(f"pronet:{region}:{stage}")
    all_pros = career_region_pros(catalog, region)
    heroes = sorted(catalog.heroes.values(), key=lambda x: x.id)
    initial_pool, complete_pool = _cheap_pools(catalog)
    uses_items = phase_spec["items"]
    mid_pool = [item for item in complete_pool if item_fits_build_list(catalog.items[item], "mid_items")]
    late_pool = [item for item in complete_pool if item_fits_build_list(catalog.items[item], "items")]
    slots, used_heroes, used_teams, used_names = [], set(), set(), set()

    level = career_pronet_level(stage)
    build = within if uses_items else 0                  # um item completo a mais por etapa, nas posições 1, 2, 3…
    for index, pos in enumerate(R.POSITIONS):
        # a mesma pessoa pode ter mais de uma carta (elenco por evento): não repete nome no time
        fitting = [p for p in all_pros if p.name.lower() not in used_names
                   and (not phase_spec["pro_positions"] or p.position == pos)]
        candidates = [p for p in fitting if p.team not in used_teams] or fitting
        if not candidates:
            raise ValueError(f"catálogo sem pro na posição {pos}")
        early = phase == 0 and within <= 3
        pro = rng.choice(([p for p in candidates if p.position != pos] if early else []) or candidates)
        used_teams.add(pro.team)
        used_names.add(pro.name.lower())

        if phase_spec["hero_roles"]:
            role_heroes = [h for h in heroes if pos in h.positions and h.id not in used_heroes]
        else:
            role_heroes = [h for h in heroes if h.id not in used_heroes]
            if early:
                role_heroes = [h for h in role_heroes if pos not in h.positions] or role_heroes
        if not role_heroes:
            raise ValueError("catálogo sem cinco heróis distintos para o Pro Net")
        if phase_spec["hero_roles"] and phase_spec["pro_positions"]:
            signature = [catalog.heroes[h] for h in pro.signature_pool if h in catalog.heroes
                         and pos in catalog.heroes[h].positions and h not in used_heroes]
            hero = rng.choice(signature or role_heroes)
        else:
            hero = rng.choice(role_heroes)
        used_heroes.add(hero.id)

        has_mid, has_late = index < build, index < build - len(R.POSITIONS)
        if catalog.combat_v2:
            taken: list[str] = []
            for wanted, pool in ((has_mid, initial_pool), (has_mid, mid_pool), (has_late, late_pool)):
                one = pick_for(catalog, pos, rng.sample(pool, len(pool)), int(bool(wanted)), taken)
                taken += one or [""]
            starting, mid, late = ([fresh(catalog, i, "common")] if i else [] for i in taken)
        else:
            starting = [fresh(catalog, rng.choice(initial_pool), "common")] if has_mid else []
            mid = [fresh(catalog, rng.choice(mid_pool), "common")] if has_mid and mid_pool else []
            late = [fresh(catalog, rng.choice(late_pool), "common")] if has_late and late_pool else []
        slots.append(Slot(pos, pro.id, hero.id, items=late, pro_level=level, starting=starting, mid_items=mid,
                          pro_rarity="common", hero_rarity="common"))

    return Lineup(slots, None, rng.choice(sorted(R.TACTICS)),
                  f"Pro Net · {phase_spec['name']} · {within}/10", "common")


@lru_cache(maxsize=1)
def _career_roster_data() -> dict:
    return json.loads(CAREER_ROSTERS_FILE.read_text(encoding="utf-8"))


@lru_cache(maxsize=256)
def career_team_snapshot(team_id: str, preferred_id: str | None = None) -> dict:
    data = _career_roster_data()
    preferred = preferred_id or data.get("bot_snapshots", {}).get(team_id)
    snapshots = [s for s in data.get("snapshots", []) if s.get("team_id") == team_id]
    if preferred_id:
        snapshots = [s for s in snapshots if s.get("id") == preferred_id]
    elif preferred:
        snapshots.sort(key=lambda s: s.get("id") != preferred)
    return next((s for s in snapshots if {
        int(p["position"]) for p in s.get("players", [])
        if p.get("position") is not None and p.get("pro_id")
    } == set(R.POSITIONS)), {})


@dataclass(frozen=True)
class CareerBuild:
    level: int = 1
    rarity: str = "legendary"      # teto: cada carta fica no máximo no próprio requisito (100% de potencial)
    items: int = 0                 # itens completos somados no time; cada herói com build leva também um inicial


# itens completos do time, do primeiro ao último desafio de cada fase (PLAN-DOTA86-070 r4)
CAREER_PHASE_ITEMS = {"regional": (10, 14), "open": (0, 8), "closed": (6, 14), "road": (12, 20), "ti": (20, 30)}
CAREER_REGIONAL_LEVELS = (13, 14, 15, 16, 17)


def career_route_build(phase: str, index: int, count: int) -> CareerBuild:
    """Nível, raridade e itens do desafio `index` (1 em diante). Até as eliminatórias o time ainda está subindo;
    das abertas em diante é tudo no máximo."""
    low, high = CAREER_PHASE_ITEMS[phase]
    items = high if count == 1 else round(low + (high - low) * (index - 1) / (count - 1))
    if phase != "regional":
        return CareerBuild(R.MAX_LEVEL, "legendary", items)
    level = CAREER_REGIONAL_LEVELS[min(index, len(CAREER_REGIONAL_LEVELS)) - 1]
    # Comum só chega ao nível 15 num pro que pede Rara: os dois últimos já usam Rara
    return CareerBuild(level, "rare" if level > 15 else "common", items)


def career_team_bot(catalog: Catalog, team_id: str, seed: int, snapshot_id: str | None = None,
                    *, build: CareerBuild = CareerBuild()) -> Lineup:
    """Time inteiro, com carta de time: elenco do evento quando há registro, senão os pros do time no catálogo."""
    snapshot = career_team_snapshot(team_id, snapshot_id)
    if snapshot:
        by_position = {int(p["position"]): p["pro_id"] for p in snapshot["players"]
                       if p.get("position") is not None and p.get("pro_id")}
    else:
        if snapshot_id:
            raise ValueError(f"time {team_id} não tem o snapshot {snapshot_id}")
        by_position = {}
        for pro in sorted(catalog.pros.values(), key=lambda x: x.id):
            if pro.team == team_id:
                by_position.setdefault(pro.position, pro.id)
    if set(by_position) != set(R.POSITIONS):
        raise ValueError(f"time {team_id} sem as cinco posições")
    rng = random.Random(seed)
    slots, used = [], set()
    tier = R.RARITIES.index(build.rarity)

    def capped(rarity):
        return R.RARITIES[min(tier, R.RARITIES.index(rarity))]

    for index, pos in enumerate(R.POSITIONS):
        pro = catalog.pro(by_position[pos])
        if pro.team != team_id or pro.position != pos:
            raise ValueError(f"elenco diverge do catálogo em {team_id}/{pos}")
        pool = [h for h in pro.signature_pool if h in catalog.heroes and pos in catalog.heroes[h].positions and h not in used]
        pool = pool or [h.id for h in catalog.heroes.values() if pos in h.positions and h.id not in used]
        hero_id = rng.choice(sorted(pool))
        used.add(hero_id)
        count = min(R.MAX_ITEMS, build.items // len(R.POSITIONS) + (index < build.items % len(R.POSITIONS)))
        start_ids = best_starting(catalog, hero_id, position=pos)[:1] if count else []
        starting = [fresh(catalog, i, capped(catalog.items[i].required_rarity)) for i in start_ids]
        complete = [fresh(catalog, i, capped(catalog.items[i].required_rarity))
                    for i in best_items(catalog, hero_id, count, position=pos, taken=start_ids)]
        slot = Slot(pos, pro.id, hero_id, complete, build.level, starting,
                    capped(pro.required_rarity), capped(catalog.heroes[hero_id].required_rarity))
        slot.sales = room_sales(catalog, slot)
        slots.append(slot)
    team = catalog.teams[team_id]
    return Lineup(slots, team_id, team.signature_tactic, "bot", capped(team.required_rarity))


def career_route_bot(catalog: Catalog, team_id: str, stage: int, snapshot_id: str | None = None) -> Lineup:
    """Adversário do desafio `stage` de uma fase por time: nível e itens saem da posição dele na fase."""
    group, local = divmod(stage - CAREER_ROUTE_START, CAREER_ROUTE_SPAN)
    route = career_routes()[group]
    return career_team_bot(catalog, team_id, stage, snapshot_id,
                           build=career_route_build(route["phase"], local, len(route["teams"])))


def _team_bot(catalog: Catalog, rng: random.Random, spec: BotSpec) -> Lineup:
    """Line-up de um time com herói do pool assinatura e itens de melhor valor, cortada pela spec."""
    team = spec.team
    cap = R.RARITIES.index(spec.rarity)

    def capped(req: str) -> str:
        return R.RARITIES[min(R.RARITIES.index(req), cap)]

    bot_rosters, snapshots = _career_bot_rosters()
    snapshot_id = bot_rosters.get(team)
    snapshot = snapshots.get(snapshot_id, {}) if snapshot_id else {}
    slots, taken = [], set()
    for pos in R.POSITIONS:
        roster_pro_id = snapshot.get(pos)
        if roster_pro_id:
            pro = catalog.pro(roster_pro_id)
            if pro.team != team or pro.position != pos:
                raise ValueError(f"roster {snapshot_id}: carta {roster_pro_id} não corresponde ao time/posição {team}/{pos}")
        else:
            # Posição vaga: Reserva anônima (E3); sem snapshot, mantém o primeiro registro existente.
            mine = sorted(p.id for p in catalog.pros.values() if p.team == team and p.position == pos)
            pro = catalog.pro(mine[0] if mine else f"reserva_{pos}")
        pool = [h for h in pro.signature_pool if pos in catalog.heroes[h].positions and h not in taken] \
            or [h.id for h in catalog.heroes.values() if pos in h.positions and h.id not in taken]
        hero = rng.choice(sorted(pool))
        taken.add(hero)
        start_ids = best_starting(catalog, hero, position=pos)[:spec.initial]
        st = [fresh(catalog, i, capped(catalog.items[i].required_rarity)) for i in start_ids]
        # os completos mais valiosos, comprados do mais barato ao mais caro
        it = [fresh(catalog, i, capped(catalog.items[i].required_rarity))
              for i in best_items(catalog, hero, spec.complete, position=pos, taken=start_ids)]
        slot = Slot(pos, pro.id, hero, it, spec.level, st,
                    capped(pro.required_rarity), capped(catalog.heroes[hero].required_rarity))
        slot.sales = room_sales(catalog, slot)
        slots.append(slot)
    t = catalog.teams[team]
    tactic = t.signature_tactic if spec.team_card else rng.choice(sorted(R.TACTICS))
    return Lineup(slots, team if spec.team_card else None, tactic, "bot", capped(t.required_rarity))


def build_bot(catalog: Catalog, n: int, seed: int) -> Lineup:
    """Candidato a bot da etapa n gerado com `seed` (a calibração escolhe a seed; ver pve_sim.py)."""
    c, idx, spec = stage_info(n)
    lu = (_starter_bot if spec.style == S else _team_bot)(catalog, random.Random(seed), spec)
    lu.name = f"{c.name} {idx}/{len(c.stages)}"
    return lu


class StaleBotsError(RuntimeError):
    """data/seed/pve_bots.json não corresponde a CIRCUITS: recalibrar."""


def load_bot_seeds(path: Path = BOTS_FILE) -> dict[int, int]:
    data = json.loads(path.read_text(encoding="utf-8"))
    seeds = {}
    for row in data["stages"]:
        n = row["stage"]
        if n > STAGE_COUNT or row["spec"] != stage_info(n)[2].key():
            raise StaleBotsError(f"pve_bots.json desatualizado na etapa {n}: rode tools/pve_sim.py --calibrate --apply")
        seeds[n] = row["seed"]
    if set(seeds) != set(range(1, STAGE_COUNT + 1)):
        raise StaleBotsError("pve_bots.json incompleto: rode tools/pve_sim.py --calibrate --apply")
    return seeds


_BOTS: dict[tuple[int, int], Lineup] = {}


def _stage_bot_cached(catalog: Catalog, n: int) -> Lineup:
    key = (id(catalog), n)
    if key not in _BOTS:
        _BOTS[key] = build_bot(catalog, n, load_bot_seeds()[n])
    return _BOTS[key]


def stage_bot(catalog: Catalog, n: int) -> Lineup:
    """Deck-bot fixo da etapa n (cópia: quem chama pode mexer à vontade)."""
    return copy.deepcopy(_stage_bot_cached(catalog, n))


def career_pros(catalog: Catalog) -> dict[str, int]:
    """{pro_id: primeira etapa do Modo Carreira em que ele é adversário}. O pacote avulso de um desses pro-players só
    abre depois de vencer essa etapa; quem não aparece em nenhum adversário segue livre (decisão do dono, 2026-12-02)."""
    first: dict[str, int] = {}
    for n in range(1, STAGE_COUNT + 1):
        for slot in _stage_bot_cached(catalog, n).slots:
            if slot.pro_id in catalog.pros:       # a Reserva não é carta
                first.setdefault(slot.pro_id, n)
    return first


def locked_singles(catalog: Catalog, cleared: int) -> dict[str, int]:
    """Pro-players ainda bloqueados no pacote avulso para quem venceu `cleared` etapas: {pro_id: etapa a vencer}."""
    return {pid: n for pid, n in career_pros(catalog).items() if n > cleared}


def stage_power(catalog: Catalog, n: int) -> float:
    return effective_power(catalog, _stage_bot_cached(catalog, n))


def bot_summary(catalog: Catalog, n: int) -> dict:
    """O que a tela do circuito mostra sobre o adversário."""
    c, idx, spec = stage_info(n)
    lu = _stage_bot_cached(catalog, n)
    return {
        "stage": n, "circuit": c.id, "circuit_name": c.name, "index": idx, "of": len(c.stages),
        "final": idx == len(c.stages), "tactic": lu.tactic,
        "team": catalog.teams[lu.team_id].name + " " + catalog.teams[lu.team_id].edition if lu.team_id else None,
        "target": spec.target, "rarity": spec.rarity, "level": spec.level, "initial": spec.initial, "complete": spec.complete,
        "heroes": [catalog.heroes[s.hero_id].name for s in lu.slots],
        "power": round(effective_power(catalog, lu), 1),
    }


def collection_deck(catalog: Catalog, cards: list[tuple], tactic: str = "balanced") -> Lineup:
    return autofill(catalog, cards, tactic)[0]


def autofill(catalog: Catalog, cards: list[tuple], tactic: str = "balanced",
             partial: bool = False, fixed: dict | None = None) -> tuple[Lineup | None, dict]:
    """"Preencher com a coleção": monta o melhor deck simples com as cartas que o jogador tem.

    `partial` (PLAN-DOTA86-013 D4): com pros ou heróis de menos, preenche o que dá e deixa a lane com pro/herói
    None (o Lineup volta None); o jogador vê os buracos e completa pelo caminho do colecionador.

    cards = [(tipo, id, raridade, durabilidade[, máxima])]. Retorna o Lineup e, por posição, os índices em
    `cards` usados (para a API montar o deck com as cartas certas).
    Por posição: pro da posição (maior raridade), herói apto (assinatura do pro primeiro). Itens com
    durabilidade vão para o herói que mais aproveita o atributo deles (até 3 iniciais e 3 completos
    por herói, o 1º inicial cabendo no ouro inicial); em cada herói, compra do mais barato ao mais caro.
    """
    order = {r: i for i, r in enumerate(R.RARITIES)}
    pool = sorted(enumerate(cards), key=lambda ic: (-order[ic[1][2]], ic[0]))
    used: set[int] = set()

    def take(pred):
        for i, c in pool:
            if i not in used and pred(c):
                used.add(i)
                return i
        return None

    chosen: dict[int, tuple[int, int]] = {}
    heroes_taken: set[str] = set()
    # `fixed` (Montador): {posição: (índice do pro, índice do herói)}; só os itens são escolhidos
    if fixed is not None:
        chosen = dict(fixed)
        used.update(i for pair in fixed.values() for i in pair if i is not None)
    free = () if fixed is not None else R.POSITIONS
    pros = {pos: take(lambda c, pos=pos: c[0] == "pro" and catalog.pros[c[1]].position == pos) for pos in free}
    for pos in free:                   # pro deslocado só depois de cada posição pegar o seu
        if pros[pos] is None:
            pros[pos] = take(lambda c: c[0] == "pro")
    for pos in free:
        pro = pros[pos]
        sig = catalog.pros[cards[pro][1]].signature_pool if pro is not None else ()
        # herói apto que não tira a posição de outro (PLAN-DOTA86-013: o "Preencher" fecha o deck completo
        # sempre que a coleção permite; ver collector.deck_gaps)
        rest = [p for p in R.POSITIONS if p > pos]
        avail = {c[1] for i, c in pool if i not in used and c[0] == "hero" and c[1] not in heroes_taken}
        target = len(_hero_matching(catalog, avail, [pos] + rest))

        def keeps(c):
            return 1 + len(_hero_matching(catalog, avail - {c[1]}, rest)) >= target

        hero = None
        for pred in (lambda c: c[1] in sig and pos in catalog.heroes[c[1]].positions and keeps(c),
                     lambda c: pos in catalog.heroes[c[1]].positions and keeps(c),
                     lambda c: pos in catalog.heroes[c[1]].positions,
                     lambda c: True):
            hero = take(lambda c, pred=pred: c[0] == "hero" and c[1] not in heroes_taken and pred(c))
            if hero is not None:
                break
        if (pro is None or hero is None) and not partial:
            raise ValueError("coleção sem pros ou heróis suficientes para 5 posições")
        if hero is not None:
            heroes_taken.add(cards[hero][1])
        chosen[pos] = (pro, hero)

    def value(hero_id: str, item_id: str) -> float:
        item = catalog.items[item_id]
        v = item_attr_value(catalog.heroes[hero_id], item) + item.push * 0.5
        if item.passive and item.passive["type"] == "phase_flat":
            v += item.passive["value"]
        return v

    bags: dict[tuple[int, str], list[int]] = {(pos, t): [] for pos in R.POSITIONS for t in ("initial", "complete")}
    items = [i for i, c in pool if i not in used and c[0] == "item" and (c[3] or 0) > 0]
    # 1º um item utilizável por lane (deck completo), depois o resto por valor
    staffed = [pos for pos in R.POSITIONS if chosen[pos][1] is not None]     # itens só vão para lane com herói
    def fits(pos: int, i: int) -> bool:
        have = [cards[j][1] for t in ("initial", "complete") for j in bags[(pos, t)]]
        return compatible(catalog, pos, have, cards[i][1])

    for pos in staffed:
        hero_id = cards[chosen[pos][1]][1]
        first = max((i for i in items if i not in used and usable_item(catalog, cards[i][1], cards[i][3]) and fits(pos, i)),
                    key=lambda i: (value(hero_id, cards[i][1]), -order[cards[i][2]], -i), default=None)
        if first is not None:
            used.add(first)
            bags[(pos, catalog.items[cards[first][1]].tier)].append(first)
    pairs = sorted(((value(cards[chosen[pos][1]][1], cards[i][1]), -order[cards[i][2]], i, pos)
                    for i in items for pos in staffed), reverse=True)
    for _, _, i, pos in pairs:
        tier = catalog.items[cards[i][1]].tier
        bag = bags[(pos, tier)]
        if i in used or len(bag) >= ITEMS_PER_LIST or not fits(pos, i):
            continue
        used.add(i)
        bag.append(i)

    slots, keys = [], {}
    for pos in R.POSITIONS:
        pro, hero = chosen[pos]
        st = sorted(bags[(pos, "initial")], key=lambda i: (catalog.items[cards[i][1]].cost, i))
        if st and catalog.items[cards[st[0]][1]].cost > R.STARTING_GOLD:
            st = []                     # nada cabe na loja inicial: melhor não travar a fila
        it = sorted(bags[(pos, "complete")], key=lambda i: (catalog.items[cards[i][1]].cost, i))
        keys[pos] = {"pro": pro, "hero": hero, "starting": st, "items": it}
        if pro is None or hero is None:
            continue
        slots.append(Slot(pos, cards[pro][1], cards[hero][1],
                          [ItemInstance(*cards[i][1:5]) for i in it], 1,
                          [ItemInstance(*cards[i][1:5]) for i in st],
                          cards[pro][2], cards[hero][2]))
    team = take(lambda c: c[0] == "team")
    if len(slots) < len(R.POSITIONS):
        return None, {"slots": keys, "team": team}
    lu = Lineup(slots, cards[team][1] if team is not None else None, tactic, "jogador",
                cards[team][2] if team is not None else "common")
    return lu, {"slots": keys, "team": team}
