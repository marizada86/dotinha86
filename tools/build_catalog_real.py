"""Acrescenta os times e pro-players reais ao catálogo a partir da pesquisa (PLAN-DOTA86-025 R3b).

Uso:
    python -B tools/build_catalog_real.py             # mostra o que entraria (não grava)
    python -B tools/build_catalog_real.py --write     # acrescenta a data/seed/teams.json e pros.json

Fonte: data/research/circuitos/ti2026.json. Idempotente: o que já existe no seed (mesmo id) é PULADO, nunca sobrescrito,
porque o dono pode ter editado à mão; times marcados com `existing` só são comparados e listados. Posição = a mais jogada
(empate é erro: resolver na curadoria). Heróis assinatura = os 3 mais jogados que existem no catálogo; se faltar, completa
com heróis da posição, de forma estável (hash do id). Sem foto (monograma) e sem cores: ficam para a R3c.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
RESEARCH = ROOT / "data" / "research" / "circuitos" / "ti2026.json"
POS = {"S": 1, "M": 2, "O": 3, "So": 4, "H": 5}
EDITION_TEAM = "Atual 2026"
RARITY = "rare"          # igual aos três times de 2026 já existentes; a faixa por colocação fica para a ECON-r14


def slug(nick: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", nick.lower()).strip("_")
    return s or "x"


def read(name: str):
    raw = (SEED / f"{name}.json").read_bytes().decode("utf-8")
    return json.loads(raw), "\r\n" in raw, raw.endswith("\n")


def dump(name: str, data, crlf: bool, nl: bool) -> None:
    out = json.dumps(data, ensure_ascii=False, indent=1) + ("\n" if nl else "")
    (SEED / f"{name}.json").write_bytes((out.replace("\n", "\r\n") if crlf else out).encode("utf-8"))


def parse_roles(s: str) -> dict[int, int]:
    return {POS[k]: int(n) for k, n in re.findall(r"(So|S|M|O|H)(\d+)", s)}


def parse_heroes(s: str) -> list[tuple[str, int]]:
    return [(m.group(1), int(m.group(2))) for part in s.split(",") if (m := re.fullmatch(r"(.+?)(\d+)", part.strip()))]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    res = json.loads(RESEARCH.read_text(encoding="utf-8"))
    teams, t_crlf, t_nl = read("teams")
    pros, p_crlf, p_nl = read("pros")
    heroes = json.loads((SEED / "heroes.json").read_text(encoding="utf-8"))
    by_name = {h["name"]: h for h in heroes}
    team_ids = {t["id"] for t in teams}
    pro_ids = {p["id"] for p in pros}
    new_teams, new_pros, notes = [], [], []
    for rdy, meta in res["teams_meta"].items():
        rows = res["players"][rdy]
        if meta.get("existing"):
            have = {p["name"].lower().replace("_", " ") for p in pros if p["team"] == meta["existing"]}
            now = {r[0].lower() for r in rows}
            notes.append(f"{meta['name']}: já existe ({meta['existing']}); sai do elenco do TI {sorted(have - now)}, entra {sorted(now - have)}")
            continue
        tid = f"{meta['id']}_2026"
        taken, team_pros = {}, []
        for nick, games, roles, picks in rows:
            r = parse_roles(roles)
            top = max(r.values())
            best = [p for p, n in r.items() if n == top]
            if len(best) != 1:
                raise SystemExit(f"{meta['name']}/{nick}: empate de posição {r}; resolver na curadoria")
            pos = best[0]
            if pos in taken:
                raise SystemExit(f"{meta['name']}: {nick} e {taken[pos]} na posição {pos}; resolver na curadoria")
            taken[pos] = nick
            pid = f"{slug(nick)}_{tid}"
            pool = [h for h, _ in parse_heroes(picks) if h in by_name][:3]
            if len(pool) < 3:
                cand = sorted((h for h in heroes if pos in h["positions"] and h["name"] not in pool),
                              key=lambda h: hashlib.sha1((pid + h["id"]).encode()).hexdigest())
                pool += [h["name"] for h in cand[: 3 - len(pool)]]
            pool_ids = [by_name[n]["id"] for n in pool]
            team_pros.append({"id": pid, "name": nick, "team": tid, "position": pos, "signature_pool": pool_ids,
                              "edition": "current", "required_rarity": RARITY, "circulation": "beta",
                              "position_source": "jogada"})
        if sorted(taken) != [1, 2, 3, 4, 5]:
            raise SystemExit(f"{meta['name']}: posições {sorted(taken)}")
        new_teams.append({"id": tid, "name": meta["name"], "edition": EDITION_TEAM, "signature_tactic": "balanced",
                          "required_rarity": RARITY, "circulation": "beta", "level": "ti", "region": meta["region"]})
        new_pros += sorted(team_pros, key=lambda p: p["position"])
    add_t = [t for t in new_teams if t["id"] not in team_ids]
    add_p = [p for p in new_pros if p["id"] not in pro_ids]
    print(f"times novos: {len(add_t)} (pulados {len(new_teams) - len(add_t)}); pros novos: {len(add_p)} (pulados {len(new_pros) - len(add_p)})")
    for t in add_t:
        print(" ", t["id"], [f"{p['position']}:{p['name']}" for p in new_pros if p["team"] == t["id"]])
    for n in notes:
        print(" nota:", n)
    if args.write:
        dump("teams", teams + add_t, t_crlf, t_nl)
        dump("pros", pros + add_p, p_crlf, p_nl)
        print("gravado.")
    else:
        print("(simulação; use --write para gravar)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
