"""Gera tests/fixtures/shop_catalog.json: os itens do catálogo e as regras das lojas da preparação, como o motor exporta.

O front confere as lojas contra este arquivo (web/scripts/check_shop.mjs); o teste tests/test_shop_rules.py falha se o
arquivo ficar velho em relação ao motor. PLAN-DOTA86-060 B-018.

Uso: python tools/shop_fixture.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import load_catalog  # noqa: E402
from dota86.export import catalog_json  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "shop_catalog.json"


def build() -> dict:
    cat = catalog_json(load_catalog())
    return {"catalog": {"items": sorted(cat["items"], key=lambda item: item["id"]),
                        "heroes": [], "pros": [], "teams": [], "rules": {"starting_gold": cat["rules"]["starting_gold"],
                                                                         "max_items": cat["rules"]["max_items"]}}}


if __name__ == "__main__":
    OUT.write_text(json.dumps(build(), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(f"gravado: {OUT}")
