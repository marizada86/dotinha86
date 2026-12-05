"""Generate event-scoped career roster cards from the reviewed B-001 evidence."""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / ".atena/evidence/CARREIRA-B001-TIMES-TABELA.md"
SEED = ROOT / "data/seed"
CAREER_ROSTERS = SEED / "career_rosters.json"
PROS = SEED / "pros.json"
TEAMS = SEED / "teams.json"

SOURCES = {
    "navi_ti1": "https://www.gosugamers.net/dota2/features/69297-navi-the-international-1-champions-where-are-they-now",
    "liquid_ti7": "https://liquipedia.net/dota2/The_International/2017",
    "og_ti8": "https://liquipedia.net/dota2/The_International/2018/Europe",
    "spirit_ti10": "https://liquipedia.net/dota2/The_International/2021/Eastern_Europe",
    "tundra_ti11": "https://liquipedia.net/dota2/Tundra_Esports",
    "liquid_ti13": "https://teamliquid.com/articles/team-liquids-ti13-win-by-the-numbers",
    "ig_ti2": "https://liquipedia.net/dota2/The_International/2012/Rosters",
    "alliance_ti3": "https://liquipedia.net/dota2/The_International/2013",
    "eg_ti5": "https://liquipedia.net/dota2/The_International/2015",
    "ti26_invite": "https://store.steampowered.com/news/posts/?appgroupname=Valve&appids=570&feed=steam_community_announcements",
    "ti26_main": "https://liquipedia.net/dota2/The_International/2026",
    "ti26_eu": "https://liquipedia.net/dota2/The_International/2026/Europe",
    "ti26_cn": "https://dotesports.com/dota-2/news/ti-2026-china-qualifier-schedule-results",
    "ti26_sa": "https://dotesports.com/dota-2/news/ti-2026-south-america-qualifier-schedule-results",
    "ti26_na": "https://liquipedia.net/dota2/The_International/2026/North_America",
    "ti26_sea": "https://liquipedia.net/dota2/The_International/2026/South_East_Asia",
    "ti26_sa_oq1": "https://liquipedia.net/dota2/The_International/2026/South_America/Open_Qualifier_1",
    "ti26_sa_oq2": "https://liquipedia.net/dota2/The_International/2026/South_America/Open_Qualifier_2",
}

# Correct a confirmed spelling error in the research table: 1w's TI roster lists Whitemon.
NAME_CORRECTIONS = {("1win_2026", "Whiteman"): "Whitemon"}


def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", value).strip("_")


def norm(value: str) -> str:
    return slug(value)


def source_for(team_id: str, event_label: str, branch_label: str = "") -> str:
    branch = (branch_label or event_label).casefold()
    if team_id == "rebeldes_2026":
        return SOURCES["ti26_sa_oq1"]
    if team_id == "team_dk_2026":
        return SOURCES["ti26_sa_oq2"]
    if "main event" in branch:
        return SOURCES["ti26_main"]
    if team_id in {"spirit_2026", "parivision_2026", "nigma_2026", "l1_2026"} and ("qual" in branch or "qualific" in branch):
        return SOURCES["ti26_eu"]
    if "convite direto" in branch:
        return SOURCES["ti26_invite"]
    if "europeia" in branch:
        return SOURCES["ti26_eu"]
    if team_id in {"resilience_2026", "vici_2026"}:
        return SOURCES["ti26_cn"]
    if team_id == "gamerlegion_2026":
        return SOURCES["ti26_na"]
    if team_id == "og_2026":
        return SOURCES["ti26_sea"]
    if team_id.endswith("_2026"):
        return SOURCES["ti26_sa"]
    return SOURCES[team_id]


def event_suffix(team_id: str, label: str) -> str:
    low = label.casefold()
    if team_id == "navi_ti1":
        return "ti2011"
    if team_id == "ig_ti2":
        return "ti2012"
    if team_id == "alliance_ti3":
        return "ti2013"
    if team_id == "eg_ti5":
        return "ti2015"
    if team_id == "liquid_ti7":
        return "ti2017"
    if team_id == "og_ti8":
        return "ti2018"
    if team_id == "spirit_ti10":
        return "ti2021"
    if team_id == "tundra_ti11":
        return "ti2022"
    if team_id == "liquid_ti13":
        return "ti2024"
    if "qualifier" in low or "qualific" in low or team_id in {"lgd_2026", "l1_2026"} and low == "qualifier":
        if team_id in {"spirit_2026", "parivision_2026", "nigma_2026", "l1_2026"}:
            return "ti2026_eu_qualifier"
        if team_id in {"resilience_2026", "vici_2026"}:
            return "ti2026_cn_qualifier"
        if team_id == "gamerlegion_2026":
            return "ti2026_na_qualifier"
        if team_id == "og_2026":
            return "ti2026_sea_qualifier"
        if "europeia" in low:
            return "ti2026_eu_qualifier"
        if "china" in low:
            return "ti2026_cn_qualifier"
        if "na" in low:
            return "ti2026_na_qualifier"
        if "sea" in low:
            return "ti2026_sea_qualifier"
        return "ti2026_sa_qualifier"
    if "main event" in low:
        return "ti2026_main"
    if "oq1" in low:
        return "ti2026_sa_oq1"
    if "oq2" in low:
        return "ti2026_sa_oq2"
    if "convite direto" in low:
        return "ti2026_invite"
    return "ti2026_event"


def split_snapshots(team_id: str, event_label: str, roster_cell: str) -> list[tuple[str, str, str]]:
    # The two documented roster changes get separate snapshots; Rebeldes' late roster
    # is kept in research only until its event-specific participation is verified.
    if team_id in {"lgd_2026", "l1_2026"}:
        matches = list(re.finditer(r"(?i)(qualifier|main event):", roster_cell))
        out = []
        for i, match in enumerate(matches):
            end = matches[i + 1].start() if i + 1 < len(matches) else len(roster_cell)
            out.append((match.group(1), event_label, roster_cell[match.end():end].strip(" .;")))
        return out
    if team_id == "rebeldes_2026":
        match = re.search(r"(?i)OQ1:\s*(.*?)(?:\.\s*Roster tardio:|$)", roster_cell)
        return [("OQ1", event_label, match.group(1).strip(" .;") if match else roster_cell)]
    return [(event_label, event_label, roster_cell)]


def parse_players(roster: str) -> list[dict]:
    players = []
    for part in roster.split(";"):
        part = part.strip().strip(".")
        if not part:
            continue
        match = re.fullmatch(r"(.+?)\s*\((\d)\)", part)
        if match:
            players.append({"name": match.group(1).strip(), "position": int(match.group(2))})
        else:
            players.append({"name": part, "position": None})
    return players


def parse_evidence() -> list[dict]:
    records = []
    in_table = False
    for line in EVIDENCE.read_text(encoding="utf-8").splitlines():
        if line.startswith("| ID/carta | Evento"):
            in_table = True
            continue
        if in_table and not line.startswith("|"):
            break
        if not in_table or line.startswith("|---"):
            continue
        fields = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(fields) != 4:
            continue
        id_match = re.search(r"`([^`]+)`", fields[0])
        if not id_match:
            continue
        team_id = id_match.group(1)
        event_label, roster_cell = fields[1], fields[2]
        for label, _, roster in split_snapshots(team_id, event_label, roster_cell):
            suffix = event_suffix(team_id, label if label != event_label else event_label)
            players = parse_players(roster)
            for player in players:
                player["name"] = NAME_CORRECTIONS.get((team_id, player["name"]), player["name"])
            records.append({
                "id": f"{team_id}_{suffix}",
                "team_id": team_id,
                "event": f"{event_label} — {label}" if label.casefold() in {"qualifier", "main event", "oq1"} else event_label,
                "source": source_for(team_id, event_label, label),
                "players": players,
            })
    return records


def main() -> None:
    teams = json.loads(TEAMS.read_text(encoding="utf-8"))
    pros = json.loads(PROS.read_text(encoding="utf-8"))
    team_by_id = {team["id"]: team for team in teams}
    exact_matches: dict[str, list[dict]] = {}
    for pro in pros:
        exact_matches.setdefault(norm(pro["name"]), []).append(pro)

    snapshots = parse_evidence()
    additions = []
    existing_ids = {pro["id"] for pro in pros}
    for snapshot in snapshots:
        team = team_by_id[snapshot["team_id"]]
        for player in snapshot["players"]:
            position = player["position"]
            player_id = None
            if position is not None:
                player_id = f"snapshot_{snapshot['team_id']}_{slug(player['name'])}_{slug(snapshot['id'])}"
                candidates = exact_matches.get(norm(player["name"]), [])
                source = next((x for x in candidates if x["team"] == snapshot["team_id"]),
                              candidates[0] if len(candidates) == 1 else None)
                row = {
                    "id": player_id,
                    "name": player["name"],
                    "team": snapshot["team_id"],
                    "position": position,
                    "signature_pool": list(source.get("signature_pool", [])) if source else [],
                    "edition": "historic" if not snapshot["team_id"].endswith("_2026") else "current",
                    "required_rarity": team["required_rarity"],
                    "circulation": team.get("circulation", "beta"),
                    "position_source": "curado",
                }
                if source and source.get("art_key"):
                    row["art_key"] = source["art_key"]
                if source and source.get("photo"):
                    row["photo"] = source["photo"]
                    if "photo_focus" in source:
                        row["photo_focus"] = source["photo_focus"]
                if player_id not in existing_ids:
                    additions.append(row)
                    existing_ids.add(player_id)
            player["pro_id"] = player_id
        snapshot["players"] = snapshot["players"]

    bots = {
        "rebeldes_2026": "rebeldes_2026_ti2026_sa_oq1",
        "team_dk_2026": "team_dk_2026_ti2026_sa_oq2",
        "rising_rage_2026": "rising_rage_2026_ti2026_sa_qualifier",
        "lindorfitos_2026": "lindorfitos_2026_ti2026_sa_qualifier",
        "red_hot_chilli_pibble_2026": "red_hot_chilli_pibble_2026_ti2026_sa_qualifier",
        "x5gaming_2026": "x5gaming_2026_ti2026_sa_qualifier",
        "hokori_2026": "hokori_2026_ti2026_sa_qualifier",
        "estar_backs_2026": "estar_backs_2026_ti2026_sa_qualifier",
        "amaru_2026": "amaru_2026_ti2026_sa_qualifier",
        "playtime_2026": "playtime_2026_ti2026_sa_qualifier",
        "resilience_2026": "resilience_2026_ti2026_cn_qualifier",
        "vici_2026": "vici_2026_ti2026_cn_qualifier",
        "gamerlegion_2026": "gamerlegion_2026_ti2026_na_qualifier",
        "aurora_2026": "aurora_2026_ti2026_invite",
        "lgd_2026": "lgd_2026_ti2026_main",
        "liquid_2026": "liquid_2026_ti2026_invite",
        "betboom_2026": "betboom_2026_ti2026_invite",
        "yandex_2026": "yandex_2026_ti2026_invite",
        "parivision_2026": "parivision_2026_ti2026_eu_qualifier",
        "spirit_2026": "spirit_2026_ti2026_eu_qualifier",
    }
    doc = {
        "version": 1,
        "source_evidence": ".atena/evidence/CARREIRA-B001-TIMES-TABELA.md",
        "coverage_note": "Snapshots iniciais dos 35 times recomendados, não inventário anual completo.",
        "bot_snapshots": bots,
        "snapshots": snapshots,
    }
    CAREER_ROSTERS.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    raw_pros = PROS.read_bytes() if PROS.exists() else b""
    newline = "\r\n" if b"\r\n" in raw_pros else "\n"
    rendered = json.dumps(pros + additions, ensure_ascii=False, indent=2).replace("\n", newline) + newline
    PROS.write_bytes(rendered.encode("utf-8"))
    print(f"snapshots={len(snapshots)} new_pro_cards={len(additions)} rostered_players={sum(len(s['players']) for s in snapshots)}")


if __name__ == "__main__":
    main()
