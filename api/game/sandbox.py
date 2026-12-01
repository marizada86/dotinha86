"""Sandbox do playtester, PT2 (PLAN-DOTA86-011 Â§2â€“Â§3, SPEC-DOTA86-012).

O deck do sandbox Ã© um retrato (`dota86.snapshot`, v1): ids do catÃ¡logo com raridade, nÃ­vel e durabilidade
escolhidos Ã  mÃ£o. Ele vira `Lineup` direto e passa pelas mesmas regras de montagem do motor
(`catalog.validate_lineup`, Q5). Nada aqui cria carta, move moeda ou mexe em ranking e progresso (PS2): a partida Ã©
casual e sÃ³ grava o trace e um Ledger `playtest_match` de auditoria.

Exportar e importar usam o mesmo JSON do retrato.
"""
from __future__ import annotations

import hashlib
import statistics
from collections import Counter
from functools import lru_cache
from pathlib import Path

from django.db import transaction
from django.utils import timezone

import dota86
from dota86 import economy as E
from dota86 import pve
from dota86 import rules as R
from dota86.catalog import DEFAULT_SEED as CAT_DIR
from dota86.catalog import CatalogError
from dota86.forecast import card_potentials, forecast_build
from dota86.match import play_match
from dota86.power import effective_power, slot_power, synergy
from dota86.snapshot import lineup_from_json, lineup_to_json
from dota86.strength import strength_index

from . import services as S
from .models import Deck, Ledger, Match, Player, PlaytestBatch, SandboxDeck

GameError = S.GameError
MAX_DECKS = 30


def parse(data) -> object:
    """JSON do retrato â†’ Lineup validado pelo motor. Qualquer problema vira GameError com a mensagem do motor."""
    if not isinstance(data, dict):
        raise GameError("Deck do sandbox invÃ¡lido")
    try:
        lu = lineup_from_json(data)
        S.catalog().validate_lineup(lu)
    except (CatalogError, ValueError) as e:
        raise GameError(f"Deck do sandbox invÃ¡lido: {e}") from e
    except (KeyError, TypeError, IndexError) as e:
        raise GameError(f"Deck do sandbox incompleto: {e}") from e
    return lu


def normalized(data) -> dict:
    """Valida e devolve o JSON canÃ´nico (o que Ã© gravado e exportado)."""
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
    """"Preencher pelo motor" com o catÃ¡logo inteiro numa raridade (uma cÃ³pia de cada carta)."""
    if rarity not in R.RARITIES:
        raise GameError("Raridade invÃ¡lida")
    if tactic not in R.TACTICS:
        raise GameError("TÃ¡tica invÃ¡lida")
    cat = S.catalog()
    dur = R.RARITY_DURABILITY[rarity]
    cards = ([("pro", i, rarity, None) for i in sorted(cat.pros)] + [("hero", i, rarity, None) for i in sorted(cat.heroes)]
             + [("team", i, rarity, None) for i in sorted(cat.teams)] + [("item", i, rarity, dur) for i in sorted(cat.items)])
    lu, _ = pve.autofill(cat, cards, tactic)
    return lineup_to_json(lu)


# --- prÃ©via e partida --------------------------------------------------------------------------------------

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
    if with_index:                                         # ~0,5 s: sÃ³ quando pedido
        out["index"] = strength_index(cat, lu)
    return out


def _side(p: Player, spec: dict, allow: tuple[str, ...]) -> tuple[object, str]:
    """Lado da partida: {"sandbox": id} | {"deck": id} (deck real) | {"bot": etapa} | {"json": retrato}."""
    if not isinstance(spec, dict) or len(spec) != 1:
        raise GameError("Lado da partida invÃ¡lido")
    (kind, value), = spec.items()
    if kind not in allow:
        raise GameError(f"Lado da partida nÃ£o aceita {kind}")
    if kind == "sandbox":
        d = get(p, int(value))
        return parse(d.deck), d.name
    if kind == "deck":
        return lineup_from_json(from_real_deck(p, int(value))), "deck real"
    if kind == "bot":
        stage = int(value)
        return lineup_from_json(from_bot(stage)), f"bot da etapa {stage}"
    return parse(value), "deck colado"


def _stage_of(spec: dict) -> int | None:
    """Etapa do bot quando o lado B Ã© {"bot": etapa} (para o "teria ganho")."""
    return int(spec["bot"]) if isinstance(spec, dict) and "bot" in spec else None


@lru_cache(maxsize=1)
def versions() -> dict:
    """VersÃ£o do motor e do catÃ¡logo para o pacote de reproduÃ§Ã£o (PT4): hash curto do cÃ³digo do motor e dos JSON do
    catÃ¡logo. Duas partidas com o mesmo par de hashes, os mesmos decks e a mesma seed dÃ£o o mesmo log."""
    def digest(files) -> str:
        h = hashlib.sha256()
        for f in sorted(files):
            h.update(f.name.encode()); h.update(f.read_bytes())
        return h.hexdigest()[:12]
    eng = Path(dota86.__file__).resolve().parent
    return {"engine": digest(eng.glob("*.py")), "catalog": digest(CAT_DIR.glob("*.json"))}


def _would_get(p: Player, stage: int, won: bool, res) -> dict:
    """O que a partida contra o bot da etapa pagaria numa conta normal (mesma conta do PvE casual, PLAN-011 Â§1)."""
    pay = S._payout(p, won, res)
    would = {"points": pay["points"], "fragments": pay["fragments"], "pro_xp": pay["pro_xp"],
             "full_reward": pay["full_reward"]}
    circuit = pve.stage_info(stage)[0]
    if won and stage == p.pve_cleared + 1:
        fm = E.VIP_FIRST_CLEAR_MULT if pay["vip"] else 1.0
        would["first_clear"] = dict(zip(("points", "fragments"), (round(x * fm) for x in E.PVE_FIRST_CLEAR[circuit.id])))
        if pve.is_circuit_final(stage):
            chests, cf = E.PVE_CIRCUIT_CLEAR[circuit.id]
            would["circuit_clear"] = {"circuit": circuit.name, "chests": chests, "fragments": cf}
    return would


def _seed(seed, no_variance: bool = False) -> int | None:
    if no_variance:
        return None
    if seed is None:
        return S._rng.randrange(1 << 31)
    if not 0 <= int(seed) < (1 << 63):
        raise GameError("Seed invÃ¡lida")
    return int(seed)


def _play(p: Player, lu_a, lu_b, name_a: str, name_b: str, seed: int | None, no_variance: bool,
          stage: int | None, batch: int | None = None) -> Match:
    res = play_match(S.catalog(), lu_a, lu_b, seed=seed, trace=True)
    won = res.winner == "A"
    replay = {**res.replay(), "playtest": {"a": lineup_to_json(lu_a), "b": lineup_to_json(lu_b),
                                           "a_name": name_a, "b_name": name_b, "no_variance": no_variance,
                                           "stage": stage, "batch": batch, "versions": versions()}}
    rewards = {"casual": True, "no_variance": no_variance}
    if stage:
        rewards["would_get"] = _would_get(p, stage, won, res)
    Ledger.objects.create(player=p, action="playtest_match", points_after=p.points, fragments_after=p.fragments,
                          detail={"mode": "playtest", "seed": seed, "won": won, "no_variance": no_variance,
                                  "batch": batch})
    return Match.objects.create(owner=p, deck=None, mode="playtest", opponent=f"{name_a} Ã— {name_b}"[:80],
                                seed=0 if seed is None else seed, won=won, reason=res.reason,
                                ended_phase=res.ended_phase, log=res.log, replay=replay,
                                rewards=rewards, casual=True, trace=res.trace)


@transaction.atomic
def battle(player_id: int, a: dict, b: dict, seed: int | None = None, no_variance: bool = False) -> Match:
    """Partida de teste (PLAN-011 Â§3): A = sandbox ou deck real; B = bot de qualquer etapa ou outro deck do
    sandbox (espelho). Seed fixa opcional; `no_variance` desliga a rolagem de Â±10%. Contra bot, traz o
    "teria ganho" (PT4)."""
    p = S._locked(player_id)
    lu_a, name_a = _side(p, a, ("sandbox", "deck", "json"))
    lu_b, name_b = _side(p, b, ("bot", "sandbox", "json"))
    return _play(p, lu_a, lu_b, name_a, name_b, _seed(seed, no_variance), no_variance, _stage_of(b))


# --- lote (PT4) ----------------------------------------------------------------------------------------------

BATCH_SIZES = (50, 200, 1000)
BATCH_DAILY = 5000          # partidas de lote por conta por dia (PLAN-011 Â§3)


def batch_used_today(p: Player) -> int:
    return sum(PlaytestBatch.objects.filter(owner=p, created__date=timezone.localdate()).values_list("n", flat=True))


def summarize(results: list) -> dict:
    """Agregado do lote. `results`: [(seed, MatchResult)]. Barra positiva = A empurrando (rumo ao trono de B)."""
    n = len(results)
    wins = sum(r.winner == "A" for _, r in results)
    bars = {ph: [r.bar_after_phase[ph] for _, r in results if ph in r.bar_after_phase] for ph in R.PHASES}
    return {
        "n": n, "wins": wins, "win_rate": round(wins / n, 4) if n else 0.0,
        "reasons": dict(Counter(r.reason for _, r in results)),
        "ended_phase": dict(Counter(r.ended_phase for _, r in results)),
        "bar_by_phase": {ph: {"mean": round(statistics.fmean(v), 2), "n": len(v)} for ph, v in bars.items() if v},
        "matches": [[s, int(r.winner == "A"), r.reason, r.ended_phase] for s, r in results],
    }


@transaction.atomic
def batch(player_id: int, a: dict, b: dict, n: int, seed0: int | None = None) -> PlaytestBatch:
    """Simular N partidas com seeds seguidas (PLAN-011 Â§3): o `pve_sim` dentro do site. Roda na prÃ³pria requisiÃ§Ã£o
    (1000 partidas â‰ˆ 1â€“3 s); a trava da conta garante um lote por vez. Nada vira partida atÃ© ser aberto."""
    if n not in BATCH_SIZES:
        raise GameError(f"Lote de {', '.join(map(str, BATCH_SIZES))} partidas")
    p = S._locked(player_id)
    used = batch_used_today(p)
    if used + n > BATCH_DAILY:
        raise GameError(f"Limite de {BATCH_DAILY} partidas de lote por dia (restam {BATCH_DAILY - used})")
    seed0 = _seed(seed0)
    if seed0 + n >= (1 << 63):
        raise GameError("Seed invÃ¡lida")
    lu_a, name_a = _side(p, a, ("sandbox", "deck", "json"))
    lu_b, name_b = _side(p, b, ("bot", "sandbox", "json"))
    cat = S.catalog()
    results = [(s, play_match(cat, lu_a, lu_b, seed=s)) for s in range(seed0, seed0 + n)]
    bt = PlaytestBatch.objects.create(owner=p, a=lineup_to_json(lu_a), b=lineup_to_json(lu_b), a_name=name_a[:60],
                                      b_name=name_b[:60], stage=_stage_of(b), n=n, seed0=seed0,
                                      summary=summarize(results), versions=versions())
    Ledger.objects.create(player=p, action="playtest_batch", points_after=p.points, fragments_after=p.fragments,
                          detail={"batch": bt.pk, "n": n, "seed0": seed0, "wins": bt.summary["wins"]})
    return bt


def batch_json(bt: PlaytestBatch, with_matches: bool = True) -> dict:
    """Detalhe do lote. Na listagem (`with_matches=False`) saem a lista de partidas e os decks."""
    s = dict(bt.summary)
    out = {"id": bt.pk, "a_name": bt.a_name, "b_name": bt.b_name, "stage": bt.stage, "n": bt.n, "seed0": bt.seed0,
           "summary": s, "versions": bt.versions, "created": bt.created.isoformat()}
    if with_matches:
        out["a"], out["b"] = bt.a, bt.b
    else:
        s.pop("matches", None)
    return out


@transaction.atomic
def open_batch_match(player_id: int, batch_id: int, seed: int) -> Match:
    """Abre uma partida do lote: recalcula com os decks guardados no lote e a seed (com trace e console)."""
    p = S._locked(player_id)
    bt = PlaytestBatch.objects.filter(pk=batch_id, owner=p).first()
    if bt is None:
        raise GameError("Lote inexistente")
    if not bt.seed0 <= int(seed) < bt.seed0 + bt.n:
        raise GameError("Seed fora do lote")
    return _play(p, parse(bt.a), parse(bt.b), bt.a_name, bt.b_name, int(seed), False, bt.stage, batch=bt.pk)


# --- ferramentas da conta (PT4, PLAN-011 Â§5): sem crÃ©dito de moeda, sempre com Ledger ------------------------

@transaction.atomic
def reset_day(player_id: int) -> dict:
    """Zera os limites do dia (baÃºs, avulsas, grÃ¡tis, forja, partidas com recompensa cheia)."""
    p = S._locked(player_id)
    fields = ("full_reward_matches", "chests_bought", "singles_bought", "free_chests_claimed", "forges_today")
    before = {f: getattr(p, f) for f in fields}
    for f in fields:
        setattr(p, f, 0)
    p.save(update_fields=[*fields, "day"])
    Ledger.objects.create(player=p, action="playtest_reset", points_after=p.points, fragments_after=p.fragments,
                          detail={"before": before})
    return {"before": before}


@transaction.atomic
def set_stage(player_id: int, cleared: int) -> dict:
    """Define as etapas vencidas do circuito (`pve_cleared`), para testar uma etapa sem rejogar as anteriores. NÃ£o
    paga a primeira vitÃ³ria nem os baÃºs das etapas puladas."""
    if not 0 <= int(cleared) <= pve.STAGE_COUNT:
        raise GameError(f"Etapa entre 0 e {pve.STAGE_COUNT}")
    p = S._locked(player_id)
    before = p.pve_cleared
    p.pve_cleared = int(cleared)
    p.save(update_fields=["pve_cleared", "day"])
    Ledger.objects.create(player=p, action="playtest_stage", points_after=p.points, fragments_after=p.fragments,
                          detail={"from": before, "to": p.pve_cleared})
    return {"from": before, "to": p.pve_cleared}
