"""Mecânicas dos itens na luta (PLAN-DOTA86-075, lotes G e H). Só valem com `catalog.combat_v2`.

Cada item tem etiquetas com um valor (chance ou força). A luta soma as etiquetas dos heróis que lutam, as auras dos
companheiros e os ajustes (Kaya, Aether Lens, Diffusal), e guarda quantas vezes cada mecânica "1 vez por luta" ainda
pode ser usada (a Refresher e a Octarine dão uma segunda vez). Valores provisórios, sem calibrar (D12)."""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from . import rules as R

ONCE = ("SALVA", "FUGA", "IMUNE", "IMUNE_SPLASH", "EXPLODE", "AREA", "REFLETE", "CURA")
TAGS = ("INI", "TRAVA", "LETAL", "TANQUE", "SALVA", "FUGA", "FURA", "IMUNE", "EXPLODE", "AREA", "REFLETE", "RECARGA",
        "AURA", "CURA", "CERCO", "TROPA", "SPLIT", "FARM", "VOLTA", "IMUNE_SPLASH")
# TRAVA_LETAL: parte da TRAVA que escolhe o inimigo com mais LETAL (Heaven's Halberd); TANQUE_FASE: TANQUE por fase (Vanguard);
# IMUNE_SPLASH: imunidade só contra EXPLODE e ÁREA (aura da Pipe)
SPECIAL = ("AURA", "FURA", "NERF", "POWER3", "ANTI_CERCO", "ANTI_INI", "AMP_EXPLODE_AREA", "AMP_TRAVA_EXPLODE", "TRAVA_LETAL", "TANQUE_FASE")


def load_item_fx(path: Path, items) -> dict:
    """item_fx.json → { item_id: { etiqueta: valor } }, conferido contra o catálogo."""
    with open(path / "item_fx.json", encoding="utf-8") as f:
        data = json.load(f)["items"]
    for item_id, tags in data.items():
        if item_id not in items:
            raise ValueError(f"item_fx: item desconhecido {item_id}")
        for tag, value in tags.items():
            if tag not in TAGS and tag not in SPECIAL:
                raise ValueError(f"item_fx: etiqueta desconhecida {tag} em {item_id}")
            if tag == "AURA" and not set(value) <= set(TAGS):
                raise ValueError(f"item_fx: aura inválida em {item_id}")
    return data


class FightFx:
    """Etiquetas de cada herói de uma luta. `held(side, pos)` devolve os ids dos itens ativos."""

    def __init__(self, fx: dict, pos: dict, held, rng, phase: str = "late"):
        self.rng, self.pos = rng, pos
        self.trava_letal = {s: 0.0 for s in pos}                           # parte da TRAVA do time que mira o mais LETAL
        self.tag = {s: {p: defaultdict(float) for p in pos[s]} for s in pos}
        self.fura = {s: set() for s in pos}
        self.extra = {s: defaultdict(float) for s in pos}                  # CERCO, TROPA... somas do time
        self.nerf = {s: defaultdict(lambda: 1.0) for s in pos}
        self.power3 = {s: {p: 0.0 for p in pos[s]} for s in pos}
        self.anti = {s: defaultdict(float) for s in pos}
        auras = {s: defaultdict(float) for s in pos}
        amp = {s: {p: defaultdict(float) for p in pos[s]} for s in pos}
        for s in pos:
            for p in pos[s]:
                for item_id in held(s, p):
                    for tag, value in fx.get(item_id, {}).items():
                        if tag == "AURA":
                            for t, v in value.items():
                                auras[s][t] += v
                        elif tag == "FURA":
                            self.fura[s].update(value)
                        elif tag == "NERF":
                            for t, v in value.items():
                                self.nerf[s][t] *= v
                        elif tag == "TRAVA_LETAL":
                            self.trava_letal[s] += value
                        elif tag == "TANQUE_FASE":
                            self.tag[s][p]["TANQUE"] += value.get(R.power_phase(phase), 0.0)
                        elif tag == "POWER3":
                            self.power3[s][p] += value
                        elif tag in ("ANTI_CERCO", "ANTI_INI"):
                            self.anti[s][tag] += value
                        elif tag.startswith("AMP_"):
                            for t in tag[4:].split("_"):
                                amp[s][p][{"AREA": "AREA", "EXPLODE": "EXPLODE", "TRAVA": "TRAVA"}[t]] += value
                        else:
                            self.tag[s][p][tag] += value
        for s in pos:
            for p in pos[s]:
                for t, v in auras[s].items():
                    self.tag[s][p][t] += v
                for t, v in amp[s][p].items():
                    self.tag[s][p][t] *= 1 + v
        self.uses = {}
        for s in pos:
            for p in pos[s]:
                again = min(1.0, self.tag[s][p]["RECARGA"] * self.nerf[OTHER[s]]["RECARGA"])
                for t in ONCE:
                    if self.tag[s][p][t] > 0:
                        self.uses[(s, p, t)] = 1 + (1 if again >= 1 or (again > 0 and rng.random() < again) else 0)
        for s in pos:                                                       # o Diffusal inimigo enfraquece a SALVA
            for p in pos[s]:
                self.tag[s][p]["SALVA"] *= self.nerf[OTHER[s]]["SALVA"]
        self.events: list[dict] = []

    def val(self, side, pos, tag) -> float:
        return self.tag[side][pos][tag] if pos in self.tag[side] else 0.0

    def team(self, side, tag) -> float:
        return sum(self.tag[side][p][tag] for p in self.pos[side])

    def avail(self, side, pos, tag) -> bool:
        return self.uses.get((side, pos, tag), 0) > 0

    def use(self, side, pos, tag) -> None:
        self.uses[(side, pos, tag)] -= 1

    def pierces(self, side, tag) -> bool:
        """O time `side` ignora a defesa `tag` do outro lado."""
        return tag in self.fura[side]

    def note(self, tag, side, pos, target=None) -> None:
        self.events.append({"tag": tag, "side": side, "pos": pos, **({} if target is None else {"target": target})})


OTHER = {"A": "B", "B": "A"}
