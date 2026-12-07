"""Validação estrutural da Carreira: Pro Net por região e as fases por time até o TI."""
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
    catalog = load_catalog()
    regions = manifest["pro_net"]["regions"]
    assert set(regions) == {"WEU", "EEU", "CN", "SEA", "SA", "NA"}
    assert len([team for listed in regions.values() for team in listed]) == len(
        {team for listed in regions.values() for team in listed}), "time em duas regiões"
    for region, stage_number in ((r, n) for r in regions for n in range(1, 41)):
        bot = pve.career_pronet_bot(catalog, stage_number, region)
        catalog.validate_lineup(bot)
        assert {catalog.pro(slot.pro_id).team for slot in bot.slots} <= set(regions[region])
        phase = phases[(stage_number - 1) // 10]
        assert bot.team_id is None
        assert len({catalog.pro(slot.pro_id).team for slot in bot.slots}) >= min(5, len(regions[region])) - 1
        assert len({catalog.pro(slot.pro_id).name.lower() for slot in bot.slots}) == 5
        build = max(0, stage_number - 30)                      # um item completo a mais por etapa
        assert sum(len(slot.mid_items) + len(slot.items) for slot in bot.slots) == build
        assert sum(bool(slot.starting) for slot in bot.slots) == min(5, build)
        assert {slot.pro_level for slot in bot.slots} == {pve.career_pronet_level(stage_number)}
        if phase["hero_roles"]:
            assert all(slot.position in catalog.heroes[slot.hero_id].positions for slot in bot.slots)
        if phase["pro_positions"]:
            assert all(catalog.pro(slot.pro_id).position == slot.position for slot in bot.slots)

    routes = {route["id"]: route for route in manifest["routes"]}
    qualifiers = ("EU", "CN", "SEA", "SA", "NA")
    assert set(routes) == ({f"REG_{r}" for r in regions} | {f"OPEN_{r}" for r in qualifiers}
                           | {f"CLOSED_{r}" for r in qualifiers} | {"ROAD", "TI"})
    assert len(pve.career_routes(manifest)) == len(routes), "stage_group repetido"
    bots = 0
    strengths = {}
    for group, route in pve.career_routes(manifest).items():
        listed = [entry["team_id"] for entry in route["teams"]]
        assert listed and len(set(listed)) == len(listed), route["id"]
        assert set(listed) <= teams
        assert set(route.get("requires_any", [])) <= set(routes)
        previous = None
        for local, entry in enumerate(route["teams"], 1):
            number = pve.career_stage_number(group, local)
            bot = pve.career_route_bot(catalog, entry["team_id"], number, entry["snapshot_id"])
            catalog.validate_lineup(bot)
            assert bot.team_id == entry["team_id"]
            assert all(catalog.pro(slot.pro_id).position == slot.position for slot in bot.slots)
            assert all(slot.pro_id in pros for slot in bot.slots)
            level = {slot.pro_level for slot in bot.slots}
            items = sum(len(slot.items) for slot in bot.slots)
            assert level == {20} or route["phase"] == "regional"
            if previous:                                        # nível e itens nunca diminuem dentro da fase
                assert min(level) >= previous[0] and items >= previous[1], (route["id"], local)
            previous = (min(level), items)
            strengths.setdefault(route["id"], []).append(round(pve.effective_power(catalog, bot), 1))
            bots += 1
    # os campos de 2026 conferem com a pesquisa: fechadas por região, e Road to TI + TI somados
    fields = {phase["id"]: {team_id for team_id, _, _ in phase["teams"]} for phase in research["phases"]}
    listed = lambda *ids: {entry["team_id"] for i in ids for entry in routes[i]["teams"]}
    for region in qualifiers:
        assert listed(f"CLOSED_{region}") == fields[f"ti26_{region.lower()}_rq"], region
    assert listed("ROAD", "TI") == fields["ti26_tournament"] and not listed("ROAD") & listed("TI")
    assert routes["TI"]["teams"][-1]["team_id"] == "spirit_2026"
    print(json.dumps({"pro_net_challenges": 40, "regions": len(regions), "routes": len(routes), "route_bots": bots,
                      "power": {route: [values[0], values[-1]] for route, values in strengths.items()}},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
