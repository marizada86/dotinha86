"""Extrai as medalhas das patentes da instalação local do Dota 2 (PLAN-DOTA86-029).

Uso:
    python -B tools/rank_art.py                          # procura o Dota 2 nas bibliotecas Steam de sempre
    python -B tools/rank_art.py --vpk <.../game/dota/pak01_dir.vpk>
    python -B tools/art_fetch.py --check                 # depois: regrava o manifesto com as medalhas

Lê (nunca escreve) o `pak01_dir.vpk` do jogo e grava rank0..rank8 e pip1..pip5 em
web/public/art/official/ranks/*.png. A pasta fica FORA do git (arte © Valve Corporation) e as imagens só aparecem
com DOTA86_ART=official, só enquanto o jogo estiver em testes. Só stdlib; não acessa a rede.

O formato aceito é o que o jogo usa hoje: textura 256×256 BGRA sem compressão, um nível. Se a Valve mudar, o script
falha com mensagem e as PNG já extraídas continuam como estão.
"""
from __future__ import annotations

import argparse
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "public" / "art" / "official" / "ranks"
NAMES = [f"rank{n}" for n in range(9)] + [f"pip{n}" for n in range(1, 6)]
FOLDER = "panorama/images/rank_tier_icons"
SIZE = 256
BGRA8888 = 28
VPK_SIGNATURE = 0x55AA1234
IN_DIR_FILE = 0x7FFF
LIBRARIES = [r"C:\Program Files (x86)\Steam", r"C:\SteamLibrary", r"D:\SteamLibrary", r"E:\SteamLibrary"]
GAME_VPK = Path("steamapps/common/dota 2 beta/game/dota/pak01_dir.vpk")


def read_entries(vpk: Path, wanted: set[str]) -> dict[str, bytes]:
    """Conteúdo das texturas pedidas (nome sem extensão), conferido pelo CRC do índice."""
    data = vpk.read_bytes()
    signature, version, tree_size = struct.unpack_from("<III", data, 0)
    if signature != VPK_SIGNATURE or version not in (1, 2):
        raise ValueError("não é um índice VPK v1/v2")
    header = 28 if version == 2 else 12
    pos = header
    out: dict[str, bytes] = {}

    def text() -> str:
        nonlocal pos
        end = data.index(b"\0", pos)
        value = data[pos:end].decode("utf-8", "replace")
        pos = end + 1
        return value

    while ext := text():
        while folder := text():
            while name := text():
                crc, preload, archive, offset, length, _ = struct.unpack_from("<IHHIIH", data, pos)
                pos += 18
                head = data[pos:pos + preload]
                pos += preload
                if ext != "vtex_c" or folder != FOLDER:
                    continue
                key = name.removesuffix("_psd")
                if key not in wanted:
                    continue
                if archive == IN_DIR_FILE:
                    start = header + tree_size + offset
                    body = head + data[start:start + length]
                else:
                    with open(vpk.with_name(vpk.name.replace("_dir.vpk", f"_{archive:03d}.vpk")), "rb") as f:
                        f.seek(offset)
                        body = head + f.read(length)
                if zlib.crc32(body) != crc:
                    raise ValueError(f"{key}: CRC diferente do índice")
                out[key] = body
    return out


def texture_rgba(body: bytes) -> bytes:
    """Pixels RGBA da textura compilada (vtex_c) no formato aceito."""
    block_offset, count = struct.unpack_from("<II", body, 8)
    entry = 8 + block_offset
    for _ in range(count):
        kind = body[entry:entry + 4]
        relative, length = struct.unpack_from("<II", body, entry + 4)
        if kind == b"DATA":
            start = entry + 4 + relative
            width, height, _depth, fmt, mips = struct.unpack_from("<HHHBB", body, start + 20)
            if (width, height, fmt, mips) != (SIZE, SIZE, BGRA8888, 1):
                raise ValueError(f"formato não aceito: {width}x{height}, formato {fmt}, {mips} níveis")
            pixels = bytearray(body[start + length:])          # os pixels vêm logo depois do bloco DATA
            if len(pixels) != SIZE * SIZE * 4:
                raise ValueError(f"tamanho dos pixels inesperado: {len(pixels)}")
            pixels[0::4], pixels[2::4] = pixels[2::4], pixels[0::4]   # BGRA → RGBA
            return bytes(pixels)
        entry += 12
    raise ValueError("textura sem bloco DATA")


def png(rgba: bytes, size: int = SIZE) -> bytes:
    def chunk(kind: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))

    stride = size * 4
    rows = b"".join(b"\0" + rgba[y * stride:(y + 1) * stride] for y in range(size))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def extract(vpk: Path, out: Path = OUT) -> list[str]:
    """Grava as 14 PNG. Só escreve depois de ler e converter todas: falha não deixa a pasta pela metade."""
    found = read_entries(vpk, set(NAMES))
    missing = [n for n in NAMES if n not in found]
    if missing:
        raise ValueError(f"texturas ausentes no jogo: {', '.join(missing)}")
    images = {n: png(texture_rgba(found[n])) for n in NAMES}
    out.mkdir(parents=True, exist_ok=True)
    for name, image in images.items():
        tmp = out / f"{name}.part"
        tmp.write_bytes(image)
        tmp.replace(out / f"{name}.png")
    return list(images)


def find_vpk() -> Path | None:
    return next((p for lib in LIBRARIES if (p := Path(lib) / GAME_VPK).is_file()), None)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--vpk", type=Path, help="caminho do game/dota/pak01_dir.vpk")
    a = ap.parse_args()
    vpk = a.vpk or find_vpk()
    if not vpk or not vpk.is_file():
        print("Dota 2 não encontrado; passe --vpk <.../game/dota/pak01_dir.vpk>")
        return 1
    try:
        names = extract(vpk)
    except (ValueError, OSError, struct.error) as e:
        print(f"FALHA: {e}")
        return 1
    print(f"{len(names)} imagens em {OUT.relative_to(ROOT).as_posix()}; agora rode: python -B tools/art_fetch.py --check")
    return 0


if __name__ == "__main__":
    sys.exit(main())
