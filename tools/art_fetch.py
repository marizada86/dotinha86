"""Baixa as imagens oficiais de heróis, itens, logos de times e fotos dos pros para uso local (PLAN-DOTA86-009 C3;
PLAN-DOTA86-015; bíblia §1.2 exceção r2; foto dos pros só em testes, decisão do dono em 2026-12-01).

Uso:
    python -B tools/art_fetch.py            # baixa o que falta e regrava o manifesto
    python -B tools/art_fetch.py --check    # só confere o que já está no disco (não acessa a rede)

Fonte: OpenDota (/constants/heroes e /constants/items) aponta o caminho de cada imagem no CDN público da Steam;
para times, /teams/<id> dá o `logo_url` (CDN da Steam ou conteúdo da comunidade Steam). Pros: a foto do infobox
da página do jogador na Liquipedia (`photo` no seed), miniatura de 480 px de liquipedia.net/commons; no máximo uma
chamada à API a cada 2 s (regra da Liquipedia).
Destino: web/public/art/official/{heroes,items,teams}/<art_key>.png, pros/<art_key>.{jpg,png,webp} +
art_manifest.json (que também lista ranks/, extraído por tools/rank_art.py).
A pasta fica FORA do git (imagens © Valve, das organizações e dos fotógrafos): as imagens só
aparecem com DOTA86_ART=official, ligado em desenvolvimento e no playtest fechado, desligado no beta aberto. As
fotos dos pros valem só enquanto o jogo estiver em testes.

Os arquivos baixados são dado não confiável: só se aceita PNG (foto: PNG, JPEG ou WebP; assinatura conferida) de até 2 MB, gravado sob
um nome derivado do seed (nunca do que a rede devolve). Só stdlib; User-Agent genérico; uma chamada por vez.
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import sys
import time
import urllib.request
from urllib.parse import quote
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
RANK_RE = re.compile(r"^(rank[0-8]|pip[1-5])$")
IMG_RE = re.compile(r"^/apps/dota2/images/dota_react/(heroes|items)/[a-z0-9_]+\.png$")
# logo de time: só estes hosts e caminhos (o arquivo continua tendo de ser PNG)
LOGO_RE = re.compile(r"^https://(steamcdn-a\.akamaihd\.net/apps/dota2/images/team_logos/[0-9]+\.png"
                     r"|cdn\.steamusercontent\.com/ugc/[0-9]+/[0-9A-F]+/?)$")
KINDS = ("heroes", "items", "teams")
LP_WIKI = "https://liquipedia.net/dota2/api.php"
LP_COMMONS = "https://liquipedia.net/commons/api.php"
LP_IMG_RE = re.compile(r"^https://liquipedia\.net/commons/images/[A-Za-z0-9_./%()\-]+$")
LP_DELAY = 2.1
PHOTO_EXT = {b"\x89PNG\r\n\x1a\n": "png", b"\xff\xd8\xff": "jpg"}


def photo_ext(data: bytes) -> str | None:
    """Extensão pela assinatura (nunca pelo nome que a rede devolve); None se não for imagem aceita."""
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return next((ext for sig, ext in PHOTO_EXT.items() if data.startswith(sig)), None)


def _get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})   # Liquipedia exige gzip
    with urllib.request.urlopen(req, timeout=30) as r:
        data = r.read(MAX_BYTES + 1)
        if r.headers.get("Content-Encoding") == "gzip":
            data = gzip.decompress(data)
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


def pro_focus() -> dict[str, float]:
    """art_key → altura do rosto na foto (0 = topo, 1 = base), conferida à mão; a carta enquadra por ela."""
    return {p["art_key"]: float(p.get("photo_focus", 0.3))
            for p in json.loads((SEED / "pros.json").read_text(encoding="utf-8")) if p.get("art_key")}


def pro_photos_wanted() -> dict[str, str]:
    """art_key do pro → título da página na Liquipedia (pros com o mesmo jogador dividem a foto)."""
    out = {}
    for p in json.loads((SEED / "pros.json").read_text(encoding="utf-8")):
        if p.get("art_key") and p.get("photo"):
            if not KEY_RE.match(p["art_key"]):
                raise SystemExit(f"art_key inválido em pros: {p['art_key']}")
            out[p["art_key"]] = p["photo"]
    return out


def photos_present() -> dict[str, str]:
    d = OUT / "pros"
    return {f.stem: f.name for f in sorted(d.glob("*")) if f.suffix in (".png", ".jpg", ".webp")} if d.exists() else {}


def manifest(keys: dict[str, list[str]], photos: dict[str, str]) -> dict:
    present = {k: sorted(p.stem for p in (OUT / k).glob("*.png")) for k in KINDS}
    missing = [f"{k}:{x}" for k in keys for x in keys[k] if x not in present[k]]
    have = photos_present()
    missing += [f"pros:{k}" for k in photos if k not in have]
    # medalhas das patentes: não são baixadas aqui, vêm de tools/rank_art.py (PLAN-DOTA86-029); aqui só são listadas
    ranks = sorted(p.stem for p in (OUT / "ranks").glob("*.png") if RANK_RE.match(p.stem))
    return {
        "source": "OpenDota /constants e /teams + CDN público da Steam (imagens © Valve Corporation; logos © das organizações); "
                  "fotos dos pros: Liquipedia (© dos fotógrafos; só em testes); "
                  "medalhas de patente: instalação local do Dota 2 (© Valve Corporation; só em testes)",
        "fetched": date.today().isoformat(),
        "heroes": [x for x in present["heroes"] if x in keys["heroes"]],
        "items": [x for x in present["items"] if x in keys["items"]],
        "teams": [x for x in present["teams"] if x in keys["teams"]],
        "pros": {k: {"file": v, "focus": pro_focus().get(k, 0.3)} for k, v in have.items() if k in photos},
        "ranks": ranks,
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


def _lp_query(api: str, titles: list[str], params: str) -> dict:
    """Uma consulta à API da Liquipedia (até 50 títulos), respeitando o intervalo mínimo."""
    time.sleep(LP_DELAY)
    url = f"{api}?action=query&format=json&redirects=1&{params}&titles=" + quote("|".join(titles))
    return json.loads(_get(url))


def _chunks(xs: list, n: int = 50):
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def fetch_photos(photos: dict[str, str]) -> list[str]:
    """Foto do infobox de cada pro: página → arquivo → miniatura de 480 px."""
    have = photos_present()
    todo = {k: page for k, page in photos.items() if k not in have}
    if not todo:
        return []
    errors = []
    (OUT / "pros").mkdir(parents=True, exist_ok=True)
    # 1. página do jogador → nome do arquivo da foto no infobox
    page_file = {}
    for chunk in _chunks(sorted(set(todo.values()))):
        q = _lp_query(LP_WIKI, chunk, "prop=revisions&rvprop=content&rvslots=main")["query"]
        alias = {}
        for m in q.get("normalized", []) + q.get("redirects", []):
            alias[m["to"]] = alias.get(m["from"], m["from"])
        for pg in q["pages"].values():
            text = (pg.get("revisions") or [{}])[0].get("slots", {}).get("main", {}).get("*", "")
            m = re.search(r"\{\{Infobox player.*?\|\s*image\s*=\s*([^|\n<]+)", text, re.S)
            if m:
                orig = pg["title"]
                while orig in alias:
                    orig = alias[orig]
                page_file[orig] = m.group(1).strip()
    # 2. arquivo → miniatura de 480 px
    thumb = {}
    for chunk in _chunks(sorted(set(page_file.values()))):
        q = _lp_query(LP_COMMONS, [f"File:{f}" for f in chunk], "prop=imageinfo&iiprop=url&iiurlwidth=480")["query"]
        alias = {m["to"]: m["from"] for m in q.get("normalized", [])}
        for pg in q["pages"].values():
            info = (pg.get("imageinfo") or [{}])[0]
            thumb[alias.get(pg["title"], pg["title"]).removeprefix("File:")] = info.get("thumburl") or info.get("url")
    # 3. download
    for key, page in sorted(todo.items()):
        f = page_file.get(page)
        url = thumb.get(f) if f else None
        if not url:
            errors.append(f"pros:{key} sem foto na Liquipedia ({page})")
            continue
        if not LP_IMG_RE.match(url):
            errors.append(f"pros:{key} foto fora do host aceito: {url[:80]}")
            continue
        try:
            time.sleep(1)
            data = _get(url)
            ext = photo_ext(data)
            if not ext:
                raise ValueError("não é PNG, JPEG nem WebP")
            dest = OUT / "pros" / f"{key}.{ext}"
            tmp = dest.with_suffix(".part")
            tmp.write_bytes(data)
            tmp.replace(dest)
        except Exception as e:  # noqa: BLE001 — registra e segue; a carta cai no jogador genérico
            errors.append(f"pros:{key} {e}")
    return errors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="só confere o disco e regrava o manifesto")
    a = ap.parse_args()
    keys = seed_keys()
    photos = pro_photos_wanted()
    errors = [] if a.check else fetch(keys) + fetch_photos(photos)
    OUT.mkdir(parents=True, exist_ok=True)
    m = manifest(keys, photos)
    (OUT / "art_manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"heróis {len(m['heroes'])}/{len(keys['heroes'])} · itens {len(m['items'])}/{len(keys['items'])}"
          f" · times {len(m['teams'])}/{len(keys['teams'])}"
          f" · fotos de pro {len(m['pros'])}/{len(photos)}"
          f" · faltando {len(m['missing'])}")
    for e in errors:
        print("  ", e)
    return 0


if __name__ == "__main__":
    sys.exit(main())
