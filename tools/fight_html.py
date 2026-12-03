"""Gera uma página HTML que explica o motor por lutas e passa partidas reais num minimapa (SPEC-DOTA86-022).

É material de conferência, não a tela do jogo. Os números vêm de rules.py e as partidas, do próprio motor.
Uso: python -B tools/fight_html.py   →   .atena/generated/mecanica-lutas.html
"""
from __future__ import annotations

import json
import random
import sys
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "tools"))

from dota86 import load_catalog  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86.fights import play_fight_match  # noqa: E402
from dota86.power import slot_power  # noqa: E402
from fight_match import sample  # noqa: E402

OUT = ROOT / ".atena" / "generated" / "mecanica-lutas.html"
TEMPLATE = Path(__file__).with_suffix(".template.html")
SCAN = 600          # seeds examinadas para escolher os exemplos
VOLUME = 3000       # partidas da estatística


def strongest(cat, a, b) -> str:
    total = {s: sum(slot_power(cat, lu, slot, ph).pw for slot in lu.slots for ph in R.PHASES)
             for s, lu in (("A", a), ("B", b))}
    return max(total, key=total.get)


def pick_examples(cat) -> list[tuple[int, str]]:
    """Seeds que mostram situações diferentes. `python -B tools/fight_match.py SEED` narra a mesma partida."""
    rows = []
    for seed in range(1, SCAN + 1):
        (_, a), (_, b) = sample(cat, seed)
        res = play_fight_match(cat, a, b, seed=seed)
        sign = 1 if res.winner == "A" else -1
        rows.append({"seed": seed, "winner": res.winner, "minutes": res.minutes, "phase": res.ended_phase, "fights": len(res.fights),
                     "behind": min(f["bar"] * sign for f in res.fights)})
    median = sorted(r["minutes"] for r in rows)[len(rows) // 2]
    # a partida comum é uma derrota de A, para os exemplos mostrarem os dois lados vencendo
    typical = min((r for r in rows if r["winner"] == "B"), key=lambda r: (abs(r["minutes"] - median), abs(r["fights"] - 27), r["seed"]))
    chosen = [(typical["seed"], "Partida comum")]
    chosen.append((min(rows, key=lambda r: r["behind"])["seed"], "Virada"))
    mid = [r for r in rows if r["phase"] == "mid"]
    if mid:
        chosen.append((min(mid, key=lambda r: r["minutes"])["seed"], "Trono cai no mid"))
    chosen.append((max(rows, key=lambda r: r["minutes"])["seed"], "Partida longa"))
    return chosen


def match_data(cat, seed: int, label: str) -> dict:
    (ta, a), (tb, b) = sample(cat, seed)
    res = play_fight_match(cat, a, b, seed=seed)
    return {"label": label, "seed": seed, "teams": {"A": cat.teams[ta].name, "B": cat.teams[tb].name},
            "tactics": {"A": R.TACTICS[a.tactic]["label"], "B": R.TACTICS[b.tactic]["label"]},
            **res.replay()}


def volume(cat) -> dict:
    rng = random.Random(86)
    pool = []
    for seed in range(40):
        pool.extend(deck for _, deck in sample(cat, 10_000 + seed))
    minutes, fights, ended, stronger = [], [], Counter(), 0
    for _ in range(VOLUME):
        a, b = rng.sample(pool, 2)
        res = play_fight_match(cat, a, b, seed=rng.randrange(1 << 30))
        minutes.append(res.minutes)
        fights.append(len(res.fights))
        ended[res.ended_phase] += 1
        stronger += res.winner == strongest(cat, a, b)

    def spread(values):
        v = sorted(values)
        return [round(v[int(p * (len(v) - 1))]) for p in (0.1, 0.5, 0.9, 1.0)]

    return {"n": VOLUME, "minutes": spread(minutes), "fights": spread(fights),
            "ended": {p: round(100 * ended[p] / VOLUME, 1) for p in R.PHASES},
            "stronger": round(100 * stronger / VOLUME)}


def rules_data() -> dict:
    keys = ("FIGHT_TOWER_HP", "FIGHT_THRONE_HP", "FIGHT_EARLY_END", "FIGHT_MID_END", "FIGHT_EARLY_ROUNDS",
            "FIGHT_STEP", "FIGHT_SIZES", "FIGHT_POWER_K", "FIGHT_RETREAT", "FIGHT_ACE_MULT", "FIGHT_RESPAWN_BASE",
            "FIGHT_RESPAWN_PER_MIN", "FIGHT_ESCALATE_AT", "FIGHT_ESCALATE_SPAN", "FIGHT_FORCE_AT", "FIGHT_KILL_GOLD",
            "PUSH_STAT_SCALE", "MATCH_ENGINE")
    data = {k: getattr(R, k) for k in keys}
    data["tactics"] = [{"label": t["label"], "push": t["push_mult"], "mid_lane": t["mid_lane_weight"],
                        "tower_gold": t["tower_gold"], "mid_gold": t["mid_gold_bonus"],
                        "farm": t["gold_mult"], "power": t["mult"]} for t in R.TACTICS.values()]
    return data


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    cat = load_catalog()
    data = {"date": date.today().isoformat(), "rules": rules_data(), "volume": volume(cat),
            "matches": [match_data(cat, seed, label) for seed, label in pick_examples(cat)]}
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", payload), encoding="utf-8")
    print(f"{OUT} ({OUT.stat().st_size // 1024} KB)")
    for m in data["matches"]:
        print(f"  {m['label']}: seed {m['seed']}, vence {m['winner']} aos {m['minutes']:.0f} min, "
              f"{len(m['events'])} confrontos")


if __name__ == "__main__":
    main()
