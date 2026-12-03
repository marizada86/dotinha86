"""Bots provisórios da escada (SPEC-DOTA86-033): só garante poder crescente, sem medir vitória. Substituído pela
calibração (`tools/pve_sim.py --calibrate --apply`) no B-008c. Mantém as seeds já gravadas do Amador.

    python -B tools/pve_provisional.py
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))

from dota86 import load_catalog, pve  # noqa: E402
from dota86.power import effective_power  # noqa: E402

cat = load_catalog()
old = {r["stage"]: r["seed"] for r in json.loads(pve.BOTS_FILE.read_text(encoding="utf-8"))["stages"]}
rows, prev = [], None
for n in range(1, pve.STAGE_COUNT + 1):
    circuit, idx, spec = pve.stage_info(n)
    if circuit.id == 1:
        seed = old[n]
        power = effective_power(cat, pve.build_bot(cat, n, seed))
    else:
        floor = prev * (1 + pve.STAGE_MIN_STEP) if idx > 1 else 0
        found = [(effective_power(cat, pve.build_bot(cat, n, s)), s) for s in range(86_000 + 100 * n, 86_240 + 100 * n)]
        ok = [x for x in found if x[0] >= floor]
        if not ok:
            raise SystemExit(f"etapa {n}: nenhum candidato com poder >= {floor:.0f} (máx {max(found)[0]:.0f})")
        power, seed = min(ok)                       # o mais fraco que cumpre: deixa folga para a etapa seguinte
    prev = power
    rows.append({"stage": n, "spec": spec.key(), "seed": seed, "power": round(power, 1), "target": spec.target,
                 "win_rate": None})
    print(n, circuit.name, seed, round(power))
pve.BOTS_FILE.write_text(json.dumps({"generated_by": "tools/pve_provisional.py", "provisional": True,
                                     "date": date.today().isoformat(), "stages": rows},
                                    ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
