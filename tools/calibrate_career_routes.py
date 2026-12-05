"""Choose deterministic Career bot builds and measure them with representative decks."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
from itertools import product
import json
from pathlib import Path
import random
import statistics
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog, play_match, pve
from dota86.builders import smart_lineup
from dota86.model import Lineup, Slot
from dota86.power import effective_power
from pve_sim import fillable_deck

# Interleaved lower ranges let a player switch region without losing the benefit of a stronger deck.
TARGETS = {
    "NA": (735, 865),
    "SA": (735, 940),
    "SEA": (755, 960),
    "CN": (800, 1020),
    "WEU": (825, 1070),
    "EEU": (825, 1070),
    "EU": (890, 1130),
    "EWC2026": (935, 1190),
    "TI2026": (980, 1260),
}
SEED = 86003


def route_stages(manifest):
    for group, route in pve.career_routes(manifest).items():
        for local, entry in enumerate(route["teams"], 1):
            team_id = entry if isinstance(entry, str) else entry["team_id"]
            snapshot_id = (entry.get("snapshot_id") if isinstance(entry, dict) else None)
            snapshot_id = snapshot_id or route.get("snapshots", {}).get(team_id)
            yield route["id"], local, len(route["teams"]), pve.career_stage_number(group, local), team_id, snapshot_id


def calibrate(catalog, manifest):
    stages, previous = {}, {}
    targets = {**TARGETS, **{route["id"]: route["power_range"] for route in pve.career_routes(manifest).values()
                             if "power_range" in route}}
    for route, local, total, number, team_id, snapshot_id in route_stages(manifest):
        if route not in targets:
            continue
        start, end = targets[route]
        target = start + (end - start) * (local - 1) / max(1, total - 1)
        closest = None
        for rarity, initial, complete in product(("common", "rare", "legendary"), (0, 1, 2), (0, 1, 2, 3)):
            base = pve.CareerBuild(rarity=rarity, initial=initial, complete=complete)
            lineup = pve.career_team_bot(catalog, team_id, number, snapshot_id, build=base)
            for level in (1, 3, 5, 8, 11, 14, 17, 20):
                for slot in lineup.slots:
                    slot.pro_level = level
                power = effective_power(catalog, lineup)
                if power <= previous.get(route, 0):
                    continue
                score = (abs(power - target), abs(level - 1), abs(initial - 1))
                if closest is None or score < closest[0]:
                    closest = score, power, replace(base, level=level)
        if closest is None or closest[0][0] > 12:
            raise ValueError(f"{route}/{local}: alvo {target:.1f} sem configuração crescente próxima: {closest}")
        _, power, build = closest
        previous[route] = power
        stages[str(number)] = {"team_id": team_id, "snapshot_id": snapshot_id,
                               "target": round(target, 1), "power": round(power, 1), "build": asdict(build)}
    return {"version": 1, "stages": stages}


def sample(catalog, manifest, balance, samples):
    rng = random.Random(SEED)
    pros, heroes = sorted(catalog.bot_pros()), sorted(catalog.heroes)
    archetypes = {key: [] for key in ("inicial", "gratuito", "plus", "retorno", "avancado")}
    advanced_rng = random.Random(SEED + 1)
    teams = sorted(catalog.bot_teams())
    for _ in range(samples):
        archetypes["inicial"].append(Lineup([
            Slot(position, pro, hero, pro_rarity="common", hero_rarity="common")
            for position, (pro, hero) in enumerate(zip(rng.sample(pros, 5), rng.sample(heroes, 5)), 1)
        ], None, "balanced", "Inicial"))
        for key, extra, level in (("gratuito", 10, 4), ("plus", 16, 7), ("retorno", 30, 10)):
            deck = fillable_deck(catalog, rng, extra)
            for slot in deck.slots:
                slot.pro_level = level
            archetypes[key].append(deck)
        archetypes["avancado"].append(smart_lineup(catalog, advanced_rng.choice(teams), advanced_rng, level=20))
    results = {}
    for route, local, total, number, team_id, snapshot_id in route_stages(manifest):
        stage = balance["stages"].get(str(number))
        if not stage:
            continue
        marker = {1: "inicio", total // 2 + 1: "meio", total: "fim"}.get(local)
        if not marker:
            continue
        bot = pve.career_team_bot(catalog, team_id, number, snapshot_id, build=pve.CareerBuild(**stage["build"]))
        results.setdefault(route, {})[marker] = {
            "poder": stage["power"],
            **{key: sum(play_match(catalog, deck, bot, seed=SEED + i).winner == "A"
                        for i, deck in enumerate(decks)) for key, decks in archetypes.items()},
        }
    return {"perfis_poder_mediano": {key: round(statistics.median(effective_power(catalog, deck) for deck in decks), 1)
                                    for key, decks in archetypes.items()},
            "partidas_por_perfil_e_etapa": samples, "vitorias": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--samples", type=int, default=24)
    args = parser.parse_args()
    if args.samples < 1:
        parser.error("--samples must be positive")
    catalog = load_catalog()
    manifest = pve.career_manifest()
    balance = calibrate(catalog, manifest)
    report = sample(catalog, manifest, balance, args.samples)
    if args.apply:
        pve.CAREER_BALANCE_FILE.write_text(json.dumps(balance, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
