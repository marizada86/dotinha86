"""Coleção no modo Combate (SPEC-DOTA86-039, B-010c): só o que o jogador tem, por posição e tipo, ordenado pela
contribuição de poder calculada pelo motor (`slot_power`, tática Equilibrada, sem carta de time).

- herói: o melhor poder dele na posição com um pro-player seu daquela posição (sem itens);
- pro-player: o melhor poder dele com um herói seu apto à posição (sem itens);
- item: quanto soma ao melhor par (pro + herói) que você tem na posição. Iniciais contam nas três fases; completos,
  só no late (regra do inventário). Quebrado soma zero.
Sem o par necessário, a carta aparece sem número."""
from __future__ import annotations

from dota86 import rules as R
from dota86.model import Lineup, Slot
from dota86.power import slot_power
from dota86.pve import fresh

from . import services as S
from .models import Player


def _powers(cat, pos, pro, hero, item=None) -> dict:
    """Poder por fase do slot (pro, hero) e, se houver, um item. `pro`/`hero`/`item` são cartas do jogador."""
    starting, items = [], []
    if item is not None:
        inst = fresh(cat, item.card_id, item.rarity)
        inst.durability = item.durability
        (starting if cat.items[item.card_id].tier == "initial" else items).append(inst)
    slot = Slot(pos, pro.card_id, hero.card_id, items, pro.level, starting, pro.rarity, hero.rarity)
    lu = Lineup([slot], None, "balanced", "combate")
    return {ph: slot_power(cat, lu, slot, ph).pw for ph in R.PHASES}


def _total(pw) -> float:
    return sum(pw.values()) if pw else -1.0


def state(p: Player, card_json) -> dict:
    cat = S.catalog()
    in_decks = S._in_decks(p)
    stacks: dict[tuple, list] = {}
    for c in p.cards.all():
        stacks.setdefault((c.kind, c.card_id, c.rarity), []).append(c)

    def rep(copies):
        # a cópia oferecida: fora de deck primeiro, depois a de maior nível ou durabilidade
        return max(copies, key=lambda c: (c.pk not in in_decks, c.level or 0, c.durability or 0, -c.pk))

    def best_copy(copies):
        return max(copies, key=lambda c: (c.level or 0, c.durability or 0, -c.pk))

    def entry(copies, pw):
        c = rep(copies)
        return {"card": {**card_json(c), "in_deck": c.pk in in_decks}, "count": len(copies),
                "in_deck": any(x.pk in in_decks for x in copies),
                "power": {k: round(v, 1) for k, v in pw.items()} if pw else None,
                "total": round(sum(pw.values()), 1) if pw else None}

    def ordered(rows):
        return sorted(rows, key=lambda r: (r["total"] is None, -(r["total"] or 0), r["card"]["card_id"]))

    kinds = {k: [v for key, v in stacks.items() if key[0] == k] for k in ("hero", "pro", "item", "team")}
    positions = {}
    for pos in R.POSITIONS:
        pros = [v for v in kinds["pro"] if cat.pros[v[0].card_id].position == pos]
        heroes = [v for v in kinds["hero"] if pos in cat.heroes[v[0].card_id].positions]
        pairs = [(_powers(cat, pos, best_copy(a), best_copy(h)), a, h) for a in pros for h in heroes]
        best = max(pairs, key=lambda x: _total(x[0]), default=None)

        def top(rows):
            return max(rows, key=_total, default=None)

        out = {"pair": None, "item": []}
        out["hero"] = ordered(entry(h, top([pw for pw, _, hh in pairs if hh is h])) for h in heroes)
        out["pro"] = ordered(entry(a, top([pw for pw, aa, _ in pairs if aa is a])) for a in pros)
        if best:
            base, a, h = best
            out["pair"] = {"pro": a[0].card_id, "hero": h[0].card_id}
        for v in kinds["item"]:
            gain = None
            if best:
                with_item = _powers(cat, pos, best_copy(a), best_copy(h), rep(v))
                gain = {ph: with_item[ph] - base[ph] for ph in R.PHASES}
            out["item"].append(entry(v, gain))
        out["item"] = ordered(out["item"])
        positions[str(pos)] = out
    return {"positions": positions, "teams": [entry(v, None) for v in kinds["team"]]}
