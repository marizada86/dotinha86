"""Acrescenta os times sul-americanos das etapas 6 a 15 ao catálogo (SPEC-DOTA86-032, B-008a).

    python -B tools/build_catalog_sa.py             # mostra o que entraria (não grava)
    python -B tools/build_catalog_sa.py --write

Fonte: data/research/circuitos/sa2026.json. Idempotente: id existente é pulado. Heróis assinatura: 3 da posição, de
forma estável (a fonte não os traz). Sem foto (monograma) e sem cores. Time pode ter posição repetida e outra vaga.
"""
from __future__ import annotations

import argparse
import hashlib
import json

from build_catalog_real import EDITION_TEAM, ROOT, SEED, dump, read, slug

RESEARCH = ROOT / "data" / "research" / "circuitos" / "sa2026.json"
RARITY = "common"        # decisão do dono (2026-12-03); a economia é revista no B-008c


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    res = json.loads(RESEARCH.read_text(encoding="utf-8"))
    teams, t_crlf, t_nl = read("teams")
    pros, p_crlf, p_nl = read("pros")
    heroes = json.loads((SEED / "heroes.json").read_text(encoding="utf-8"))
    team_ids = {t["id"] for t in teams}
    pro_ids = {p["id"] for p in pros}
    add_t, add_p = [], []
    for team in res["teams"]:
        tid = f"{team['id']}_2026"
        if tid not in team_ids:
            add_t.append({"id": tid, "name": team["name"], "edition": EDITION_TEAM, "signature_tactic": "balanced",
                          "required_rarity": RARITY, "circulation": "beta", "level": team["level"], "region": "SA"})
        for nick, pos, *alias in team["players"]:
            pid = f"{alias[0] if alias else slug(nick)}_{tid}"
            if pid in pro_ids:
                continue
            pool = sorted((h["id"] for h in heroes if pos in h["positions"]),
                          key=lambda h: hashlib.sha1((pid + h).encode()).hexdigest())[:3]
            add_p.append({"id": pid, "name": nick, "team": tid, "position": pos, "signature_pool": pool,
                          "edition": "current", "required_rarity": RARITY, "circulation": "beta",
                          "position_source": "curado"})
    print(f"times novos: {len(add_t)}; pro-players novos: {len(add_p)}")
    if args.write:
        dump("teams", teams + add_t, t_crlf, t_nl)
        dump("pros", pros + add_p, p_crlf, p_nl)
        print("gravado.")
    else:
        print("(simulação; use --write para gravar)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
