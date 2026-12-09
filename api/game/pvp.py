"""PvP assíncrono, M2.2 (SPEC-DOTA86-008 §3, §10–§12).

- Defesa: retrato congelado de um deck salvo (`dota86.snapshot`) com o índice de força (`dota86.strength`).
- Lista de oponentes: até 3 defesas pelo índice (±1,5 abrindo até ±3); bots do circuito completam a lista. A lista
  troca no máximo 1× por hora. Ficam fora: a própria defesa, defesas de playtester (Q9) e as de quem não joga há
  `PVP_IDLE_DAYS`.
- Partida: seed do servidor; o atacante gasta durabilidade (D13), a defesa não. Recompensa igual à do PvE e no mesmo
  limite diário. Ranking (Elo) só contra humanos da faixa, no máximo `PVP_RANKED_PER_DEFENDER` por dia contra o mesmo
  defensor. Defesa vencida em partida ranqueada paga Pontos pequenos ao defensor (até `PVP_DEFENSE_DAILY` por dia).
- Conta playtester (PLAN-DOTA86-011): o desafio é casual e não mexe no defensor (PT5).
- Trava (PLAN-DOTA86-013 D7): defesa, lista e partida exigem a conquista "Pronto para o Competitivo" (playtester entra).
Regras numéricas só em `dota86.economy` e `dota86.strength`.
"""
from __future__ import annotations

import json
import os
import tempfile
import threading
from collections import OrderedDict
from datetime import timedelta
from functools import lru_cache
from pathlib import Path

from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from dota86 import economy as E
from dota86 import fingerprint
from dota86 import pve
from dota86 import strength as ST
from dota86.match import play_match
from dota86.snapshot import lineup_from_json, lineup_to_json, snapshot_hash

from . import achievements as AC
from . import playtest
from . import services as S
from . import social
from .models import DefenseDeck, Deck, Ledger, Match, Player, Rating

GameError = S.GameError


# --- apoio -----------------------------------------------------------------------------------------------

def _rating(p: Player, lock: bool = False) -> Rating:
    r, _ = Rating.objects.get_or_create(player=p)
    if lock:
        r = Rating.objects.select_for_update().get(pk=r.pk)
    today = timezone.localdate()
    if r.day != today:
        r.day, r.defense_paid_today = today, 0
        r.save(update_fields=["day", "defense_paid_today"])
    return r


def display_name(p: Player) -> str:
    """Nome público: o login de dev, ou "Jogador N" nas contas Marizverso (o e-mail nunca aparece)."""
    if p.nick:                       # PLAN-DOTA86-022 N1: o nick escolhido; sem ele, o comportamento de antes
        return p.nick
    name = p.user.username
    return f"Jogador {p.pk}" if name.startswith("mz_") else name


# Índice dos bots: ~7 s de conta (20 bots × o circuito inteiro). Fica na memória do processo e num arquivo no diretório
# temporário, com nome pela impressão digital do motor e do catálogo (que inclui os bots): reiniciar a API lê o arquivo
# na hora, e qualquer mudança no motor ou nos bots gera um nome novo (e uma conta nova). Ver também `apps.py` (aquece
# o cache em segundo plano quando o servidor sobe).
BOT_INDEX_DIR = Path(tempfile.gettempdir())


def _bot_index_file() -> Path:
    v = fingerprint.versions()
    return BOT_INDEX_DIR / f"dota86-bot-index-{v['engine']}-{v['catalog']}.json"


@lru_cache(maxsize=1)
def bot_indexes() -> dict[int, float]:
    """Índice de força dos bots do circuito, por etapa (fixos para um mesmo motor e catálogo)."""
    f = _bot_index_file()
    try:
        data = {int(k): float(v) for k, v in json.loads(f.read_text(encoding="utf-8")).items()}
        if set(data) == set(range(1, pve.STAGE_COUNT + 1)):
            return data
    except (OSError, ValueError, AttributeError):
        pass                                        # sem arquivo ou arquivo estragado: refaz a conta
    cat = S.catalog()
    data = {n: ST.strength_index(cat, pve.stage_bot(cat, n)) for n in range(1, pve.STAGE_COUNT + 1)}
    try:                                            # grava inteiro ou nada (outro processo pode estar lendo)
        tmp = f.with_suffix(f".{os.getpid()}.tmp")
        tmp.write_text(json.dumps(data), encoding="utf-8")
        os.replace(tmp, f)
    except OSError:
        pass                                        # sem disco: fica só na memória
    return data


# Índice de um deck (PLAN-075): com o combate novo a conta leva ~10 s, então fica guardada por (motor+catálogo, retrato do
# deck). O índice não depende de desgaste nem de seed do servidor, só do retrato. Memória do processo + arquivo no diretório
# temporário (os dois processos do gunicorn e as subidas seguintes se aproveitam); qualquer mudança no motor ou nos bots
# troca a impressão digital e, com ela, o arquivo.
DECK_INDEX_MAX = 4000
_deck_index: OrderedDict = OrderedDict()
_deck_index_lock = threading.Lock()
_deck_index_loaded: str | None = None


def _deck_index_file() -> Path:
    v = fingerprint.versions()
    return BOT_INDEX_DIR / f"dota86-deck-index-{v['engine']}-{v['catalog']}.json"


def _deck_index_load(f: Path) -> None:
    global _deck_index_loaded
    if _deck_index_loaded == str(f):
        return
    _deck_index.clear()
    try:
        _deck_index.update({str(k): float(v) for k, v in json.loads(f.read_text(encoding="utf-8")).items()})
    except (OSError, ValueError, AttributeError):
        pass
    _deck_index_loaded = str(f)


def deck_index(cat, lineup) -> float:
    """Índice de força do deck, da memória quando o mesmo retrato já foi medido neste motor."""
    key = snapshot_hash(lineup_to_json(lineup))
    f = _deck_index_file()
    with _deck_index_lock:
        _deck_index_load(f)
        if key in _deck_index:
            _deck_index.move_to_end(key)
            return _deck_index[key]
    value = ST.strength_index(cat, lineup)                 # fora do trinco: são ~10 s de CPU
    with _deck_index_lock:
        _deck_index[key] = value
        while len(_deck_index) > DECK_INDEX_MAX:
            _deck_index.popitem(last=False)
        try:                                               # grava inteiro ou nada
            tmp = f.with_suffix(f".{os.getpid()}.tmp")
            tmp.write_text(json.dumps(_deck_index), encoding="utf-8")
            os.replace(tmp, f)
        except OSError:
            pass
    return value


def deck_index_clear() -> None:
    global _deck_index_loaded
    with _deck_index_lock:
        _deck_index.clear()
        _deck_index_loaded = None


def _summary(lu) -> dict:
    """O que o desafiante vê do oponente antes de desafiar: time, tática, heróis (SPEC-008 §3) e pro-players com
    nível (pedido do dono em 2026-12-07)."""
    return {"team": lu.team_id, "tactic": lu.tactic, "heroes": [s.hero_id for s in lu.slots], "pros": S.pros_of(lu)}


# --- defesa ----------------------------------------------------------------------------------------------

@transaction.atomic
def set_defense(player_id: int, deck_id: int) -> DefenseDeck:
    p = S._locked(player_id)
    AC.require_arena(p)
    deck = Deck.objects.filter(pk=deck_id, owner=p).first()
    if deck is None:
        raise GameError("Deck inexistente")
    lu, _ = S._lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    snap = lineup_to_json(lu)
    index = deck_index(S.catalog(), lu)
    d, _ = DefenseDeck.objects.update_or_create(player=p, defaults={
        "deck": deck, "snapshot": snap, "snapshot_hash": snapshot_hash(snap), "index": index,
        "market_card_ids": sorted(card_id for card_id in deck.card_ids() if card_id is not None)})
    Ledger.objects.create(player=p, action="pvp_defense_set", points_after=p.points, fragments_after=p.fragments,
                          detail={"deck": deck.pk, "index": index, "hash": d.snapshot_hash})
    return d


@transaction.atomic
def remove_defense(player_id: int) -> None:
    """Tira a defesa, a qualquer momento (PLAN-DOTA86-067 D5): as cartas voltam a lutar e o jogador sai da lista de
    oponentes. Sem defesa não faz nada."""
    p = S._locked(player_id)
    d = DefenseDeck.objects.filter(player=p).first()
    if d is None:
        return
    detail = {"deck": d.deck_id, "index": d.index, "hash": d.snapshot_hash}
    d.delete()
    Ledger.objects.create(player=p, action="pvp_defense_removed", points_after=p.points, fragments_after=p.fragments, detail=detail)


def defense_json(d: DefenseDeck | None) -> dict | None:
    if d is None:
        return None
    return {"deck": d.deck_id, "index": d.index, "hash": d.snapshot_hash, "updated": d.updated.isoformat(),
            **_summary(lineup_from_json(d.snapshot))}


def reindex_defenses() -> int:
    """Recalcula o índice das defesas gravadas (retrato congelado) e descarta as listas de oponentes, que guardam o
    índice antigo. Usado quando o motor muda a escala (SPEC-DOTA86-031)."""
    cat, n = S.catalog(), 0
    for d in DefenseDeck.objects.all().iterator():
        DefenseDeck.objects.filter(pk=d.pk).update(                      # update: não mexe em `updated` (inatividade)
            index=deck_index(cat, lineup_from_json(d.snapshot)))
        n += 1
    Rating.objects.update(offer={}, offer_at=None)
    return n


# --- lista de oponentes ----------------------------------------------------------------------------------

def _candidates(p: Player) -> list[tuple[int, float]]:
    cutoff = timezone.now() - timedelta(days=E.PVP_IDLE_DAYS)
    out = []
    qs = (DefenseDeck.objects.exclude(player=p).exclude(player__playtester=True).filter(player__user__is_active=True)
          .annotate(last_match=Max("player__matches__created", filter=None)))
    for d in qs:
        active = d.updated >= cutoff or (d.last_match is not None and d.last_match >= cutoff)
        if active:
            out.append((d.player_id, d.index))
    return out


@transaction.atomic
def opponents(player_id: int, deck_id: int | None, refresh: bool = False) -> dict:
    p = S._locked(player_id)
    AC.require_arena(p)
    r = _rating(p, lock=True)
    now = timezone.now()
    fresh = r.offer_at is not None and now - r.offer_at < timedelta(hours=E.PVP_OFFER_HOURS)
    if r.offer and not refresh:
        return {**r.offer, "next_refresh": (r.offer_at + timedelta(hours=E.PVP_OFFER_HOURS)).isoformat()}
    if r.offer and refresh and fresh:
        mins = int((r.offer_at + timedelta(hours=E.PVP_OFFER_HOURS) - now).total_seconds() // 60) + 1
        raise GameError(f"A lista de oponentes troca 1 vez por hora: nova lista em {mins} min")
    if not deck_id and not r.offer:
        return {"opponents": None}                     # ainda sem lista: a tela pede o deck e procura
    deck = Deck.objects.filter(pk=deck_id, owner=p).first() if deck_id else None
    if deck is None:
        raise GameError("Escolha o deck com que vai desafiar")
    cat = S.catalog()
    lu, _ = S._lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    my_index = deck_index(cat, lu)
    found = ST.find_opponents(my_index, _candidates(p), S._rng)
    entries = []
    defenses = {d.player_id: d for d in DefenseDeck.objects.filter(player_id__in=found["opponents"])
                .select_related("player__user")}
    for pid in found["opponents"]:
        d = defenses[pid]
        entries.append({"kind": "human", "id": pid, "name": display_name(d.player), "title": AC.title_of(d.player),
                        "founder": d.player.founder_since is not None,
                        "index": d.index,
                        "expected": round(ST.expected_win(my_index, d.index), 2), "ranked": True,
                        **_summary(lineup_from_json(d.snapshot))})
    bots = sorted(bot_indexes().items(), key=lambda kv: (abs(kv[1] - my_index), kv[0]))[:found["bots"]]
    for stage, idx in bots:
        bot = pve.stage_bot(cat, stage)
        entries.append({"kind": "bot", "id": stage, "name": bot.name, "index": idx,
                        "expected": round(ST.expected_win(my_index, idx), 2), "ranked": False, **_summary(bot)})
    r.offer = {"deck": deck.pk, "index": my_index, "band": found["band"], "opponents": entries}
    r.offer_at = now
    r.save(update_fields=["offer", "offer_at"])
    return {**r.offer, "next_refresh": (now + timedelta(hours=E.PVP_OFFER_HOURS)).isoformat()}


# --- partida ---------------------------------------------------------------------------------------------

def _ranked_today(p: Player, defender_id: int) -> int:
    today = timezone.localdate()
    return Match.objects.filter(owner=p, mode="pvp", casual=False, created__date=today,
                                replay__pvp__defender=defender_id, rewards__ranked=True).count()


@transaction.atomic
def battle(player_id: int, deck_id: int, kind: str, opp_id: int) -> Match:
    # trava os dois jogadores em ordem de id (evita impasse quando dois se desafiam ao mesmo tempo)
    human = kind == "human"
    AC.require_arena(Player.objects.get(pk=player_id))
    # o oponente precisa estar na lista vigente (conferido antes de travar o defensor)
    current = Rating.objects.filter(player_id=player_id).values_list("offer", flat=True).first() or {}
    if not any(o["kind"] == kind and o["id"] == opp_id for o in current.get("opponents", [])):
        raise GameError("Oponente fora da sua lista atual")
    order = sorted({player_id, opp_id}) if human else [player_id]
    locked = {pid: S._locked(pid) for pid in order}
    p = locked[player_id]
    r = _rating(p, lock=True)
    entry = next((o for o in r.offer.get("opponents", []) if o["kind"] == kind and o["id"] == opp_id), None)
    if entry is None:
        raise GameError("Oponente fora da sua lista atual")
    deck = Deck.objects.filter(pk=deck_id, owner=p).first()
    if deck is None:
        raise GameError("Deck inexistente")
    if not DefenseDeck.objects.filter(player=p).exists():      # só joga o Competitivo quem está defendendo (PLAN-DOTA86-067 D8)
        raise GameError("Ative uma defesa para jogar o Competitivo")
    cat = S.catalog()
    casual = playtest.is_casual(p)
    S.require_out_of_defense(p, deck.card_ids())
    repaired = 0 if casual else S.run_auto_repair(p, deck)
    lu, mapping = S._lineup(p, deck.tactic, deck.team_card_id, deck.slots)
    my_index = deck_index(cat, lu)
    if human:
        defense = DefenseDeck.objects.select_for_update().filter(player_id=opp_id).first()
        if defense is None:
            raise GameError("Este jogador não tem mais defesa")
        opp_lu, opp_index, opp_snap = lineup_from_json(defense.snapshot), defense.index, defense.snapshot
    else:
        opp_lu, opp_index = pve.stage_bot(cat, opp_id), bot_indexes()[opp_id]
        opp_snap = lineup_to_json(opp_lu)
    seed = S._rng.randrange(1 << 31)
    res = play_match(cat, lu, opp_lu, seed=seed, trace=casual)
    won = res.winner == "A"
    ranked = (human and not casual and abs(my_index - opp_index) <= ST.BAND_MAX
              and _ranked_today(p, opp_id) < E.PVP_RANKED_PER_DEFENDER)
    pvp = {"attacker": lineup_to_json(lu), "defender_snapshot": opp_snap, "attacker_index": my_index,
           "defender_index": opp_index, "defender": opp_id if human else None, "bot_stage": None if human else opp_id}
    replay = {**res.replay(), "pvp": pvp}

    if casual:   # PLAN-011 / PT5: não gasta, não paga, não mexe no ranking nem no defensor
        would = {k: v for k, v in S._payout(p, won, res).items() if k != "vip"}
        rewards = {"casual": True, "ranked": False, "would_get": would, "points": 0, "fragments": 0, "pro_xp": 0,
                   "full_reward": False, "worn_cards": [], "vip": p.is_subscriber}
        Ledger.objects.create(player=p, action="playtest_match", points_after=p.points, fragments_after=p.fragments,
                              detail={"seed": seed, "won": won, "mode": "pvp", "opponent": [kind, opp_id]})
        return Match.objects.create(owner=p, deck=deck, mode="pvp", opponent=entry["name"][:80], seed=seed, won=won,
                                    reason=res.reason, ended_phase=res.ended_phase, log=res.log, replay=replay,
                                    rewards=rewards, casual=True, trace=res.trace)

    worn = S._wear(res, mapping)                      # o atacante gasta (D13); a defesa é um retrato e não gasta
    pay = S._payout(p, won, res)
    rewards = S._apply_payout(p, deck, pay, worn, "pvp_reward", seed=seed, won=won, opponent=[kind, opp_id],
                              ranked=ranked)
    rewards["ranked"] = ranked
    if human:
        d_player = locked[opp_id]
        dr = _rating(d_player, lock=True)
        if ranked:
            before = r.rating
            r.rating = ST.rating_update(r.rating, my_index, opp_index, won)
            dr.rating = ST.rating_update(dr.rating, opp_index, my_index, not won)
            r.wins, r.losses = r.wins + won, r.losses + (not won)
            rewards["rating"] = {"before": before, "after": r.rating, "rank": ST.rank_name(r.rating)}
        if won:
            dr.defense_losses += 1
        else:
            dr.defense_wins += 1
            if ranked and dr.defense_paid_today < E.PVP_DEFENSE_DAILY:
                dr.defense_paid_today += 1
                S._move(d_player, "pvp_defense_reward", points=E.PVP_DEFENSE_WIN_POINTS, attacker=player_id, seed=seed)
        dr.save()
        defense.last_challenged = timezone.now()
        defense.save(update_fields=["last_challenged"])
    r.save()
    return Match.objects.create(owner=p, deck=deck, mode="pvp", opponent=entry["name"][:80], seed=seed, won=won,
                                reason=res.reason, ended_phase=res.ended_phase, log=res.log, replay=replay,
                                rewards=rewards)


# --- ranking ---------------------------------------------------------------------------------------------

def ranking(p: Player, top: int = 50) -> dict:
    qs = Rating.objects.filter(player__playtester=False, player__user__is_active=True).select_related("player__user").order_by("-rating", "pk")
    leaders = list(qs[:top])
    visible = set(social.visible_to(p, Player.objects.filter(pk__in=[x.player_id for x in leaders])).values_list("pk", flat=True))
    rows = []
    for i, x in enumerate(leaders, start=1):
        if x.player_id not in visible:
            rows.append({"pos": i, "name": "Perfil reservado", "hidden": True, "me": False})
            continue
        rows.append({"pos": i, "name": display_name(x.player), "title": AC.title_of(x.player),
                     "founder": x.player.founder_since is not None, "rating": x.rating, "rank": ST.rank_name(x.rating),
                     "wins": x.wins, "losses": x.losses, "me": x.player_id == p.pk, "profile_nick": x.player.nick or None})
    # playtester fica fora do ranking (PLAN-011 / PT5): sem posição, mesmo com um registro de Rating
    mine = None if p.playtester else Rating.objects.filter(player=p).first()
    me = None
    if mine:
        ahead = Rating.objects.filter(player__playtester=False, player__user__is_active=True, rating__gt=mine.rating).count()
        me = {"pos": ahead + 1, "rating": mine.rating, "rank": ST.rank_name(mine.rating), "wins": mine.wins,
              "losses": mine.losses, "defense_wins": mine.defense_wins, "defense_losses": mine.defense_losses}
    return {"top": rows, "me": me}
