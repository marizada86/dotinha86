"""Circuito PvE em escada (SPEC-DOTA86-005, M1.3).

Cinco circuitos de cinco etapas (SPEC-DOTA86-033); da 6ª etapa em diante o time é fixo. Cada etapa tem um deck-bot **fixo**, para o jogador ver o
adversário antes e tentar de novo contra o mesmo deck. A forma do bot vem da BotSpec; a seed que
escolhe time, heróis e tática vem de data/seed/pve_bots.json, gravado pela calibração
(`tools/pve_sim.py --calibrate --apply`): a taxa de vitória do deck de referência do circuito fica
perto do alvo da etapa e o poder efetivo cresce etapa a etapa dentro do circuito.

As recompensas de progressão ficam em economy.py; aqui só a forma dos bots e a coleção inicial.
"""
from __future__ import annotations

import copy
import json
import random
from dataclasses import dataclass
from pathlib import Path

from . import rules as R
from .builders import best_items, best_starting, fresh
from .catalog import Catalog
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
        BotSpec(S, "common", 1, 1, 0, False, 0.95),     # tutorial: alvos altos protegem os decks
        BotSpec(S, "common", 1, 1, 1, False, 0.93),     # iniciais mais fracos (P2 olha o P90)
        BotSpec(S, "common", 1, 2, 1, False, 0.90),
        BotSpec(S, "common", 1, 2, 2, False, 0.88),
        BotSpec(S, "common", 1, 3, 2, False, 0.85),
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
        st = [fresh(catalog, i, spec.rarity) for i in rng.sample(initial, spec.initial)]
        it = [fresh(catalog, i, spec.rarity) for i in rng.sample(complete, spec.complete)]
        slots.append(Slot(pos, pro, hero, it, spec.level, st, spec.rarity, spec.rarity))
    team = rng.choice(sorted(catalog.bot_teams())) if spec.team_card else None
    return Lineup(slots, team, rng.choice(sorted(R.TACTICS)), "bot", spec.rarity)


def _team_bot(catalog: Catalog, rng: random.Random, spec: BotSpec) -> Lineup:
    """Line-up de um time com herói do pool assinatura e itens de melhor valor, cortada pela spec."""
    team = spec.team
    cap = R.RARITIES.index(spec.rarity)

    def capped(req: str) -> str:
        return R.RARITIES[min(R.RARITIES.index(req), cap)]

    slots, taken = [], set()
    for pos in R.POSITIONS:
        # posição repetida: joga o primeiro por id; posição vaga: "Reserva" anônima (E3)
        mine = sorted(p.id for p in catalog.pros.values() if p.team == team and p.position == pos)
        pro = catalog.pro(mine[0] if mine else f"reserva_{pos}")
        pool = [h for h in pro.signature_pool if pos in catalog.heroes[h].positions and h not in taken] \
            or [h.id for h in catalog.heroes.values() if pos in h.positions and h.id not in taken]
        hero = rng.choice(sorted(pool))
        taken.add(hero)
        st = [fresh(catalog, i, capped(catalog.items[i].required_rarity))
              for i in best_starting(catalog, hero)[:spec.initial]]
        # os completos mais valiosos, comprados do mais barato ao mais caro
        it = [fresh(catalog, i, capped(catalog.items[i].required_rarity))
              for i in best_items(catalog, hero, spec.complete)]
        slots.append(Slot(pos, pro.id, hero, it, spec.level, st,
                          capped(pro.required_rarity), capped(catalog.heroes[hero].required_rarity)))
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
    for pos in staffed:
        hero_id = cards[chosen[pos][1]][1]
        first = max((i for i in items if i not in used and usable_item(catalog, cards[i][1], cards[i][3])),
                    key=lambda i: (value(hero_id, cards[i][1]), -order[cards[i][2]], -i), default=None)
        if first is not None:
            used.add(first)
            bags[(pos, catalog.items[cards[first][1]].tier)].append(first)
    pairs = sorted(((value(cards[chosen[pos][1]][1], cards[i][1]), -order[cards[i][2]], i, pos)
                    for i in items for pos in staffed), reverse=True)
    for _, _, i, pos in pairs:
        tier = catalog.items[cards[i][1]].tier
        bag = bags[(pos, tier)]
        if i in used or len(bag) >= ITEMS_PER_LIST:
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
