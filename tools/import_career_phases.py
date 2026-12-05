"""Import reviewed competition phases without rewriting existing card identities."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
RESEARCH = ROOT / "data" / "research" / "circuitos" / "career_2026_phases.json"

QUALIFIERS = ["EU", "CN", "SEA", "SA", "NA"]
ROUTE_REQUIREMENTS = {"EU": ["WEU", "EEU"], "EWC2026": QUALIFIERS, "TI2026": QUALIFIERS}
PLAYER_ALIASES = {("resilience_2026", "echozz"): {"echo", "echoechozz"}}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def name_key(name):
    return "".join(ch for ch in name.casefold() if ch.isalnum())


def add_phase(phase, season, teams, pros, rosters, routes):
    route_id = phase["route"]
    route = routes.setdefault(route_id, {
        "id": route_id, "name": phase["name"], "competition": phase["name"], "teams": [],
        "source": phase["source"], "requires_any": phase.get("requires_any", ROUTE_REQUIREMENTS.get(route_id, [])),
        "stage_group": max((existing["stage_group"] for existing in routes.values()), default=-1) + 1,
        "season": season,
    })
    if route["season"] != season:
        raise ValueError(f"Rota {route_id} pertence a {route['season']}; use outro ID para {season}")
    if route["stage_group"] > 216:
        raise ValueError("Grupo de desafios excede o limite de stage do banco")
    if "power_range" in phase:
        lower, upper = phase["power_range"]
        if not 0 < lower <= upper or route.get("power_range", [lower, upper]) != [lower, upper]:
            raise ValueError(f"{route_id}: faixa de poder inválida ou divergente entre fases")
        route["power_range"] = [lower, upper]
    existing_entries = {(entry["team_id"], entry["snapshot_id"]) for entry in route["teams"] if isinstance(entry, dict)}
    legacy_entries = {entry: index for index, entry in enumerate(route["teams"]) if isinstance(entry, str)}
    for team_id, name, names in phase["teams"]:
        teams.setdefault(team_id, {
            "id": team_id, "name": name, "edition": f"Atual {season}", "signature_tactic": "balanced",
            "required_rarity": "rare", "circulation": "beta", "level": "regional", "region": phase["region"],
        })
        snapshot_id = f"{team_id}_{phase['id']}"
        if snapshot_id in rosters:
            prior = rosters[snapshot_id]
            if prior["event_id"] != phase["id"] or [row["name"] for row in prior["players"]] != names:
                raise ValueError(f"{snapshot_id}: roster de edição existente. Use um novo ID de fase para outra escalação.")
        players = []
        for position, player in enumerate(names, 1):
            key = name_key(player)
            aliases = {key} | PLAYER_ALIASES.get((team_id, key), set())
            previous = next((row for row in pros.values() if row["team"] == team_id
                             and row["position"] == position and name_key(row["name"]) in aliases), None)
            if previous is None:
                name_part = re.sub(r"[^a-z0-9]+", "_", player.casefold()).strip("_")[:28] or "player"
                pro_id = f"{team_id}_{phase['id']}_p{position}_{name_part}"
                previous = {
                    "id": pro_id, "name": player, "team": team_id, "position": position,
                    "signature_pool": [], "edition": "current", "required_rarity": "rare",
                    "circulation": "beta", "position_source": "curado", "source": phase["source"],
                }
                pros[pro_id] = previous
            players.append({"name": player, "position": position, "pro_id": previous["id"]})
        rosters[snapshot_id] = {
            "id": snapshot_id, "team_id": team_id, "event_id": phase["id"], "event": phase["name"],
            "participant": name, "source": phase["source"], "players": players,
        }
        entry = {"team_id": team_id, "snapshot_id": snapshot_id}
        if (team_id, snapshot_id) in existing_entries:
            continue
        if season == 2026 and team_id in legacy_entries:
            route["teams"][legacy_entries[team_id]] = entry
        else:
            route["teams"].append(entry)
    if len(route["teams"]) >= 100:
        raise ValueError(f"{route_id}: a rota precisa de menos de 100 desafios")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=RESEARCH)
    parser.add_argument("--seed-dir", type=Path, default=SEED)
    args = parser.parse_args()
    research = read(args.input)
    season = research["season"]
    names = ("teams", "pros", "career_rosters", "career_manifest")
    original = {name: read(args.seed_dir / f"{name}.json") for name in names}
    teams, pros = ({row["id"]: row for row in original[name]} for name in names[:2])
    roster_file = original["career_rosters"]
    rosters = {s["id"]: s for s in roster_file["snapshots"]}
    manifest = original["career_manifest"]
    finals = manifest.setdefault("finals", [])
    routes = {route["id"]: route for route in [*manifest["tracks"], *finals]}
    for index, route in enumerate(routes.values()):
        route.setdefault("stage_group", index)
        route.setdefault("season", 2026)
    for phase in research["phases"]:
        participants = phase["teams"]
        if (len({row[0] for row in participants}) != phase["expected"]
                or len(participants) != phase["expected"]
                or any(len(names) != 5 or len({name_key(n) for n in names}) != 5 for _, _, names in participants)):
            raise ValueError(f"Participação ou roster incompleto em {phase['id']}")
        add_phase(phase, season, teams, pros, rosters, routes)
        if routes[phase["route"]] not in manifest["tracks"] and routes[phase["route"]] not in finals:
            finals.append(routes[phase["route"]])
    roster_file["snapshots"] = list(rosters.values())
    manifest["scope_note"] = ("Base histórica e temporadas identificadas por grupo estável de desafios. "
                              "A curva dos confrontos de 2026 fica no arquivo de balanceamento da Carreira.")
    for name, result in zip(names, (list(teams.values()), list(pros.values()), roster_file, manifest)):
        (args.seed_dir / f"{name}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Temporada {research['season']}: {len(teams)} cartas de time, {len(pros)} de pros e {len(rosters)} rosters.")


if __name__ == "__main__":
    main()
