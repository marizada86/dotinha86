"""Importador do OpenDota para a curadoria do catálogo (PLAN-DOTA86-006 §6; aprovado em 2026-11-30).

Duas etapas:
    python -B tools/opendota_import.py fetch            # baixa dados públicos para data/raw/opendota/<data>/
    python -B tools/opendota_import.py fetch-teams      # times atuais mais bem avaliados, membros e heróis (365 dias)
    python -B tools/opendota_import.py fetch-ti         # heróis por jogador em cada The International (explorador SQL)
    python -B tools/opendota_import.py propose [<data>] # deriva propostas na escala do Dota86 (não grava no seed)
    python -B tools/opendota_import.py art-keys [<data>] # grava `art_key` (nome interno do Dota 2) em heroes/items do seed

Só usa a API pública (sem chave, sem dados pessoais), com User-Agent genérico e ~1 chamada a cada 2 s, com espera em caso de 429.
Os arquivos baixados ficam fora do git e são tratados como dado não confiável: só lidos como JSON.

Curvas de herói: win rate por faixa de duração (endpoint /heroes/{id}/durations) em três faixas,
como no PLAN-001 §8: early < 25 min, mid 25–40, late > 40. A escala do Dota86 vem de uma regressão
linear contra os 40 heróis que já existem (a mesma vitória por faixa → o mesmo PW base).
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "opendota"
SEED = ROOT / "data" / "seed"
API = "https://api.opendota.com/api"
UA = "dota86-catalog-tool/1.0"
BUCKETS = {"early": (0, 25 * 60), "mid": (25 * 60, 40 * 60), "late": (40 * 60, 10 ** 9)}
ATTR = {"str": "str", "agi": "agi", "int": "int", "all": "uni"}


def get(path: str, tries: int = 5):
    """GET com espera e nova tentativa quando o OpenDota limita (HTTP 429)."""
    import urllib.error
    for attempt in range(tries):
        req = urllib.request.Request(API + path, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read(20_000_000))
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == tries - 1:
                raise
            print(f"limite do OpenDota (429); esperando 65 s ({attempt + 1}/{tries})", file=sys.stderr)
            time.sleep(65)


def fetch() -> Path:
    out = RAW / date.today().isoformat()
    (out / "durations").mkdir(parents=True, exist_ok=True)
    heroes = get("/heroes")
    (out / "heroes.json").write_text(json.dumps(heroes), encoding="utf-8")
    time.sleep(2.0)
    (out / "items.json").write_text(json.dumps(get("/constants/items")), encoding="utf-8")
    for h in heroes:
        f = out / "durations" / f"{h['id']}.json"
        if f.exists():
            continue
        time.sleep(2.0)
        f.write_text(json.dumps(get(f"/heroes/{h['id']}/durations")), encoding="utf-8")
        print(f"{h['localized_name']}", file=sys.stderr)
    print(out)
    return out


def fetch_teams(top: int = 12) -> Path:
    """Times mais bem avaliados com jogo nos últimos 120 dias, membros atuais e heróis mais jogados de cada um."""
    out = RAW / date.today().isoformat() / "teams"
    out.mkdir(parents=True, exist_ok=True)
    teams = get("/teams")
    (out / "teams.json").write_text(json.dumps(teams), encoding="utf-8")
    recent = time.time() - 120 * 86400
    chosen = [t for t in sorted(teams, key=lambda t: -(t.get("rating") or 0))
              if (t.get("last_match_time") or 0) > recent][:top]
    for t in chosen:
        f = out / f"players_{t['team_id']}.json"
        if not f.exists():
            time.sleep(2.0)
            f.write_text(json.dumps(get(f"/teams/{t['team_id']}/players")), encoding="utf-8")
        members = [m for m in json.loads(f.read_text(encoding="utf-8")) if m.get("is_current_team_member")]
        for m in members:
            g = out / f"heroes_{m['account_id']}.json"
            if not g.exists():
                time.sleep(2.0)
                g.write_text(json.dumps(get(f"/players/{m['account_id']}/heroes?date=365")), encoding="utf-8")
        print(t.get("name"), len(members), file=sys.stderr)
    print(out)
    return out


def explorer(sql: str):
    from urllib.parse import quote
    return get("/explorer?sql=" + quote(sql))


def fetch_ti() -> Path:
    """Heróis jogados por jogador em cada The International (explorador SQL do OpenDota, partidas profissionais)."""
    out = RAW / date.today().isoformat() / "ti"
    out.mkdir(parents=True, exist_ok=True)
    leagues = explorer("SELECT leagueid, name FROM leagues WHERE name ILIKE '%The International%' ORDER BY leagueid")
    (out / "leagues.json").write_text(json.dumps(leagues), encoding="utf-8")
    for row in leagues.get("rows", []):
        f = out / f"league_{row['leagueid']}.json"
        if f.exists():
            continue
        time.sleep(2.0)
        sql = ("SELECT pm.account_id, np.name AS player, t.name AS team, pm.hero_id, COUNT(*) AS games, "
               "SUM(CASE WHEN (pm.player_slot < 128) = m.radiant_win THEN 1 ELSE 0 END) AS wins "
               "FROM matches m JOIN player_matches pm USING(match_id) "
               "LEFT JOIN notable_players np ON np.account_id = pm.account_id "
               "LEFT JOIN teams t ON t.team_id = CASE WHEN pm.player_slot < 128 THEN m.radiant_team_id ELSE m.dire_team_id END "
               f"WHERE m.leagueid = {int(row['leagueid'])} "
               "GROUP BY pm.account_id, np.name, t.name, pm.hero_id ORDER BY pm.account_id, games DESC")
        f.write_text(json.dumps(explorer(sql)), encoding="utf-8")
        print(row["name"], file=sys.stderr)
    print(out)
    return out


def slug(name: str) -> str:
    return "".join(c if c.isalnum() else "_" for c in name.lower()).strip("_").replace("__", "_")


def bucket_winrates(rows) -> dict:
    out = {}
    for ph, (lo, hi) in BUCKETS.items():
        g = sum(r["games_played"] for r in rows if lo <= r["duration_bin"] < hi)
        w = sum(r["wins"] for r in rows if lo <= r["duration_bin"] < hi)
        out[ph] = {"games": g, "winrate": w / g if g else None}
    return out


def linfit(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx
    return my - b * mx, b


def propose(day: str | None):
    src = RAW / day if day else sorted(p for p in RAW.iterdir() if p.is_dir())[-1]
    heroes = json.loads((src / "heroes.json").read_text(encoding="utf-8"))
    items = json.loads((src / "items.json").read_text(encoding="utf-8"))
    seed_heroes = {h["id"]: h for h in json.loads((SEED / "heroes.json").read_text(encoding="utf-8"))}
    seed_items = {i["id"]: i for i in json.loads((SEED / "items.json").read_text(encoding="utf-8"))}

    rows = {}
    for h in heroes:
        f = src / "durations" / f"{h['id']}.json"
        if not f.exists():
            continue
        rows[slug(h["localized_name"])] = {
            "name": h["localized_name"], "attr": ATTR.get(h["primary_attr"], h["primary_attr"]),
            "roles": h.get("roles", []), "wr": bucket_winrates(json.loads(f.read_text(encoding="utf-8")))}

    # escala: base[fase] ≈ a + b · win rate da fase, ajustada nos heróis que já existem
    fits = {}
    for ph in BUCKETS:
        pairs = [(rows[k]["wr"][ph]["winrate"], seed_heroes[k]["base"][ph]) for k in seed_heroes
                 if k in rows and rows[k]["wr"][ph]["winrate"] is not None]
        fits[ph] = linfit([p[0] for p in pairs], [p[1] for p in pairs]) + (len(pairs),)
    hero_out = []
    for k, r in sorted(rows.items()):
        base = {ph: (round(fits[ph][0] + fits[ph][1] * r["wr"][ph]["winrate"], 1)
                     if r["wr"][ph]["winrate"] is not None else None) for ph in BUCKETS}
        hero_out.append({"id": k, "name": r["name"], "attr": r["attr"], "roles": r["roles"], "in_seed": k in seed_heroes,
                         "winrate": {ph: r["wr"][ph]["winrate"] and round(r["wr"][ph]["winrate"], 4) for ph in BUCKETS},
                         "games": {ph: r["wr"][ph]["games"] for ph in BUCKETS}, "base_proposal": base,
                         "seed_attr": seed_heroes[k]["attr"] if k in seed_heroes else None})

    # itens: custo e atributos (str/agi/int; "all stats" soma nos três) do patch
    keymap = {"bonus_strength": ("str",), "bonus_str": ("str",), "bonus_agility": ("agi",), "bonus_agi": ("agi",),
              "bonus_intellect": ("int",), "bonus_int": ("int",), "bonus_all_stats": ("str", "agi", "int"),
              "bonus_stats": ("str", "agi", "int")}
    item_out = []
    for key, it in sorted(items.items()):
        if not isinstance(it, dict) or not it.get("dname") or not it.get("cost"):
            continue
        attrs = {"str": 0, "agi": 0, "int": 0}
        for a in it.get("attrib", []) or []:
            for stat in keymap.get(a.get("key"), ()):
                try:
                    attrs[stat] += float(str(a.get("value", "0")).split()[0])
                except ValueError:
                    pass
        item_out.append({"id": slug(it["dname"]), "key": key, "name": it["dname"], "cost": it["cost"],
                         "attrs_patch": attrs, "components": it.get("components"), "in_seed": slug(it["dname"]) in seed_items,
                         "seed_cost": seed_items.get(slug(it["dname"]), {}).get("cost")})
    out = {"source": str(src.relative_to(ROOT)), "fits": {ph: {"a": round(f[0], 2), "b": round(f[1], 2), "n": f[2]}
                                                          for ph, f in fits.items()},
           "heroes": hero_out, "items": item_out}
    dest = ROOT / ".atena" / "generated" / f"opendota-proposal-{src.name}.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(dest)
    return out


def latest_day() -> str:
    return sorted(d.name for d in RAW.iterdir() if d.is_dir())[-1]


# Nomes do seed que não batem pelo slug com o nome atual no Dota 2.
ART_ALIASES = {"eul_s_scepter": "cyclone"}  # "Eul's Scepter of Divinity"


def art_keys(day: str | None) -> None:
    """Grava `art_key` no seed: o nome interno do herói/item no Dota 2 (PLAN-DOTA86-009 C3).

    É a chave das imagens públicas (CDN da Steam, via OpenDota). Casa pelo mesmo `slug` do nome usado no
    resto do importador. Só acrescenta/atualiza o campo `art_key`; não mexe em nenhum número do catálogo.
    """
    src = RAW / (day or latest_day())
    raw_heroes = json.loads((src / "heroes.json").read_text(encoding="utf-8"))
    raw_items = json.loads((src / "items.json").read_text(encoding="utf-8"))
    hero_key = {slug(h["localized_name"]): h["name"].removeprefix("npc_dota_hero_") for h in raw_heroes}
    item_key = {}
    for key, it in raw_items.items():
        if isinstance(it, dict) and it.get("dname"):
            item_key.setdefault(slug(it["dname"]), key)
    item_key.update(ART_ALIASES)
    missing = []
    for name, keys in (("heroes", hero_key), ("items", item_key)):
        path = SEED / f"{name}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for d in data:
            k = keys.get(d["id"])
            if k:
                d["art_key"] = k
            else:
                missing.append(f"{name}:{d['id']}")
        path.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"art_key gravado (fonte {src.name}); sem correspondência: {missing or 'nenhum'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("fetch", "fetch-teams", "fetch-ti", "propose", "art-keys"))
    ap.add_argument("day", nargs="?")
    a = ap.parse_args()
    {"fetch": fetch, "fetch-teams": fetch_teams, "fetch-ti": fetch_ti,
     "art-keys": lambda: art_keys(a.day)}.get(a.cmd, lambda: propose(a.day))()


if __name__ == "__main__":
    main()
