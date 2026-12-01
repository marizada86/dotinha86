"""Baixa as imagens oficiais de heróis, itens e logos de times para uso local (PLAN-DOTA86-009 C3; PLAN-DOTA86-015;
bíblia §1.2 exceção r2).

Uso:
    python -B tools/art_fetch.py            # baixa o que falta e regrava o manifesto
    python -B tools/art_fetch.py --check    # só confere o que já está no disco (não acessa a rede)

Fonte: OpenDota (/constants/heroes e /constants/items) aponta o caminho de cada imagem no CDN público da Steam;
para times, /teams/<id> dá o `logo_url` (CDN da Steam ou conteúdo da comunidade Steam).
Destino: web/public/art/official/{heroes,items,teams}/<art_key>.png + art_manifest.json. A pasta fica FORA do git
(imagens © Valve): as imagens só aparecem com DOTA86_ART=official, ligado em desenvolvimento e no playtest
fechado, desligado no beta aberto até a revisão de IP.

Os arquivos baixados são dado não confiável: só se aceita PNG (assinatura conferida) de até 2 MB, gravado sob
um nome derivado do seed (nunca do que a rede devolve). Só stdlib; User-Agent genérico; uma chamada por vez.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "data" / "seed"
OUT = ROOT / "web" / "public" / "art" / "official"
API = "https://api.opendota.com/api"
CDN = "https://cdn.cloudflare.steamstatic.com"
UA = "dota86-art-tool/1.0"
PNG = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 2 * 1024 * 1024
KEY_RE = re.compile(r"^[a-z0-9_]+$")
IMG_RE = re.compile(r"^/apps/dota2/images/dota_react/(heroes|items)/[a-z0-9_]+\.png$")
# logo de time: só estes hosts e caminhos (o arquivo continua tendo de ser PNG)
LOGO_RE = re.compile(r"^https://(steamcdn-a\.akamaihd\.net/apps/dota2/images/team_logos/[0-9]+\.png"
                     r"|cdn\.steamusercontent\.com/ugc/[0-9]+/[0-9A-F]+/?)$")
KINDS = ("heroes", "items", "teams")


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("arquivo grande demais")
    return data


def seed_keys() -> dict[str, list[str]]:
    out = {}
    for kind in KINDS:
        data = json.loads((SEED / f"{kind}.json").read_text(encoding="utf-8"))
        keys = sorted({d["art_key"] for d in data if d.get("art_key")})
        bad = [k for k in keys if not KEY_RE.match(k)]
        if bad:
            raise SystemExit(f"art_key inválido em {kind}: {bad}")
        out[kind] = keys
    return out


def image_paths() -> dict[str, dict[str, str]]:
    """art_key → caminho da imagem no CDN, segundo o OpenDota."""
    heroes = json.loads(_get(f"{API}/constants/heroes"))
    time.sleep(1)
    items = json.loads(_get(f"{API}/constants/items"))
    paths = {"heroes": {}, "items": {}}
    for h in heroes.values():
        key = str(h.get("name", "")).removeprefix("npc_dota_hero_")
        paths["heroes"][key] = str(h.get("img", "")).split("?")[0]
    for key, it in items.items():
        if isinstance(it, dict) and it.get("img"):
            paths["items"][key] = str(it["img"]).split("?")[0]
    return paths


def manifest(keys: dict[str, list[str]]) -> dict:
    present = {k: sorted(p.stem for p in (OUT / k).glob("*.png")) for k in KINDS}
    missing = [f"{k}:{x}" for k in keys for x in keys[k] if x not in present[k]]
    return {
        "source": "OpenDota /constants e /teams + CDN público da Steam (imagens © Valve Corporation; logos © das organizações)",
        "fetched": date.today().isoformat(),
        "heroes": [x for x in present["heroes"] if x in keys["heroes"]],
        "items": [x for x in present["items"] if x in keys["items"]],
        "teams": [x for x in present["teams"] if x in keys["teams"]],
        "missing": missing,
    }


def logo_url(team_id: str) -> str:
    t = json.loads(_get(f"{API}/teams/{team_id}"))
    url = str(t.get("logo_url") or "")
    if not LOGO_RE.match(url):
        raise ValueError(f"logo fora dos hosts aceitos: {url[:80]}")
    return url


def fetch(keys: dict[str, list[str]]) -> list[str]:
    paths = image_paths()
    errors = []
    for kind, wanted in keys.items():
        (OUT / kind).mkdir(parents=True, exist_ok=True)
        for key in wanted:
            dest = OUT / kind / f"{key}.png"
            if dest.exists():
                continue
            try:
                if kind == "teams":
                    url = logo_url(key)
                else:
                    img = paths[kind].get(key)
                    if not img or not IMG_RE.match(img):
                        errors.append(f"{kind}:{key} sem imagem no OpenDota")
                        continue
                    url = CDN + img
                data = _get(url)
                if not data.startswith(PNG):
                    raise ValueError("não é PNG")
                tmp = dest.with_suffix(".part")
                tmp.write_bytes(data)
                tmp.replace(dest)
            except Exception as e:  # noqa: BLE001 — registra e segue; a carta cai na arte procedural
                errors.append(f"{kind}:{key} {e}")
            time.sleep(0.15)
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="só confere o disco e regrava o manifesto")
    a = ap.parse_args()
    keys = seed_keys()
    errors = [] if a.check else fetch(keys)
    OUT.mkdir(parents=True, exist_ok=True)
    m = manifest(keys)
    (OUT / "art_manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"heróis {len(m['heroes'])}/{len(keys['heroes'])} · itens {len(m['items'])}/{len(keys['items'])}"
          f" · times {len(m['teams'])}/{len(keys['teams'])}"
          f" · faltando {len(m['missing'])}")
    for e in errors:
        print("  ", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
