"""Caminho do colecionador (PLAN-DOTA86-013, D4–D5): o que falta para o deck ficar completo e qual
ferramenta resolve cada buraco.

Deck completo (definição da K0): em cada lane, da Pos 1 à Pos 5,
  - um **pro daquela posição**;
  - um **herói apto** àquela posição (sem repetir herói);
  - pelo menos **um item utilizável** (durabilidade > 0): completo, ou inicial que caiba no ouro inicial.

Um deck só "válido" (5 pros e 5 heróis quaisquer) já joga; o completo é o objetivo do Capítulo 1 do guia e a
condição da conquista "Deck completo".

Cartas: [(tipo, id, raridade, durabilidade)] como em pve.autofill. Tudo puro, sem Django.
"""
from __future__ import annotations

from collections import Counter

from . import economy as E
from . import rules as R
from .catalog import Catalog

NEEDS = ("pro", "hero", "item")


def usable_item(catalog: Catalog, item_id: str, durability) -> bool:
    it = catalog.items[item_id]
    if (durability or 0) <= 0:
        return False
    return it.tier == "complete" or it.cost <= R.STARTING_GOLD


def _hero_matching(catalog: Catalog, hero_ids: set[str], positions=R.POSITIONS) -> dict[int, str]:
    """Máximo de posições com herói apto distinto (emparelhamento bipartido; 5 posições, poucos heróis)."""
    match: dict[str, int] = {}          # herói → posição

    def augment(pos: int, seen: set[str]) -> bool:
        for h in sorted(hero_ids):
            if pos in catalog.heroes[h].positions and h not in seen:
                seen.add(h)
                if h not in match or augment(match[h], seen):
                    match[h] = pos
                    return True
        return False

    for pos in positions:
        augment(pos, set())
    return {pos: h for h, pos in match.items()}


def deck_gaps(catalog: Catalog, cards: list[tuple]) -> list[dict]:
    """Buracos do melhor deck completo possível com a coleção: [{pos, need}], need em pro | hero | item."""
    pros = {catalog.pros[c[1]].position for c in cards if c[0] == "pro"}
    heroes = _hero_matching(catalog, {c[1] for c in cards if c[0] == "hero"})
    items = sum(1 for c in cards if c[0] == "item" and usable_item(catalog, c[1], c[3]))
    gaps = []
    for pos in R.POSITIONS:
        if pos not in pros:
            gaps.append({"pos": pos, "need": "pro"})
        if pos not in heroes:
            gaps.append({"pos": pos, "need": "hero"})
    for pos in list(R.POSITIONS)[items:]:
        gaps.append({"pos": pos, "need": "item"})
    return gaps


def is_complete(catalog: Catalog, cards: list[tuple]) -> bool:
    return not deck_gaps(catalog, cards)


def lineup_complete(catalog: Catalog, lineup) -> bool:
    """O deck salvo é completo? (pro na posição, herói apto, ≥1 item utilizável por lane)."""
    if sorted(s.position for s in lineup.slots) != list(R.POSITIONS):
        return False
    if len({s.hero_id for s in lineup.slots}) != len(lineup.slots):
        return False
    for s in lineup.slots:
        if catalog.pros[s.pro_id].position != s.position or s.position not in catalog.heroes[s.hero_id].positions:
            return False
        if not any(usable_item(catalog, i.item_id, i.durability) for i in s.items + s.starting + s.mid_items):
            return False
    return True


def tips(catalog: Catalog, cards: list[tuple], *, discovered: set[str], forges_left: int, points: int,
         fragments: int, singles_left: int, chests_left: int, free_chest_left: bool,
         forged: set[int] = frozenset()) -> list[dict]:
    """Uma dica por buraco, com a ferramenta mais barata que resolve (tabela da D5), mais as melhorias
    por Fusão. Cada dica: {pos, need, tool, card?, text}. tool em forge | single | themed_position | themed_items |
    free_chest | pve | fuse | dismantle.

    `forged`: índices em `cards` que são cópias da Forja (não fundem nem desmontam)."""
    gaps = deck_gaps(catalog, cards)
    out: list[dict] = []
    pts, forges, singles = points, forges_left, singles_left

    # jogar exige 5 pro-players e 5 heróis diferentes, mesmo fora de posição
    can_play = (sum(c[0] == "pro" for c in cards) >= len(R.POSITIONS)
                and len({c[1] for c in cards if c[0] == "hero"}) >= len(R.POSITIONS))

    def no_money(g):
        if free_chest_left:
            return {**g, "tool": "free_chest", "text": "Abra o baú grátis de hoje: ele pode trazer o que falta."}
        if singles <= 0 and points >= E.SINGLE_CARD_PRICE:      # o que trava é o limite da janela, não o dinheiro
            return {**g, "tool": "wait", "text": f"Os pacotes avulsos desta janela acabaram: novos liberam a cada "
                                                 f"{E.SINGLES_RESET_HOURS} h (00h, 08h e 16h)."}
        if not can_play:
            return {**g, "tool": "wait", "text": "Sem 5 pro-players e 5 heróis ainda não dá para jogar: "
                                                 "o baú grátis volta amanhã."}
        return {**g, "tool": "pve", "text": "Jogue o Circuito Amador com o deck provisório: as vitórias dão Pontos."}

    forgeable = sorted(i for i in discovered if i in catalog.items
                       and E.FORGE_PRICE["initial" if catalog.items[i].tier == "initial"
                                         else catalog.items[i].required_rarity] is not None
                       and (catalog.items[i].tier == "complete" or catalog.items[i].cost <= R.STARTING_GOLD))
    # Plano do dia, decidido antes de listar: 2 avulsas custam o mesmo que 1 Baú de Posição e são certas, então o
    # baú só entra (uma vez por posição sem pro nem herói) quando as avulsas do dia não bastam.
    by_pos = Counter(g["pos"] for g in gaps if g["need"] in ("pro", "hero"))
    items_left = sum(g["need"] == "item" for g in gaps) - (min(forges, sum(g["need"] == "item" for g in gaps))
                                                         if forgeable else 0)
    need_singles = sum(by_pos.values()) + items_left
    chest_pos: set[int] = set()
    budget, chests_free = pts, chests_left
    for pos in sorted(p for p, n in by_pos.items() if n == 2):
        if need_singles <= singles or budget < E.THEMED_CHEST_PRICE or chests_free <= 0:
            break
        chest_pos.add(pos)
        need_singles -= 2
        budget -= E.THEMED_CHEST_PRICE
        chests_free -= 1
    done_pos: set[int] = set()
    for g in gaps:
        pos, need = g["pos"], g["need"]
        if need in ("pro", "hero"):
            if pos in chest_pos:
                if pos in done_pos:
                    continue
                done_pos.add(pos)
                pts -= E.THEMED_CHEST_PRICE
                out.append({**g, "need": "pro+hero", "tool": "themed_position",
                            "text": f"Falta pro-player e herói na Pos {pos}: o Baú de Posição {pos} traz pro-players e heróis aptos."})
                continue
            if pts >= E.SINGLE_CARD_PRICE and singles > 0:
                pts -= E.SINGLE_CARD_PRICE
                singles -= 1
                what = "um pro-player da" if need == "pro" else "um herói apto à"
                out.append({**g, "tool": "single", "text": f"Compre {what} Pos {pos} no pacote avulso."})
            else:
                out.append(no_money(g))
            continue
        # item
        if forges > 0 and forgeable:
            forges -= 1
            pick = forgeable[0]
            out.append({**g, "tool": "forge", "card": pick,
                        "text": f"Forje um {catalog.items[pick].name} para a Pos {pos}: grátis, 1 por dia."})
        elif pts >= E.SINGLE_CARD_PRICE and singles > 0:
            pts -= E.SINGLE_CARD_PRICE
            singles -= 1
            out.append({**g, "tool": "single", "text": f"Compre um item para a Pos {pos} no pacote avulso."})
        else:
            out.append(no_money(g))

    # melhorias: pares iguais (não forjados) que dá para fundir
    pairs = Counter((c[0], c[1], c[2]) for n, c in enumerate(cards) if n not in forged and c[2] != "legendary")
    for (kind, cid, rar), n in sorted(pairs.items()):
        if n < 2:
            continue
        nxt = R.RARITIES[R.RARITIES.index(rar) + 1]
        cost = E.FUSION_COST[nxt]
        if fragments >= cost:
            out.append({"pos": None, "need": "rarity", "tool": "fuse", "card": cid,
                        "text": "Você tem 2 cópias iguais: funda para subir a raridade."})
        else:
            out.append({"pos": None, "need": "rarity", "tool": "dismantle", "card": cid,
                        "text": "Desmonte repetidas que não entram no deck para juntar Fragmentos e fundir."})
        break
    return out


# --- jogador novo seguindo o guia (E7′; usado por tools/collector_sim.py, pve_sim.py e testes) --------------

def _card(c):
    k, i, r = c
    return (k, i, r, R.RARITY_DURABILITY[r] if k == "item" else None)


def follow_tips(catalog: Catalog, rng, cards: list[tuple], *, points: int, fragments: int,
                vip: bool = False) -> tuple[list[tuple], dict]:
    """Segue as dicas (sem PvE) com as ferramentas de um dia até o deck ficar completo ou elas acabarem.
    Devolve as cartas novas da coleção e {ferramenta: vezes, "points_left": n}."""
    from . import chests
    cards = list(cards)
    lim = E.limits(vip)
    discovered = {c[1] for c in cards if c[0] == "item"}
    forges, singles, chests_left = lim["forges"], lim["singles"], lim["chests"]
    used: Counter = Counter()
    for _ in range(40):
        if not deck_gaps(catalog, cards):
            break
        tip = next(t for t in tips(catalog, cards, discovered=discovered, forges_left=forges, points=points,
                                   fragments=fragments, singles_left=singles, chests_left=chests_left,
                                   free_chest_left=False) if t["need"] != "rarity")
        tool, pos = tip["tool"], tip["pos"]
        if tool == "forge":
            forges -= 1
            cards.append(("item", tip["card"], "common", R.RARITY_DURABILITY["common"]))
        elif tool == "themed_position":
            points -= E.THEMED_CHEST_PRICE
            chests_left -= 1
            cards += [_card(c) for c in chests.themed_chest(catalog, rng, "position", pos)]
        elif tool == "single":
            points -= E.SINGLE_CARD_PRICE
            singles -= 1
            if tip["need"] == "pro":
                cards.append(("pro", rng.choice(sorted(p.id for p in catalog.pros.values() if p.position == pos)),
                              "common", None))
            elif tip["need"] == "hero":
                have = {c[1] for c in cards if c[0] == "hero"}
                cards.append(("hero", rng.choice(sorted(h.id for h in catalog.heroes.values()
                                                        if pos in h.positions and h.id not in have)), "common", None))
            else:
                cards.append(("item", rng.choice(sorted(i for i, it in catalog.items.items() if it.tier == "complete"
                                                        and it.required_rarity == "common")),
                              "common", R.RARITY_DURABILITY["common"]))
        else:
            break
        used[tool] += 1
        discovered |= {c[1] for c in cards if c[0] == "item"}
    return cards, {**used, "points_left": points}


def new_player_day_one(catalog: Catalog, rng, floor: dict | None = None, kit_points: int | None = None,
                       kit_fragments: int | None = None) -> tuple[list[tuple], dict]:
    """Conta nova no dia 1: pacote inicial aleatório, baú grátis e as dicas do guia com o kit (sem PvE)."""
    from . import chests
    cards: list[tuple] = []
    for idx in range(E.STARTER_CHESTS):
        cards += [_card(c) for c in chests.starter_chest(catalog, rng, idx, cards, floor=floor)]
    after_pack = len(deck_gaps(catalog, cards))
    bonus = chests.draw_chest_bonus(chests.pools(catalog), rng)
    cards += [_card(c) for c in chests.random_cards(catalog, rng, E.SHOP_CHEST_CARDS)]
    if bonus:
        cards.append(_card(bonus))
    cards, info = follow_tips(catalog, rng, cards,
                              points=E.STARTER_KIT_POINTS if kit_points is None else kit_points,
                              fragments=E.STARTER_KIT_FRAGMENTS if kit_fragments is None else kit_fragments)
    return cards, {**info, "gaps_after_pack": after_pack, "complete": is_complete(catalog, cards)}
