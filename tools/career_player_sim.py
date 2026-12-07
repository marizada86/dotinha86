"""Com que deck um jogador gratuito chega ao fim do Campeonato Regional (PLAN-DOTA86-070, lote 1).

Jogador novo: pacote inicial, baú grátis e kit (como em `collector`), depois vence a Carreira etapa por etapa, 10
partidas por dia, com o deck do "Preencher com a coleção". Conta baús, prêmios de 1ª vitória, cartas de fim de bloco,
desgaste dos itens e XP dos pros Raros ou melhores. Não funde, não conserta, não usa Forja nem missões.

    python -B tools/career_player_sim.py                  # SA, 40 jogadores
    python -B tools/career_player_sim.py --region NA --players 100
"""
from __future__ import annotations

import argparse
import random
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import chests, collector, pve  # noqa: E402
from dota86 import economy as E  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.catalog import load_catalog  # noqa: E402
from dota86.match import play_match  # noqa: E402
from dota86.power import effective_power  # noqa: E402

PHASE_ENDS = (10, 20, 30, 40)


def card(c):
    kind, cid, rarity = c[:3]
    return [kind, cid, rarity, R.RARITY_DURABILITY[rarity] if kind == "item" else None, 0]     # último: XP


def shop_chest(cat, rng, cards):
    cards += [card(c) for c in chests.random_cards(cat, rng, E.SHOP_CHEST_CARDS)]
    bonus = chests.draw_chest_bonus(chests.pools(cat), rng)
    if bonus:
        cards.append(card(bonus))


def build(cat, cards):
    """Deck do preencher, com o nível dos pros. Devolve (lineup, índices usados por posição)."""
    lineup, used = pve.autofill(cat, [tuple(c[:4]) for c in cards])
    for slot in lineup.slots:
        for c in cards:
            if c[0] == "pro" and c[1] == slot.pro_id and c[2] == slot.pro_rarity:
                slot.pro_level = E.level_from_xp(c[4])
                break
    return lineup, used


def career_bot(cat, region, step):
    if step <= 40:
        return pve.career_pronet_bot(cat, step, region)
    route, number = route_stage(f"REG_{region}", step - 40)
    entry = route["teams"][step - 41]
    return pve.career_route_bot(cat, entry["team_id"], number, entry["snapshot_id"])


def route_stage(route_id, local):
    group, route = next((g, r) for g, r in pve.career_routes().items() if r["id"] == route_id)
    return route, pve.career_stage_number(group, local)


def wear(cards, lineup, result):
    """Desgasta os itens comprados; item quebrado sai da coleção."""
    for pos, lists in result.bought["A"].items():
        slot = lineup.slot(int(pos))
        for name in R.BUILD_LISTS:
            for index in lists.get(name, []):
                bought = getattr(slot, name)[index]
                for c in cards:
                    if c[0] == "item" and c[1] == bought.item_id and c[2] == bought.rarity and c[3] == bought.durability:
                        c[3] -= R.DURABILITY_PER_MATCH
                        break
    cards[:] = [c for c in cards if c[0] != "item" or c[3] > 0]


def run_player(cat, region, seed, max_matches=200):
    rng = random.Random(seed)
    first_day, _ = collector.new_player_day_one(cat, rng)
    cards = [card(c) for c in first_day]
    points = matches = step = bought_today = 0
    day, losses, marks = 1, 0, {}
    step = 1
    while step <= 45 and matches < max_matches:
        if matches and matches % E.DAILY_FULL_REWARD_MATCHES == 0:
            day, bought_today = day + 1, 0
            shop_chest(cat, rng, cards)                                   # baú grátis do dia
        while points >= E.CHEST_PRICE and bought_today < E.DAILY_CHESTS["free"]:
            points, bought_today = points - E.CHEST_PRICE, bought_today + 1
            shop_chest(cat, rng, cards)
        lineup, _ = build(cat, cards)
        result = play_match(cat, lineup, career_bot(cat, region, step), seed=rng.randrange(1 << 31))
        matches += 1
        won = result.winner == "A"
        points += E.POINTS_WIN if won else E.POINTS_LOSS
        if step <= 40:                                                  # o Campeonato Regional não gasta item
            wear(cards, lineup, result)
        for slot in lineup.slots:
            for c in cards:
                if c[0] == "pro" and c[1] == slot.pro_id and E.pro_levels_up(c[2]):
                    c[4] += E.PRO_XP_WIN if won else E.PRO_XP_LOSS
                    break
        if not won:
            losses += 1
            continue
        points += E.PVE_FIRST_CLEAR[1][0]
        if step in PHASE_ENDS or step == 45:                              # carta do roster do adversário
            owned = {c[1] for c in cards if c[0] == "pro"}
            new = next((s.pro_id for s in career_bot(cat, region, step).slots
                        if s.pro_id in cat.pros and s.pro_id not in owned), None)
            if new:
                cards.append(card(("pro", new, cat.pros[new].required_rarity)))
        if step == 45:
            cards += [card(c) for c in chests.random_cards(cat, rng, E.CHEST_CARDS)]
        if step in (40, 45):
            marks[step] = snapshot(cat, cards, matches, day, losses)
        step += 1
    return {"reached": step - 1, "marks": marks, "cards": cards}


def snapshot(cat, cards, matches, day, losses):
    lineup, _ = build(cat, cards)
    return {
        "matches": matches, "day": day, "losses": losses, "power": effective_power(cat, lineup),
        "complete": sum(len(s.items) for s in lineup.slots), "starting": sum(len(s.starting) for s in lineup.slots),
        "rare_pros": sum(s.pro_rarity != "common" for s in lineup.slots),
        "level": st.mean(s.pro_level for s in lineup.slots), "lineup": lineup,
    }


def next_bots(cat, region):
    """Primeira e última etapa das eliminatórias abertas e fechadas da região."""
    qualifiers = "EU" if region in ("WEU", "EEU") else region
    out = {}
    for label, route_id in (("abertas", f"OPEN_{qualifiers}"), ("fechadas", f"CLOSED_{qualifiers}")):
        route, _ = route_stage(route_id, 1)
        for name, local in (("primeira", 1), ("última", len(route["teams"]))):
            entry = route["teams"][local - 1]
            out[f"{name} das {label}"] = pve.career_route_bot(cat, entry["team_id"], route_stage(route_id, local)[1],
                                                              entry["snapshot_id"])
    return out


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("--region", default="SA")
    ap.add_argument("--players", type=int, default=40)
    a = ap.parse_args()
    cat = load_catalog()
    players = [run_player(cat, a.region, seed) for seed in range(a.players)]
    done = [p for p in players if 45 in p["marks"]]
    print(f"região {a.region}: {len(done)}/{a.players} terminaram o Campeonato Regional; etapa mediana {st.median(p['reached'] for p in players)}")
    for mark, label in ((40, "fim do Pro Net"), (45, "fim do Campeonato Regional")):
        rows = [p["marks"][mark] for p in players if mark in p["marks"]]
        if not rows:
            continue
        print(label, {k: round(st.median(r[k] for r in rows), 1)
                      for k in ("matches", "day", "losses", "power", "complete", "starting", "rare_pros", "level")})
    rng = random.Random(9)
    for name, bot in next_bots(cat, a.region).items():
        wins = [play_match(cat, p["marks"][45]["lineup"], bot, seed=rng.randrange(1 << 31)).winner == "A"
                for p in done for _ in range(20)]
        if wins:
            print(f"vitória contra a {name}: {sum(wins) / len(wins):.0%}")


if __name__ == "__main__":
    main()
