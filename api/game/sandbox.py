"""Sandbox do playtester, PT2 (PLAN-DOTA86-011 §2–§3, SPEC-DOTA86-012).

O deck do sandbox é um retrato (`dota86.snapshot`, v1): ids do catálogo com raridade, nível e durabilidade
escolhidos à mão. Ele vira `Lineup` direto e passa pelas mesmas regras de montagem do motor
(`catalog.validate_lineup`, Q5). Nada aqui cria carta, move moeda ou mexe em ranking e progresso (PS2): a partida é
casual e só grava o trace e um Ledger `playtest_match` de auditoria.

Exportar e importar usam o mesmo JSON do retrato.
"""
from __future__ import annotations

import statistics
import uuid
from collections import Counter
from datetime import timedelta
from django.db.models import Q

from django.db import transaction
from django.utils import timezone

from dota86 import economy as E
from dota86 import fingerprint
from dota86 import pve
from dota86 import rules as R
from dota86.catalog import CatalogError
from dota86.forecast import build_sequence, card_potentials, forecast_build
from dota86.match import play_match
from dota86.power import effective_power, slot_power, synergy
from dota86.snapshot import lineup_from_json, lineup_to_json
from dota86.strength import strength_index

from . import pvp
from . import services as S
from .models import (Achievement, Auction, AuctionBid, Card, DailyActivity, Deck, DefenseDeck, ItemDiscovery, Ledger,
                     Match, Player, PlaytestBatch, Rating, SandboxDeck, SetClaim, Trade, TradeCard, WalletIntent,
                     WheelState)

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
    if cat.combat_v2:
        out["sequencia"] = {s.position: build_sequence(cat, s) for s in lu.slots}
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
    if kind == "defense":
        d = _defense(p, int(value))
        return parse(d.snapshot), f"defesa de {pvp.display_name(d.player)}"
    return parse(value), "deck colado"


# --- defesas reais como lado B (PT5b, PLAN-011 §3): só leitura do retrato congelado ------------------------

def _defense(p: Player, player_id: int) -> DefenseDeck:
    """Defesa ativa de um não-playtester (a mesma regra da busca do PvP). Nada do defensor é alterado."""
    if player_id == p.pk or player_id not in dict(pvp._candidates(p)):
        raise GameError("Defesa indisponível")
    return DefenseDeck.objects.select_related("player__user").get(player_id=player_id)


MAX_DEFENSES = 50


def defenses(p: Player, a: dict | None = None) -> dict:
    """Defesas que podem ser lado B: ativas, de não-playtesters. Com `a` (lado A), ordenadas pela distância ao índice
    de força dele; sem `a`, do índice mais alto para o mais baixo. Até MAX_DEFENSES."""
    cands = pvp._candidates(p)
    my_index = None
    if a:
        lu, _ = _side(p, a, ("sandbox", "deck", "json"))
        my_index = strength_index(S.catalog(), lu)
        cands.sort(key=lambda c: (abs(c[1] - my_index), c[0]))
    else:
        cands.sort(key=lambda c: (-c[1], c[0]))
    rows = {d.player_id: d for d in DefenseDeck.objects.filter(player_id__in=[c[0] for c in cands[:MAX_DEFENSES]])
            .select_related("player__user")}
    out = [{"id": pid, "name": pvp.display_name(rows[pid].player), "index": round(idx, 2),
            **pvp._summary(lineup_from_json(rows[pid].snapshot))} for pid, idx in cands[:MAX_DEFENSES]]
    return {"defenses": out, "index": None if my_index is None else round(my_index, 2)}


def _stage_of(spec: dict) -> int | None:
    """Etapa do bot quando o lado B é {"bot": etapa} (para o "teria ganho")."""
    return int(spec["bot"]) if isinstance(spec, dict) and "bot" in spec else None


def versions() -> dict:
    """Versão do motor e do catálogo para o pacote de reprodução (PT4). Duas partidas com o mesmo par de hashes, os
    mesmos decks e a mesma seed dão o mesmo log. A conta mora no motor (`dota86.fingerprint`)."""
    return fingerprint.versions()


def _would_get(p: Player, stage: int, won: bool, res) -> dict:
    """O que a partida contra o bot da etapa pagaria numa conta normal (mesma conta do PvE casual, PLAN-011 §1)."""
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
        raise GameError("Seed inválida")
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
    return Match.objects.create(owner=p, deck=None, mode="playtest", opponent=f"{name_a} × {name_b}"[:80],
                                seed=0 if seed is None else seed, won=won, reason=res.reason,
                                ended_phase=res.ended_phase, log=res.log, replay=replay,
                                rewards=rewards, casual=True, trace=res.trace)


@transaction.atomic
def battle(player_id: int, a: dict, b: dict, seed: int | None = None, no_variance: bool = False) -> Match:
    """Partida de teste (PLAN-011 §3): A = sandbox ou deck real; B = bot de qualquer etapa ou outro deck do
    sandbox (espelho). Seed fixa opcional; `no_variance` desliga a rolagem de ±10%. Contra bot, traz o
    "teria ganho" (PT4)."""
    p = S._locked(player_id)
    lu_a, name_a = _side(p, a, ("sandbox", "deck", "json"))
    lu_b, name_b = _side(p, b, ("bot", "sandbox", "json", "defense"))
    return _play(p, lu_a, lu_b, name_a, name_b, _seed(seed, no_variance), no_variance, _stage_of(b))


# --- lote (PT4) ----------------------------------------------------------------------------------------------

BATCH_SIZES = (50, 200, 1000)
BATCH_DAILY = 5000          # partidas de lote por conta por dia (PLAN-011 §3)


def batch_used_today(p: Player) -> int:
    return sum(PlaytestBatch.objects.filter(owner=p, created__date=timezone.localdate()).values_list("n", flat=True))


def summarize(results: list) -> dict:
    """Agregado do lote. `results`: [(seed, MatchResult)]. Barra positiva = A empurrando (rumo ao trono de B)."""
    n = len(results)
    wins = sum(r.winner == "A" for _, r in results)
    bars = {ph: [r.bar_after_phase[ph] for _, r in results if ph in r.bar_after_phase] for ph in R.MATCH_PHASES}
    return {
        "n": n, "wins": wins, "win_rate": round(wins / n, 4) if n else 0.0,
        "reasons": dict(Counter(r.reason for _, r in results)),
        "ended_phase": dict(Counter(r.ended_phase for _, r in results)),
        "bar_by_phase": {ph: {"mean": round(statistics.fmean(v), 2), "n": len(v)} for ph, v in bars.items() if v},
        "matches": [[s, int(r.winner == "A"), r.reason, r.ended_phase] for s, r in results],
    }


@transaction.atomic
def batch(player_id: int, a: dict, b: dict, n: int, seed0: int | None = None) -> PlaytestBatch:
    """Simular N partidas com seeds seguidas (PLAN-011 §3): o `pve_sim` dentro do site. Roda na própria requisição
    (1000 partidas ≈ 1–3 s); a trava da conta garante um lote por vez. Nada vira partida até ser aberto."""
    if n not in BATCH_SIZES:
        raise GameError(f"Lote de {', '.join(map(str, BATCH_SIZES))} partidas")
    p = S._locked(player_id)
    used = batch_used_today(p)
    if used + n > BATCH_DAILY:
        raise GameError(f"Limite de {BATCH_DAILY} partidas de lote por dia (restam {BATCH_DAILY - used})")
    seed0 = _seed(seed0)
    if seed0 + n >= (1 << 63):
        raise GameError("Seed inválida")
    lu_a, name_a = _side(p, a, ("sandbox", "deck", "json"))
    lu_b, name_b = _side(p, b, ("bot", "sandbox", "json", "defense"))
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


# --- ferramentas da conta (PT4, PLAN-011 §5): sem crédito de moeda, sempre com Ledger ------------------------

@transaction.atomic
def reset_day(player_id: int) -> dict:
    """Zera os limites do dia (baús, avulsas, grátis, forja, partidas com recompensa cheia)."""
    p = S._locked(player_id)
    fields = ("full_reward_matches", "chests_bought", "singles_bought", "free_chests_claimed", "forges_today")
    before = {f: getattr(p, f) for f in fields}
    for f in fields:
        setattr(p, f, 0)
    p.save(update_fields=[*fields, "day", "singles_window"])
    Ledger.objects.create(player=p, action="playtest_reset", points_after=p.points, fragments_after=p.fragments,
                          detail={"before": before})
    return {"before": before}


MAX_TEST_BALANCE = 2_147_483_647


def _parse_operation_id(value) -> uuid.UUID:
    try:
        return uuid.UUID(str(value))
    except (ValueError, TypeError, AttributeError):
        raise GameError("Identificador da operação inválido") from None


def _existing_operation(player: Player, operation_id: uuid.UUID, action: str, signature: dict) -> dict | None:
    row = Ledger.objects.filter(player=player, operation_id=operation_id).first()
    if row is None:
        return None
    if row.action != action or (row.detail or {}).get("signature") != signature:
        raise GameError("Este identificador já foi usado em outra operação")
    return (row.detail or {}).get("result", {})


def _reset_blocker(player: Player) -> str | None:
    cards = Card.objects.filter(owner=player)
    card_ids = cards.values_list("pk", flat=True)
    now = timezone.now()
    if cards.filter(Q(trade_listed=True) | Q(market_reserved=True)).exists():
        return "Retire suas cartas de ofertas e reservas do mercado antes de reiniciar."
    if TradeCard.objects.filter(card_pk__in=card_ids, trade__status=Trade.Status.PENDING,
                                trade__expires__gt=now).exists():
        return "Encerre suas trocas pendentes antes de reiniciar."
    if Auction.objects.filter(card__owner=player, status=Auction.Status.OPEN).exists():
        return "Encerre seus leilões ativos antes de reiniciar."
    if AuctionBid.objects.filter(bidder=player, auction__status=Auction.Status.OPEN).exists():
        return "Resolva seus lances em leilões ativos antes de reiniciar."
    if WalletIntent.objects.filter(player=player, state__in=("registered", "confirming", "pending_delivery")).exists():
        return "Aguarde suas compras pendentes serem concluídas antes de reiniciar."
    return None


@transaction.atomic
def reset_account(player_id: int, operation_value) -> dict:
    """Recomeça o estado local de jogo, preservando identidade, entitlement e Ledger histórico."""
    operation_id = _parse_operation_id(operation_value)
    p = Player.objects.select_for_update().get(pk=player_id)
    signature = {"kind": "account_reset", "version": 1}
    previous = _existing_operation(p, operation_id, "playtest_account_reset", signature)
    if previous is not None:
        return previous
    blocker = _reset_blocker(p)
    if blocker:
        raise GameError(blocker)

    before = {"points": p.points, "fragments": p.fragments, "generation": p.progress_generation}
    old_points, old_fragments = p.points, p.fragments

    Match.objects.filter(owner=p).delete()
    Deck.objects.filter(owner=p).delete()
    SandboxDeck.objects.filter(owner=p).delete()
    PlaytestBatch.objects.filter(owner=p).delete()
    Card.objects.filter(owner=p).delete()
    ItemDiscovery.objects.filter(player=p).delete()
    SetClaim.objects.filter(player=p).delete()
    Achievement.objects.filter(player=p).delete()
    DefenseDeck.objects.filter(player=p).delete()
    Rating.objects.filter(player=p).delete()
    WheelState.objects.filter(player=p).delete()
    DailyActivity.objects.filter(player=p).delete()

    p.points, p.fragments = E.STARTER_KIT_POINTS, E.STARTER_KIT_FRAGMENTS
    p.vip_trial_used = False
    p.day = None
    p.full_reward_matches = p.chests_bought = p.singles_bought = p.free_chests_claimed = p.forges_today = 0
    p.singles_window = 0
    p.pve_cleared = 0
    p.career_progress = S.new_player_career_progress()
    p.starter_chests_left = E.STARTER_CHESTS
    p.pity_epic = p.pity_legendary = 0
    p.guide = {}
    p.title = ""
    p.patch_seen = ""
    p.perks = []
    p.deck_slots = None
    p.decks_saved = 0
    p.auto_repair = None
    p.favorite_items = []
    p.progress_generation += 1
    p.save(update_fields=("points", "fragments", "vip_trial_used", "day", "full_reward_matches", "chests_bought",
                          "singles_bought", "singles_window", "free_chests_claimed", "forges_today", "pve_cleared",
                          "career_progress", "starter_chests_left", "pity_epic", "pity_legendary", "guide", "title",
                          "patch_seen", "perks", "deck_slots", "decks_saved", "auto_repair", "favorite_items",
                          "progress_generation"))
    result = {"reset": True, "points": p.points, "fragments": p.fragments,
              "starter_chests_left": p.starter_chests_left, "generation": p.progress_generation}
    Ledger.objects.create(player=p, action="playtest_account_reset", operation_id=operation_id,
                          points_delta=p.points - old_points, fragments_delta=p.fragments - old_fragments,
                          points_after=p.points, fragments_after=p.fragments,
                          detail={"signature": signature, "before": before, "result": result})
    return result


@transaction.atomic
def adjust_balance(player_id: int, operation_value, resource, delta, reason) -> dict:
    operation_id = _parse_operation_id(operation_value)
    if resource not in ("points", "fragments"):
        raise GameError("Escolha Pontos ou Fragmentos")
    if type(delta) is not int or delta == 0 or abs(delta) > MAX_TEST_BALANCE:
        raise GameError("O ajuste deve ser um número inteiro diferente de zero dentro do limite")
    if not isinstance(reason, str) or not reason.strip() or len(reason.strip()) > 200:
        raise GameError("Informe um motivo de até 200 caracteres")
    reason = reason.strip()
    p = Player.objects.select_for_update().get(pk=player_id)
    signature = {"kind": "balance_adjustment", "resource": resource, "delta": delta, "reason": reason}
    previous = _existing_operation(p, operation_id, "playtest_balance_adjustment", signature)
    if previous is not None:
        return previous
    before = {"points": p.points, "fragments": p.fragments}
    after = before[resource] + delta
    if not 0 <= after <= MAX_TEST_BALANCE:
        raise GameError(f"O saldo de {resource} deve ficar entre 0 e {MAX_TEST_BALANCE}")
    setattr(p, resource, after)
    p.save(update_fields=[resource])
    result = {"resource": resource, "delta": delta, "points": p.points, "fragments": p.fragments}
    Ledger.objects.create(player=p, action="playtest_balance_adjustment", operation_id=operation_id,
                          points_delta=delta if resource == "points" else 0,
                          fragments_delta=delta if resource == "fragments" else 0,
                          points_after=p.points, fragments_after=p.fragments,
                          detail={"signature": signature, "before": before, "result": result})
    return result


@transaction.atomic
def set_stage(player_id: int, cleared: int) -> dict:
    """Define as etapas vencidas do circuito (`pve_cleared`), para testar uma etapa sem rejogar as anteriores. Não
    paga a primeira vitória nem os baús das etapas puladas."""
    if not 0 <= int(cleared) <= pve.STAGE_COUNT:
        raise GameError(f"Etapa entre 0 e {pve.STAGE_COUNT}")
    p = S._locked(player_id)
    before = p.pve_cleared
    p.pve_cleared = int(cleared)
    p.save(update_fields=["pve_cleared", "day"])
    Ledger.objects.create(player=p, action="playtest_stage", points_after=p.points, fragments_after=p.fragments,
                          detail={"from": before, "to": p.pve_cleared})
    return {"from": before, "to": p.pve_cleared}
