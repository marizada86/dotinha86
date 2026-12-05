"""Validação estrutural da Carreira e dos confrontos calibrados."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(name: str):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def main() -> None:
    sys.path.insert(0, str(ROOT / "engine"))
    from dota86.catalog import load_catalog
    from dota86 import pve

    manifest = read("data/seed/career_manifest.json")
    research = read("data/research/circuitos/career_2026_phases.json")
    rosters = read("data/seed/career_rosters.json")
    teams = {team["id"] for team in read("data/seed/teams.json")}
    pros = {pro["id"] for pro in read("data/seed/pros.json")}
    phases = manifest["pro_net"]["phases"]
    assert [phase["count"] for phase in phases] == [10, 10, 10, 10]
    assert sum(phase["count"] for phase in phases) == 40
    assert [phase["id"] for phase in phases] == [
        "random_no_items", "heroes_in_roles", "pros_in_positions", "build"
    ]
    assert [phase["items"] for phase in phases] == [False, False, False, True]
    assert [phase["hero_roles"] for phase in phases] == [False, True, True, True]
    assert [phase["pro_positions"] for phase in phases] == [False, False, True, True]
    assert len({track["id"] for track in manifest["tracks"]}) == 6
    catalog = load_catalog()
    legacy_seeds = pve.load_bot_seeds()
    assert set(legacy_seeds) == set(range(1, pve.STAGE_COUNT + 1))
    assert all(pve.stage_bot(catalog, stage).team_id for stage in range(1, 6))
    for stage_number in range(1, 41):
        bot = pve.career_pronet_bot(catalog, stage_number)
        catalog.validate_lineup(bot)
        phase = phases[(stage_number - 1) // 10]
        assert bot.team_id is None
        assert len({catalog.pro(slot.pro_id).team for slot in bot.slots}) == 5
        assert all(bool(slot.starting) == (stage_number >= 31)
                   and bool(slot.mid_items) == (stage_number >= 34)
                   and bool(slot.items) == (stage_number >= 37) for slot in bot.slots)
        if phase["hero_roles"]:
            assert all(slot.position in catalog.heroes[slot.hero_id].positions for slot in bot.slots)
        if phase["pro_positions"]:
            assert all(catalog.pro(slot.pro_id).position == slot.position for slot in bot.slots)

    snapshots = {}
    for snapshot in rosters["snapshots"]:
        players = {int(row["position"]): row["pro_id"] for row in snapshot["players"]
                   if row.get("position") is not None and row.get("pro_id")}
        snapshots.setdefault(snapshot["team_id"], []).append((snapshot["id"], players))

    balance = pve.career_balance()["stages"]
    track_team_count = 0
    strengths = {}
    covered = {}
    routes = manifest["tracks"] + manifest.get("finals", [])
    assert {route["id"] for route in manifest["tracks"]} == {"WEU", "EEU", "CN", "SEA", "SA", "NA"}
    assert len({route["id"] for route in routes}) == len(routes)
    groups = pve.career_routes(manifest)
    assert len(groups) == len(routes)
    for group, track in groups.items():
        assert 0 < len(track["teams"]) < 100
        assert 0 <= group <= 216
        strengths[track["id"]] = []
        for local, entry in enumerate(track["teams"], 1):
            team_id = entry if isinstance(entry, str) else entry["team_id"]
            assert team_id in teams, f"time não existe: {team_id}"
            valid = [item for item in snapshots.get(team_id, [])
                     if set(item[1]) == {1, 2, 3, 4, 5} and all(pro_id in pros for pro_id in item[1].values())]
            preferred = (entry.get("snapshot_id") if isinstance(entry, dict) else None) or track.get("snapshots", {}).get(team_id)
            if preferred:
                valid = [item for item in valid if item[0] == preferred]
            assert valid, f"time sem roster posicional completo: {team_id}"
            number = pve.career_stage_number(group, local)
            assert (balance[str(number)]["team_id"], balance[str(number)]["snapshot_id"]) == (team_id, preferred)
            bot = pve.career_route_bot(catalog, team_id, number, preferred)
            catalog.validate_lineup(bot)
            assert bot.team_id == team_id
            assert all(catalog.pro(slot.pro_id).position == slot.position for slot in bot.slots)
            strength = round(pve.effective_power(catalog, bot), 1)
            assert strength == balance[str(number)]["power"]
            if strengths[track["id"]]:
                assert strength > strengths[track["id"]][-1]
            strengths[track["id"]].append(strength)
            snapshot = pve.career_team_snapshot(team_id, preferred)
            if snapshot.get("event_id"):
                phase = covered.setdefault(snapshot["event_id"], {})
                assert team_id not in phase, f"time repetido na fase {snapshot['event_id']}: {team_id}"
                phase[team_id] = (track["id"], snapshot["participant"], [player["name"] for player in snapshot["players"]])
            track_team_count += 1
    for phase in research["phases"]:
        assert covered[phase["id"]] == {team_id: (phase["route"], name, names) for team_id, name, names in phase["teams"]}
        assert len(covered[phase["id"]]) == phase["expected"]
    assert min(strengths["WEU"][-1], strengths["EEU"][-1]) > max(strengths[r][-1] for r in ("CN", "SEA", "SA", "NA"))
    print(json.dumps({"pro_net_challenges": 40, "phases": len(phases), "tracks": len(manifest["tracks"]),
                      "competition_coverage": {phase: len(teams) for phase, teams in covered.items()},
                      "opponents_in_routes": track_team_count, "rosters_validated": track_team_count,
                      "bots_validated": 40 + track_team_count + 5,
                      "ranges": {route: [powers[0], powers[-1]] for route, powers in strengths.items()}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
