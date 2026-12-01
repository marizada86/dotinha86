"""Arte oficial com chave (SPEC-DOTA86-010 C3): chaves do seed e travas do baixador, sem rede."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "engine"))

import art_fetch as A  # noqa: E402
from dota86 import load_catalog  # noqa: E402


class ArtKeys(unittest.TestCase):
    def test_todo_heroi_e_item_tem_art_key_valido(self):
        cat = load_catalog()
        keys = A.seed_keys()
        self.assertEqual(len(keys["heroes"]), len(cat.heroes))
        self.assertEqual(len(keys["items"]), len(cat.items))
        for k in keys["heroes"] + keys["items"]:
            self.assertRegex(k, A.KEY_RE)

    def test_so_aceita_caminho_de_imagem_esperado(self):
        self.assertTrue(A.IMG_RE.match("/apps/dota2/images/dota_react/heroes/antimage.png"))
        self.assertTrue(A.IMG_RE.match("/apps/dota2/images/dota_react/items/heart.png"))
        for bad in ("/apps/dota2/images/dota_react/heroes/../../x.png", "https://evil.example/a.png",
                    "/apps/dota2/images/dota_react/heroes/antimage.svg", "/apps/dota2/images/dota_react/abilities/x.png"):
            self.assertIsNone(A.IMG_RE.match(bad), bad)


if __name__ == "__main__":
    unittest.main()
