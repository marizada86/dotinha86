"""Expansão do catálogo para o beta (PLAN-DOTA86-006 r2, aprovado em 2026-11-30).

Acrescenta 20 heróis, 12 itens completos, 6 times e 30 pros ao seed e corrige 4 atributos para o patch.
Idempotente: rodar de novo não duplica nada (só reescreve as entradas que ele mesmo define).

    python -B tools/catalog_beta.py              # mostra o que mudaria
    python -B tools/catalog_beta.py --apply      # grava data/seed/*.json

Fontes: decisões do plano (listas abaixo) + dados públicos do OpenDota já baixados por
tools/opendota_import.py (data/raw/opendota/<data>/): atributo dos heróis, forma da curva (perfil), custos dos
itens e pools assinatura (heróis mais jogados no TI de cada time histórico e nos últimos 365 dias dos atuais).
Depois de aplicar: tools/calibrate.py, simulate.py, economy_sim.py e pve_sim.py --calibrate (rodada única).
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
RAW = ROOT / "data" / "raw" / "opendota" / "2026-11-30"
ATTR = {"str": "str", "agi": "agi", "int": "int", "all": "uni"}

# --- heróis: (id, posições, exceção de perfil) — PLAN-006 §9.3 -------------------------------
HEROES = [
    ("kez", [1], None), ("gyrocopter", [1, 2], None), ("terrorblade", [1], None), ("lone_druid", [1, 3], "push"),
    ("pangolier", [2, 3], None), ("lina", [2, 4], None), ("windranger", [2, 4], None), ("tiny", [2, 4], None),
    ("doom", [3], None), ("largo", [3, 4], None), ("primal_beast", [3, 2], None), ("sand_king", [3, 2], None),
    ("hoodwink", [4, 5], None), ("bounty_hunter", [4], None), ("snapfire", [4, 5], None), ("dark_willow", [4, 5], None),
    ("winter_wyvern", [5, 4], None), ("enchantress", [5, 4], None), ("chen", [5, 4], "push"), ("io", [5, 4], None),
]
COMPLEX = {"kez", "chen", "io"}            # requisito Épica, como Invoker/Storm/Tinker no seed
PUSH = {"early": 4, "mid": 4, "late": 3, "push": 8}
FARM = {1: 1.15, 2: 1.1, 3: 0.95, 4: 0.9, 5: 0.85}
ATTR_FIX = {"clockwerk": "str", "dark_seer": "int", "mirana": "agi", "nature_s_prophet": "uni"}   # patch atual

# --- itens: (id, categoria, atributos na escala do Dota86, push, passiva) — PLAN-006 §4 ------------
ITEMS = [
    ("echo_sabre", "str", {"str": 6, "agi": 0, "int": 2}, 0, None),
    ("spirit_vessel", "universal", {"str": 3, "agi": 3, "int": 3}, 1, None),
    ("lotus_orb", "universal", {"str": 4, "agi": 4, "int": 4}, 0, None),
    ("nullifier", "agi", {"str": 1, "agi": 10, "int": 0}, 0, None),
    ("hurricane_pike", "agi", {"str": 2, "agi": 11, "int": 2}, 0, None),
    ("sange_and_yasha", "str", {"str": 6, "agi": 6, "int": 0}, 0, None),
    ("kaya_and_sange", "int", {"str": 6, "agi": 0, "int": 6}, 0, None),
    ("ethereal_blade", "agi", {"str": 0, "agi": 7, "int": 7}, 0, None),
    ("silver_edge", "agi", {"str": 6, "agi": 9, "int": 0}, 0, {"type": "phase_flat", "phase": "mid", "value": 2}),
    ("bloodthorn", "int", {"str": 0, "agi": 2, "int": 15}, 0, None),
    ("overwhelming_blink", "str", {"str": 16, "agi": 0, "int": 0}, 0, {"type": "phase_flat", "phase": "early", "value": 2}),
    ("arcane_blink", "int", {"str": 0, "agi": 0, "int": 16}, 0, {"type": "phase_flat", "phase": "early", "value": 2}),
]

# --- times e pros — PLAN-006 §9.2 (posições propostas; o dono confirma) ------------------------
HISTORIC = {   # time_id: (nome, edição, tática assinatura, liga do TI, [(pro, posição, conta OpenDota ou nome no TI)])
    "ig_ti2": ("Invictus Gaming", "TI2 2012", "balanced", 65001,
               [("Zhou", 1, 90137663), ("Ferrari_430", 2, 88585077), ("YYF", 3, 90045009),
                ("ChuaN", 4, 82327674), ("Faith", 5, 88553213)]),
    "alliance_ti3": ("Alliance", "TI3 2013", "early_push", 65006,
                     [("Loda", 1, 101495620), ("s4", 2, "s4"), ("AdmiralBulldog", 3, 76482434),
                      ("Akke", 4, "Akke"), ("EGM", 5, 3916428)]),
    "eg_ti5": ("Evil Geniuses", "TI5 2015", "gank_mid", 2733,
               [("Fear", 1, 87177591), ("SumaiL", 2, "SumaiL-"), ("UNiVeRsE", 3, 87276347),
                ("Aui_2000", 4, "Aui_2000"), ("ppd", 5, 86727555)]),
}
CURRENT = {    # time_id: (nome, edição, tática, nome do time no OpenDota, [(pro, posição, nome no OpenDota)])
    "spirit_2026": ("Team Spirit", "Atual 2026", "farm_late", "Team Spirit",
                    [("Yatoro", 1, "Yatoro"), ("Larl", 2, "Larl"), ("Batyuk", 3, "Batyuk"),
                     ("rue", 4, "rue"), ("not_me", 5, "not_me")]),
    "yandex_2026": ("Team Yandex", "Atual 2026", "balanced", "Team Yandex",
                    [("watson", 1, "watson"), ("CHIRA_JUNIOR", 2, "CHIRA_JUNIOR"), ("DM", 3, "DM"),
                     ("Saksa", 4, "Saksa"), ("Maladych", 5, "Maladych")]),
    "aurora_2026": ("Aurora Gaming", "Atual 2026", "gank_mid", "Aurora Gaming",
                    [("skiter", 1, "skiter"), ("Mikoto", 2, "Mikoto"), ("Ws`", 3, "Ws`"),
                     ("Mira", 4, "Mira"), ("kaori", 5, "kaori")]),
}


def slug(name: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_").replace("__", "_")


def load(name):
    return json.loads((SEED / f"{name}.json").read_text(encoding="utf-8"))


def rarity_by_cost(cost: int) -> str:
    return "common" if cost < 3000 else "rare" if cost < 4500 else "epic" if cost < 5500 else "legendary"


def raw(path):
    return json.loads((RAW / path).read_text(encoding="utf-8"))


def build():
    heroes, items, pros, teams = load("heroes"), load("items"), load("pros"), load("teams")
    od_heroes = {slug(h["localized_name"]): h for h in raw("heroes.json")}
    od_id_to_slug = {h["id"]: slug(h["localized_name"]) for h in raw("heroes.json")}
    od_items = {slug(v["dname"]): v for v in raw("items.json").values() if isinstance(v, dict) and v.get("dname")}

    # moldes de curva: média do seed por (perfil, posição principal)
    tmpl = defaultdict(list)
    for h in heroes:
        tmpl[(h["profile"], h["positions"][0])].append(h["base"])

    def template(profile, pos):
        for d in (0, 1, -1, 2, -2):
            rows = tmpl.get((profile, pos + d))
            if rows:
                return {ph: round(statistics.mean(r[ph] for r in rows), 1) for ph in ("early", "mid", "late")}
        raise KeyError(profile)

    def winrates(hid):
        rows = raw(f"durations/{od_heroes[hid]['id']}.json")
        out = {}
        for ph, (lo, hi) in {"early": (0, 1500), "late": (2400, 10 ** 9)}.items():
            g = sum(r["games_played"] for r in rows if lo <= r["duration_bin"] < hi)
            out[ph] = sum(r["wins"] for r in rows if lo <= r["duration_bin"] < hi) / g
        return out

    new_heroes = []
    for hid, positions, override in HEROES:
        od = od_heroes[hid]
        w = winrates(hid)
        lateness = w["late"] - w["early"]
        profile = override or ("late" if lateness >= 0.05 else "early" if lateness <= -0.05 else "mid")
        pos = positions[0]
        new_heroes.append({
            "id": hid, "name": od["localized_name"], "attr": ATTR[od["primary_attr"]], "positions": positions,
            "profile": profile, "base": template(profile, pos), "push": PUSH[profile],
            "farm": 1.25 if (pos == 1 and profile == "late") else FARM[pos],
            "required_rarity": "epic" if (profile == "late" or hid in COMPLEX) else "rare"})
    by_id = {h["id"]: h for h in heroes}
    for h in heroes:
        if h["id"] in ATTR_FIX:
            h["attr"] = ATTR_FIX[h["id"]]
    for h in new_heroes:
        by_id[h["id"]] = h
    heroes = list(by_id.values())
    catalog_heroes = set(by_id)

    by_item = {i["id"]: i for i in items}
    for iid, cat, attrs, push, passive in ITEMS:
        cost = int(od_items[iid]["cost"])
        entry = {"id": iid, "name": od_items[iid]["dname"], "category": cat, "cost": cost, "attrs": attrs, "push": push,
                 "tier": "complete", "required_rarity": rarity_by_cost(cost)}
        if passive:
            entry["passive"] = passive
        by_item[iid] = entry
    items = list(by_item.values())

    def pool(hero_rows, pos):
        """3 heróis mais jogados que existem no catálogo, preferindo os aptos à posição."""
        ranked = [od_id_to_slug[int(r["hero_id"])] for r in hero_rows]
        ranked = [h for h in dict.fromkeys(ranked) if h in catalog_heroes]
        apt = [h for h in ranked if pos in by_id[h]["positions"]]
        rest = [h for h in ranked if h not in apt]
        return (apt + rest)[:3]

    by_team = {t["id"]: t for t in teams}
    by_pro = {p["id"]: p for p in pros}
    for tid, (name, edition, tactic, league, roster) in HISTORIC.items():
        by_team[tid] = {"id": tid, "name": name, "edition": edition, "signature_tactic": tactic, "required_rarity": "epic"}
        rows = raw(f"ti/league_{league}.json")["rows"]
        for pro, pos, key in roster:
            mine = [r for r in rows if (r["account_id"] == key if isinstance(key, int) else r.get("player") == key)]
            mine.sort(key=lambda r: -r["games"])
            pid = f"{slug(pro)}_{tid}"
            by_pro[pid] = {"id": pid, "name": pro, "team": tid, "position": pos, "signature_pool": pool(mine, pos),
                           "edition": "historic", "required_rarity": "epic"}
    od_teams = raw("teams/teams.json")
    for tid, (name, edition, tactic, od_name, roster) in CURRENT.items():
        by_team[tid] = {"id": tid, "name": name, "edition": edition, "signature_tactic": tactic, "required_rarity": "rare"}
        t = next(x for x in od_teams if x["name"] == od_name)
        members = raw(f"teams/players_{t['team_id']}.json")
        for pro, pos, key in roster:
            m = next(m for m in members if m.get("is_current_team_member") and (m.get("name") or "").rstrip("`").endswith(key.rstrip("`")))
            f = RAW / "teams" / f"heroes_{m['account_id']}.json"
            rows = sorted(json.loads(f.read_text(encoding="utf-8")) if f.exists() else [], key=lambda r: -r["games"])
            pid = f"{slug(pro)}_{tid}"
            by_pro[pid] = {"id": pid, "name": pro, "team": tid, "position": pos, "signature_pool": pool(rows, pos),
                           "edition": "current", "required_rarity": "rare"}
    return heroes, items, list(by_pro.values()), list(by_team.values()), new_heroes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    heroes, items, pros, teams, new_heroes = build()
    print(f"heróis {len(heroes)} · itens {len(items)} ({sum(i['tier'] == 'complete' for i in items)} completos) · "
          f"pros {len(pros)} · times {len(teams)}")
    for h in new_heroes:
        print(f"  {h['id']:16s} {h['attr']:3s} {h['positions']} {h['profile']:5s} {h['base']} push {h['push']} {h['required_rarity']}")
    for p in pros[-30:]:
        print(f"  {p['team']:13s} pos{p['position']} {p['name']:15s} {p['signature_pool']}")
    if a.apply:
        for name, data in (("heroes", heroes), ("items", items), ("pros", pros), ("teams", teams)):
            (SEED / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("gravado em data/seed/")


if __name__ == "__main__":
    main()
