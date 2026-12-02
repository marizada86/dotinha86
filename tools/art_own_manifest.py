"""Manifesto técnico da arte própria (PLAN-DOTA86-018 §7, PLAN-DOTA86-022 A1).

Lê web/public/art/own/**.webp (só biblioteca padrão, sem Pillow) e grava web/public/art/own/art_own.json com
arquivo → {bytes, sha256, width, height}. Confere o orçamento do PLAN-018 (baú ≤ 80 KB por estado em 2x, efeito ≤ 40 KB,
cena ≤ 260 KB, abertura inteira ≤ 600 KB) e o par 1x/2x (o 2x tem o dobro das dimensões do 1x).

  python -B tools/art_own_manifest.py          # grava o JSON e confere
  python -B tools/art_own_manifest.py --check  # só confere (falha se o JSON estiver desatualizado ou fora do orçamento)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OWN = ROOT / "web" / "public" / "art" / "own"
OUT = OWN / "art_own.json"
KB = 1000

# (prefixo do caminho, limite em bytes por arquivo, nome)
BUDGET = [
    ("cenarios/", 260 * KB, "cena"),
    ("efeitos/FX-LUZ", 40 * KB, "efeito"),
    ("efeitos/", 40 * KB, "efeito"),
    ("abertura/", 80 * KB, "baú (2x)"),
]
OPENING_TOTAL = 600 * KB      # baú (3 estados) + efeitos + altar, carregados só na Loja


def webp_size(data: bytes) -> tuple[int, int]:
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("não é WebP")
    kind = data[12:16]
    if kind == b"VP8 ":
        w, h = struct.unpack("<HH", data[26:30])
        return w & 0x3FFF, h & 0x3FFF
    if kind == b"VP8L":
        b = struct.unpack("<I", data[21:25])[0]
        return (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
    if kind == b"VP8X":
        return int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1
    raise ValueError(f"chunk WebP desconhecido: {kind!r}")


def scan() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for p in sorted(OWN.rglob("*.webp")):
        data = p.read_bytes()
        w, h = webp_size(data)
        out[p.relative_to(OWN).as_posix()] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "width": w, "height": h}
    return out


def problems(files: dict[str, dict]) -> list[str]:
    bad: list[str] = []
    for name, f in files.items():
        for prefix, limit, label in BUDGET:
            if name.startswith(prefix):
                if "@2x" in name or label in ("cena", "efeito"):
                    if f["bytes"] > limit:
                        bad.append(f"{name}: {f['bytes']} bytes passa do limite de {label} ({limit})")
                break
        if "@2x" in name:
            one = files.get(name.replace("@2x", ""))
            if one is None:
                bad.append(f"{name}: falta o 1x")
            elif (f["width"], f["height"]) != (one["width"] * 2, one["height"] * 2):
                bad.append(f"{name}: {f['width']}×{f['height']} não é o dobro de {one['width']}×{one['height']}")
    opening = sum(f["bytes"] for n, f in files.items() if n.startswith(("abertura/", "efeitos/")) or n == "cenarios/CENA-ALTAR-01.webp")
    if opening > OPENING_TOTAL:
        bad.append(f"abertura inteira: {opening} bytes passa de {OPENING_TOTAL}")
    return bad


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="não grava; falha se o JSON estiver desatualizado")
    a = ap.parse_args()
    files = scan()
    if not files:
        print(f"nenhum WebP em {OWN}")
        return 1
    text = json.dumps({"files": files}, indent=1, sort_keys=True, ensure_ascii=False) + "\n"
    stale = not OUT.exists() or OUT.read_text(encoding="utf-8") != text
    if a.check:
        if stale:
            print("FALHA: art_own.json desatualizado; rode `python -B tools/art_own_manifest.py`")
            return 1
    elif stale:
        OUT.write_text(text, encoding="utf-8", newline="\n")
        print(f"gravado {OUT.relative_to(ROOT)} ({len(files)} arquivos)")
    bad = problems(files)
    for line in bad:
        print("FALHA:", line)
    total = sum(f["bytes"] for f in files.values())
    print(f"{len(files)} WebP, {total / KB:.0f} KB no total; abertura "
          f"{sum(f['bytes'] for n, f in files.items() if n.startswith(('abertura/', 'efeitos/')) or n == 'cenarios/CENA-ALTAR-01.webp') / KB:.0f} KB")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
