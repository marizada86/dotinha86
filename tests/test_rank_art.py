"""Leitor das medalhas das patentes (PLAN-DOTA86-029), com um VPK sintético: nada da Valve no teste."""
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import rank_art as R  # noqa: E402


def vtex(bgra: tuple[int, int, int, int], fmt: int = R.BGRA8888) -> bytes:
    """Textura mínima: cabeçalho do recurso, um bloco DATA de 40 bytes e os pixels."""
    data = bytearray(40)
    struct.pack_into("<HHHBB", data, 20, R.SIZE, R.SIZE, 1, fmt, 1)
    head = struct.pack("<IHHII", 0, 12, 1, 8, 1) + b"DATA" + struct.pack("<II", 8, len(data))
    return head + bytes(data) + bytes(bgra) * (R.SIZE * R.SIZE)


def vpk(files: dict[str, bytes], bad_crc: bool = False) -> bytes:
    tree, blob = b"", b""
    for name, body in files.items():
        crc = zlib.crc32(body) ^ (1 if bad_crc else 0)
        tree += name.encode() + b"\0" + struct.pack("<IHHIIH", crc, 0, R.IN_DIR_FILE, len(blob), len(body), 0xFFFF)
        blob += body
    tree = b"vtex_c\0" + R.FOLDER.encode() + b"\0" + tree + b"\0\0\0"
    return struct.pack("<7I", R.VPK_SIGNATURE, 2, len(tree), len(blob), 0, 0, 0) + tree + blob


class RankArtTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.out = self.dir / "ranks"
        self.body = vtex((10, 20, 30, 40))

    def write(self, **kw) -> Path:
        path = self.dir / "pak01_dir.vpk"
        path.write_bytes(vpk({f"{n}_psd": self.body for n in R.NAMES}, **kw))
        return path

    def test_extracts_the_fourteen_images_as_rgba_png(self):
        self.assertEqual(len(R.extract(self.write(), self.out)), 14)
        self.assertEqual(sorted(p.stem for p in self.out.iterdir()), sorted(R.NAMES))
        image = (self.out / "rank8.png").read_bytes()
        self.assertTrue(image.startswith(b"\x89PNG\r\n\x1a\n"))
        idat = image[image.index(b"IDAT") + 4:image.index(b"IEND") - 8]
        self.assertEqual(zlib.decompress(idat)[:5], bytes((0, 30, 20, 10, 40)))      # BGRA virou RGBA

    def test_unknown_format_writes_nothing(self):
        self.body = vtex((0, 0, 0, 0), fmt=20)
        with self.assertRaisesRegex(ValueError, "formato não aceito"):
            R.extract(self.write(), self.out)
        self.assertFalse(self.out.exists())

    def test_bad_crc_and_missing_texture_are_refused(self):
        with self.assertRaisesRegex(ValueError, "CRC"):
            R.extract(self.write(bad_crc=True), self.out)
        path = self.dir / "pak01_dir.vpk"
        path.write_bytes(vpk({"rank0_psd": self.body}))
        with self.assertRaisesRegex(ValueError, "ausentes"):
            R.extract(path, self.out)


if __name__ == "__main__":
    unittest.main()
