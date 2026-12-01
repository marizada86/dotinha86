"""Sandbox do playtester, PT2 (PLAN-DOTA86-011 §2–§3, SPEC-DOTA86-012).

O deck do sandbox é um retrato (`dota86.snapshot`, v1): ids do catálogo com raridade, nível e durabilidade
escolhidos à mão. Ele vira `Lineup` direto e passa pelas mesmas regras de montagem do motor
(`catalog.validate_lineup`, Q5). Nada aqui cria carta, move moeda ou mexe em ranking e progresso (PS2): a partida é
casual e só grava o trace e um Ledger `playtest_match` de auditoria.

Exportar e importar usam o mesmo JSON do retrato.
"""
from __future__ import annotations

from django.db import transaction

from dota86 import pve
from dota86 import rules as R
from dota86.catalog import CatalogError
from dota86.forecast import card_potentials, forecast_build
from dota86.match import play_match
from dota86.power import effective_power, slot_power, synergy
from dota86.snapshot import lineup_from_json, lineup_to_json
from dota86.strength import strength_index

from . import services as S
from .models import Deck, Ledger, Match, Player, SandboxDeck

GameError = S.GameError
MAX_DECKS = 30


def parse(data) -> object:
    """JSON do retrato → Lineup validado pelo motor. Qualquer problema vira GameError com a mensagem do motor."""
    if not isinstance(data, dict):
        raise GameError("Deck do sandbox inválido")
    try:
        lu = lineup_from_json(data)
        S.catalog().validate_lineup(lu)
    except (CatalogError, ValueError) as e:
        raise GameError(f"Deck do sandbox inválido: {e}") from e
    except (KeyError, TypeError, IndexError) as e:
        raise GameError(f"Deck do sandbox incompleto: {e}") from e
    return lu


def normalized(data) -> dict:
    """Valida e devolve o JSON canônico (o que é gravado e exportado)."""
    return lineup_to_json(parse(data))


def deck_json(d: SandboxDeck) -> dict:
    return {"id": d.pk, "name": d.name, "deck": d.deck, "updated": d.updated.isoformat()}


@transaction.atomic
def save(p: Player, name: str, data, deck_id: int | None = None) -> SandboxDeck:
    deck = normalized(data)
    if deck_id:
        d = SandboxDeck.objects.filter(pk=deck_id, owner=p).first()
        if d is None:
            raise GameError("Deck do sandbox inexistente")
    else:
        if SandboxDeck.objects.filter(owner=p).count() >= MAX_DECKS:
            raise GameError(f"Limite de {MAX_DECKS} decks no sandbox")
        d = SandboxDeck(owner=p)
    d.name, d.deck = (name or "Sandbox")[:60], deck
    d.save()
    return d


def get(p: Player, deck_id: int) -> SandboxDeck:
    d = SandboxDeck.objects.filter(pk=deck_id, owner=p).first()
    if d is None:
        raise GameError("Deck do sandbox inexistente")
    return d


# --- atalhos (devolvem o JSON; quem chama decide salvar) ---------------------------------------------------

def from_real_deck(p: Player, deck_id: int) -> dict:
    deck = Deck.objects.filter(pk=deck_id, owner=p).first()
    if deck is None:
        raise GameError("Deck inexistente")
    lu, _ = S._lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    return lineup_to_json(lu)


def from_bot(stage: int) -> dict:
    if not 1 <= stage <= pve.STAGE_COUNT:
        raise GameError("Etapa inexistente")
    return lineup_to_json(pve.stage_bot(S.catalog(), stage))


def autofill(rarity: str, tactic: str = "balanced") -> dict:
    """"Preencher pelo motor" com o catálogo inteiro numa raridade (uma cópia de cada carta)."""
    if rarity not in R.RARITIES:
        raise GameError("Raridade inválida")
    if tactic not in R.TACTICS:
        raise GameError("Tática inválida")
    cat = S.catalog()
    dur = R.RARITY_DURABILITY[rarity]
    cards = ([("pro", i, rarity, None) for i in sorted(cat.pros)] + [("hero", i, rarity, None) for i in sorted(cat.heroes)]
             + [("team", i, rarity, None) for i in sorted(cat.teams)] + [("item", i, rarity, dur) for i in sorted(cat.items)])
    lu, _ = pve.autofill(cat, cards, tactic)
    return lineup_to_json(lu)


# --- prévia e partida --------------------------------------------------------------------------------------

def preview(data, with_index: bool = False) -> dict:
    lu = parse(data)
    cat = S.catalog()
    lanes = {}
    for sl in lu.slots:
        _, label = synergy(cat, sl)
        lanes[sl.position] = {"sinergia": label,
                              "poder": {ph: round(slot_power(cat, lu, sl, ph).pw, 1) for ph in R.PHASES}}
    out = {"poder_efetivo": round(effective_power(cat, lu), 1), "potenciais": card_potentials(cat, lu),
           "build": forecast_build(cat, lu), "lanes": lanes}
    if with_index:                                         # ~0,5 s: só quando pedido
        out["index"] = strength_index(cat, lu)
    return out


def _side(p: Player, spec: dict, allow: tuple[str, ...]) -> tuple[object, str]:
    """Lado da partida: {"sandbox": id} | {"deck": id} (deck real) | {"bot": etapa} | {"json": retrato}."""
    if not isinstance(spec, dict) or len(spec) != 1:
        raise GameError("Lado da partida inválido")
    (kind, value), = spec.items()
    if kind not in allow:
        raise GameError(f"Lado da partida não aceita {kind}")
    if kind == "sandbox":
        d = get(p, int(value))
        return parse(d.deck), d.name
    if kind == "deck":
        return lineup_from_json(from_real_deck(p, int(value))), "deck real"
    if kind == "bot":
        stage = int(value)
        return lineup_from_json(from_bot(stage)), f"bot da etapa {stage}"
    return parse(value), "deck colado"


@transaction.atomic
def battle(player_id: int, a: dict, b: dict, seed: int | None = None, no_variance: bool = False) -> Match:
    """Partida de teste (PLAN-011 §3): A = sandbox ou deck real; B = bot de qualquer etapa ou outro deck do
    sandbox (espelho). Seed fixa opcional; `no_variance` desliga a rolagem de ±10%."""
    p = S._locked(player_id)
    lu_a, name_a = _side(p, a, ("sandbox", "deck", "json"))
    lu_b, name_b = _side(p, b, ("bot", "sandbox", "json"))
    if no_variance:
        seed = None
    elif seed is None:
        seed = S._rng.randrange(1 << 31)
    elif not 0 <= int(seed) < (1 << 63):
        raise GameError("Seed inválida")
    res = play_match(S.catalog(), lu_a, lu_b, seed=None if seed is None else int(seed), trace=True)
    won = res.winner == "A"
    replay = {**res.replay(), "playtest": {"a": lineup_to_json(lu_a), "b": lineup_to_json(lu_b),
                                           "a_name": name_a, "b_name": name_b, "no_variance": no_variance}}
    Ledger.objects.create(player=p, action="playtest_match", points_after=p.points, fragments_after=p.fragments,
                          detail={"mode": "playtest", "seed": seed, "won": won, "no_variance": no_variance})
    return Match.objects.create(owner=p, deck=None, mode="playtest", opponent=f"{name_a} × {name_b}"[:80],
                                seed=0 if seed is None else int(seed), won=won, reason=res.reason,
                                ended_phase=res.ended_phase, log=res.log, replay=replay,
                                rewards={"casual": True, "no_variance": no_variance}, casual=True, trace=res.trace)
