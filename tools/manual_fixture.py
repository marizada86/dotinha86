"""Gera tests/fixtures/manual_numbers.json com os números do Manual (SPEC-DOTA86-014 MAN0).

O front confere o texto do Manual contra este arquivo (`npm run test:manual`), e o teste do motor
(`tests/test_manual.py`) falha se ele estiver velho. Rode de novo quando `rules.py` ou `economy.py` mudar:

    python -B tools/manual_fixture.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import manual  # noqa: E402

OUT = ROOT / "tests" / "fixtures" / "manual_numbers.json"


def main() -> None:
    data = manual.numbers()
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(data)} números em {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
