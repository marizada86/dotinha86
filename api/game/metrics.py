"""Envelope de métricas agregadas `metrics/v1` (pedido da conversa do site; contrato em
D:/dev/marizverso.com/.atena/specs/SPEC-DASHBOARD-ESTATISTICAS-20261202/contract.md).

Só agregados: nenhum nick, e-mail, id de jogador ou conta sai daqui. `null` = sem fonte (nunca `0`).

Regras deste módulo
- Fora do produto: contas `Player.playtester`, partidas `casual` e ações do Ledger `playtest_*` e `marizetes_*`
  (as de teste aparecem só em `playtest_*`).
- Séries (valem para o dia) saem do banco com a data de cada registro e são recalculadas toda vez.
- Estados (coleção, ranking, guia, VIP…) não se reconstroem num dia fechado: o do dia corrente sai ao vivo; o de um dia
  fechado é congelado em `StateSnapshot` na 1ª consulta feita até 36 h depois da meia-noite (D5) e as seguintes
  devolvem a mesma foto. Passado esse prazo sem foto, os estados saem `null`.
- Supressão: nos mapas por segmento de conteúdo ou de estado (etapa, fase, motivo, tática, raridade, faixa de rating,
  tarefa do guia, ação do Ledger) uma contagem de 1 a 4 sai `null` e o mapa leva `"_suppressed": [chaves]`. Totais e
  mapas de totais do dia (`matches`, `funnel`, `chests_opened`, `wallet`, `vip_active`) e somas de moeda não são
  suprimidos. Zero continua zero.
- O endpoint só lê, com uma exceção: gravar a foto de estado do dia fechado (idempotente).
"""
from __future__ import annotations

import re
import statistics
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone as dt_timezone

from django.conf import settings
from django.db.migrations.recorder import MigrationRecorder
from django.db.models import Avg, Count, ExpressionWrapper, F, FloatField, Min, Q, Sum
from django.utils import timezone

from dota86 import pve
from dota86 import rules as R

from . import diamonds
from . import guide as G
from .models import (Achievement, Card, CharacterRequest, DailyActivity, Deck, DefenseDeck, Ledger, Match, Player,
                     PlaytestBatch, Rating, RequestVote, StateSnapshot, VipPurchase, WalletIntent)

SCHEMA_VERSION = 1
GAME_ID = "dota86"
TZ_NAME = "America/Sao_Paulo"
ENVS = ("dev", "staging", "prod")
MAX_BYTES = 64 * 1024
MAX_LEAVES = 256
DAY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
BUILD_RE = re.compile(r"^[A-Za-z0-9._-]{1,40}$")

SUPPRESS_BELOW = 5                                   # 1..4 vira null
SNAPSHOT_WINDOW = timedelta(hours=36)                # prazo para congelar o estado de um dia fechado
REASONS = ("throne", "bar", "pw", "tie_default")     # MatchResult.reason; outro valor → "other"
PHASES = ("early", "mid", "late")
RARITIES = ("common", "rare", "epic", "legendary")
RATING_BUCKETS = (("lt900", None, 900), ("900_999", 900, 1000), ("1000_1099", 1000, 1100),
                  ("1100_1199", 1100, 1200), ("gte1200", 1200, None))
# ações que não contam como o jogador ter jogado no dia (conta criada, cortesia)
NOT_ACTIVE_ACTIONS = ("starter_pack", "starter_kit", "vip_trial")

# chaves de estado (congeladas por dia, D5)
STATE_KEYS = ("guide_done", "decks_by_tactic", "cards_by_rarity", "durability_ratio_avg", "players_with_deck",
              "defense_decks", "rating_buckets", "pvp_defense_wins", "pvp_defense_losses", "vip_active",
              "playtester_players")


class BadDay(ValueError):
    pass


# --- dia, época, build ---------------------------------------------------------------------------------------

def parse_day(text: str | None) -> date:
    """AAAA-MM-DD estrito, no fuso do jogo, não posterior a hoje."""
    if not text or not DAY_RE.match(text):
        raise BadDay(text)
    try:
        day = date.fromisoformat(text)
    except ValueError as e:
        raise BadDay(text) from e
    if day > timezone.localdate():
        raise BadDay(text)
    return day


def data_epoch() -> str:
    """Menor `django_migrations.applied` (D2): muda quando o banco é recriado, não quando se atualiza o jogo."""
    first = MigrationRecorder.Migration.objects.aggregate(m=Min("applied"))["m"]
    first = first or timezone.now()
    return first.astimezone(dt_timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_id() -> str | None:
    raw = (settings.METRICS_BUILD_ID or "").strip()
    return raw if BUILD_RE.match(raw) else None


def day_bounds(day: date) -> tuple[datetime, datetime]:
    """[00:00, 24:00) do dia civil em America/Sao_Paulo, como datetimes com fuso."""
    tz = timezone.get_current_timezone()
    start = timezone.make_aware(datetime.combine(day, datetime.min.time()), tz)
    end = timezone.make_aware(datetime.combine(day + timedelta(days=1), datetime.min.time()), tz)
    return start, end


# --- ajudantes ------------------------------------------------------------------------------------------------

def suppress(counts: dict) -> dict:
    """Contagem 1..4 → null; o mapa lista as chaves suprimidas em `_suppressed`. Zero continua zero."""
    out, hidden = {}, []
    for k, v in counts.items():
        if v is not None and 0 < v < SUPPRESS_BELOW:
            out[k] = None
            hidden.append(k)
        else:
            out[k] = v
    if hidden:
        out["_suppressed"] = hidden
    return out


def _p50(values, digits: int = 1):
    values = list(values)
    return round(statistics.median(values), digits) if values else None


def _players():
    return Player.objects.filter(playtester=False)


def _ledger(start, end):
    """Movimentações do produto no intervalo (sem teste nem carteira)."""
    return (Ledger.objects.filter(created__gte=start, created__lt=end, player__playtester=False)
            .exclude(action__startswith="playtest_").exclude(action__startswith="marizetes_"))


def _matches(start, end):
    return Match.objects.filter(created__gte=start, created__lt=end, casual=False, owner__playtester=False)


def first_activity_day() -> date | None:
    return DailyActivity.objects.aggregate(d=Min("day"))["d"]


# --- Camada 0 -------------------------------------------------------------------------------------------------

def active_ids(d0: date, d1: date, first_day: date | None) -> set[int]:
    """Contas com ≥1 ação de jogador entre d0 e d1 (inclusive). Com a DailyActivity (D1) vale `actions ≥ 1`; antes dela
    (dias anteriores ao 1º registro) vale partida não casual ou movimentação do Ledger que não seja de conta nova,
    cortesia, teste ou carteira. `Deck.updated` fica de fora: só guarda a última edição e mudaria dias já fechados."""
    ids: set[int] = set()
    lo = max(d0, first_day) if first_day else None
    if first_day is None or d0 < first_day:
        hi = d1 if first_day is None else min(d1, first_day - timedelta(days=1))
        if d0 <= hi:
            start, _ = day_bounds(d0)
            _, end = day_bounds(hi)
            ids |= set(_matches(start, end).values_list("owner_id", flat=True))
            ids |= set(_ledger(start, end).exclude(action__in=NOT_ACTIVE_ACTIONS).values_list("player_id", flat=True))
    if first_day is not None and d1 >= first_day:
        ids |= set(DailyActivity.objects.filter(day__gte=lo, day__lte=d1, actions__gte=1, player__playtester=False)
                   .values_list("player_id", flat=True))
    return ids


def players_24h(day: date, now: datetime) -> int | None:
    """Contas distintas (sem playtester) com qualquer ação de jogador (`activity.is_action`) nas 24 h antes de `now`.
    Janela corrida: só existe para o dia corrente; num dia fechado é null."""
    if day != timezone.localdate(now):
        return None
    return (DailyActivity.objects.filter(last_action_at__gt=now - timedelta(hours=24), last_action_at__lte=now,
                                         player__playtester=False).values("player_id").distinct().count())


def layer0(day: date, first_day: date | None) -> dict:
    start, end = day_bounds(day)
    out = {
        "dau": len(active_ids(day, day, first_day)),
        "wau": len(active_ids(day - timedelta(days=6), day, first_day)),
        "mau": len(active_ids(day - timedelta(days=29), day, first_day)),
        "new_accounts": _players().filter(created__gte=start, created__lt=end).count(),
        "sessions": None, "session_minutes_p50": None,
        "errors": None,                                           # DEFERRED: respostas 5xx ficam no nginx
    }
    if first_day is not None and day >= first_day:
        rows = list(DailyActivity.objects.filter(day=day, player__playtester=False)
                    .values_list("sessions", "active_seconds"))
        out["sessions"] = sum(s for s, _ in rows)
        out["session_minutes_p50"] = _p50(a / s / 60 for s, a in rows if s)     # tempo ativo médio por sessão de cada conta
    return out


# --- funil de coorte ------------------------------------------------------------------------------------------

def _active_until_win(players: dict[int, tuple], wins: dict[int, datetime], first_day: date) -> list[float]:
    """Minutos de jogo ativo até a 1ª vitória no PvE (aproximação): soma o tempo ativo dos dias anteriores ao da
    vitória e, no dia dela, a parte proporcional ao horário. Só contas criadas depois da DailyActivity existir."""
    by_player = defaultdict(list)
    for pid, d, first, last, act in (DailyActivity.objects.filter(player_id__in=list(wins))
                                     .values_list("player_id", "day", "first_at", "last_at", "active_seconds")):
        by_player[pid].append((d, first, last, act))
    out = []
    for pid, won_at in wins.items():
        if timezone.localdate(players[pid][1]) < first_day:
            continue
        won_day, secs = timezone.localdate(won_at), 0.0
        for d, first, last, act in by_player.get(pid, []):
            if d < won_day:
                secs += act
            elif d == won_day and last > first:
                secs += act * min(1.0, max(0.0, (won_at - first).total_seconds() / (last - first).total_seconds()))
        out.append(secs / 60)
    return out


def funnel(day: date, first_day: date | None) -> dict:
    """Contas criadas no dia `day` que já chegaram a cada passo (a coorte amadurece: o site reenvia D-1…D-7)."""
    start, end = day_bounds(day)
    cohort = {pid: (pid, created) for pid, created in
              _players().filter(created__gte=start, created__lt=end).values_list("pk", "created")}
    ids = list(cohort)
    nm = Match.objects.filter(owner_id__in=ids, casual=False)

    def distinct(qs, field):
        return qs.values(field).distinct().count()

    wins = dict(nm.filter(mode="pve", won=True).values("owner_id").annotate(t=Min("created")).values_list("owner_id", "t"))
    fn = {
        "cohort": len(ids),
        "starter_opened": distinct(Ledger.objects.filter(player_id__in=ids, action="chest_starter"), "player_id"),
        "deck_saved": distinct(Deck.objects.filter(owner_id__in=ids), "owner_id"),
        "first_battle": distinct(nm, "owner_id"),
        "first_pve_win": len(wins),
        "amateur_closed": distinct(Ledger.objects.filter(player_id__in=ids, action="vip_trial"), "player_id"),
        "arena_first_match": distinct(nm.filter(mode="pvp"), "owner_id"),
    }
    clock = _p50((t - cohort[pid][1]).total_seconds() / 60 for pid, t in wins.items())
    active = None
    if first_day is not None and wins:
        active = _p50(_active_until_win(cohort, wins, first_day))
    return {"funnel": fn, "time_to_first_pve_win_p50": clock, "time_to_first_pve_win_active_p50": active}


# --- combate, economia, comunidade ----------------------------------------------------------------------------

def _ended_phases(found: dict) -> tuple:
    """O super-late só entra nas métricas com o combate novo ligado ou se já houver partida terminada nele."""
    return PHASES + (("superlate",) if R.COMBAT_V2 or found.get("superlate") else ())


def combat(day: date) -> dict:
    start, end = day_bounds(day)
    ms = _matches(start, end)
    pve_ms = ms.filter(mode="pve")
    n_pve = pve_ms.count()
    stages = {r["stage"]: r for r in pve_ms.values("stage").annotate(n=Count("id"), w=Count("id", filter=Q(won=True)))}
    phases = dict(ms.values("ended_phase").annotate(n=Count("id")).values_list("ended_phase", "n"))
    reasons = defaultdict(int)
    for reason, n in ms.values("reason").annotate(n=Count("id")).values_list("reason", "n"):
        reasons[reason if reason in REASONS else "other"] += n
    return {
        "matches": {"pve": n_pve, "pvp": ms.filter(mode="pvp").count()},
        "pve_win_rate": round(pve_ms.filter(won=True).count() / n_pve, 4) if n_pve else None,
        "pve_stage_matches": suppress({str(s): stages.get(s, {}).get("n", 0) for s in range(1, pve.STAGE_COUNT + 1)}),
        "pve_stage_wins": suppress({str(s): stages.get(s, {}).get("w", 0) for s in range(1, pve.STAGE_COUNT + 1)}),
        "matches_ended_phase": suppress({ph: phases.get(ph, 0) for ph in _ended_phases(phases)}),
        "matches_reason": suppress({**{r: reasons.get(r, 0) for r in REASONS}, "other": reasons.get("other", 0)}),
    }


# Conversões em Diamantes têm chaves próprias e não entram nas três primeiras (decisão D5 do site).
WALLET_KEYS = ("intents", "delivered", "void", "conversion_intents", "conversion_delivered", "conversion_void",
               "conversion_diamonds")


def economy(day: date) -> dict:
    start, end = day_bounds(day)
    qs = _ledger(start, end)
    agg = qs.aggregate(
        pc=Sum("points_delta", filter=Q(points_delta__gt=0)), ps=Sum("points_delta", filter=Q(points_delta__lt=0)),
        fc=Sum("fragments_delta", filter=Q(fragments_delta__gt=0)), fs=Sum("fragments_delta", filter=Q(fragments_delta__lt=0)))
    by_action = list(qs.values("action").annotate(n=Count("id"), p=Sum("points_delta"), f=Sum("fragments_delta")))
    count = {r["action"]: r["n"] for r in by_action}
    batch_pairs = sum(len((d or {}).get("pairs", [])) for d in qs.filter(action="fuse_batch").values_list("detail", flat=True))
    out = {
        "points_created": agg["pc"] or 0, "points_spent": -(agg["ps"] or 0),
        "fragments_created": agg["fc"] or 0, "fragments_spent": -(agg["fs"] or 0),
        "economy_by_action_points": {r["action"]: r["p"] for r in by_action if r["p"]},
        "economy_by_action_fragments": {r["action"]: r["f"] for r in by_action if r["f"]},
        "ledger_actions": suppress(count),
        "chests_opened": {"starter": count.get("chest_starter", 0), "paid": count.get("chest_paid", 0)},
        "forges": count.get("forge", 0),
        "fusions": count.get("fuse", 0) + batch_pairs,
        "repairs": count.get("repair", 0) + count.get("auto_repair", 0),
        "wallet": dict.fromkeys(WALLET_KEYS),
    }
    if settings.WALLET_ENABLED:
        wi = WalletIntent.objects.filter(created__gte=start, created__lt=end, player__playtester=False)
        buys, conv = wi.exclude(product=diamonds.PRODUCT), wi.filter(product=diamonds.PRODUCT)
        out["wallet"] = {
            "intents": buys.count(), "delivered": buys.filter(state="delivered").count(),
            "void": buys.filter(state="void").count(),
            "conversion_intents": conv.count(), "conversion_delivered": conv.filter(state="delivered").count(),
            "conversion_void": conv.filter(state__in=("void", "compensated")).count(),
            "conversion_diamonds": conv.filter(state="delivered").aggregate(n=Sum("quantity"))["n"] or 0,
        }
    return out


def community(day: date) -> dict:
    start, end = day_bounds(day)
    rng = {"created__gte": start, "created__lt": end}
    decided = list(CharacterRequest.objects.filter(decided_at__gte=start, decided_at__lt=end, requester__playtester=False)
                   .values_list("created", "decided_at"))
    return {
        "char_requests_new": CharacterRequest.objects.filter(requester__playtester=False, **rng).count(),
        "char_request_votes": RequestVote.objects.filter(player__playtester=False, **rng).count(),
        "char_requests_decided": len(decided),
        "char_request_decision_hours_p50": _p50((d - c).total_seconds() / 3600 for c, d in decided),
        "achievements_unlocked": Achievement.objects.filter(player__playtester=False, unlocked_at__gte=start,
                                                            unlocked_at__lt=end).count(),
    }


def playtest(day: date) -> dict:
    start, end = day_bounds(day)
    return {
        "playtest_batches": PlaytestBatch.objects.filter(created__gte=start, created__lt=end).count(),
        "playtest_matches": Match.objects.filter(created__gte=start, created__lt=end, casual=True).count(),
    }


# --- estado (congelado por dia, D5) ----------------------------------------------------------------------------

def compute_state(now: datetime) -> dict:
    prod = _players()
    cards = Card.objects.filter(owner__playtester=False)
    by_rarity = dict(cards.values("rarity").annotate(n=Count("id")).values_list("rarity", "n"))
    ratio = cards.filter(kind="item", durability_max__gt=0).aggregate(
        r=Avg(ExpressionWrapper(F("durability") * 1.0 / F("durability_max"), output_field=FloatField())))["r"]
    tactics = dict(Deck.objects.filter(owner__playtester=False).values("tactic").annotate(n=Count("id"))
                   .values_list("tactic", "n"))
    known = {t: tactics.get(t, 0) for t in R.TACTICS}
    known["other"] = sum(n for t, n in tactics.items() if t not in R.TACTICS)
    ratings = list(Rating.objects.filter(player__playtester=False).values_list("rating", flat=True))
    buckets = {name: sum((lo is None or r >= lo) and (hi is None or r < hi) for r in ratings)
               for name, lo, hi in RATING_BUCKETS}
    rr = Rating.objects.filter(player__playtester=False).aggregate(w=Sum("defense_wins"), l=Sum("defense_losses"))
    # VIP por origem (aproximada): admin = flag do admin; pago = há compra entregue; o resto ativo é cortesia
    active = prod.filter(Q(subscriber=True) | Q(subscriber_until__gt=now))
    bought = set(WalletIntent.objects.filter(state="delivered", product__startswith="dota86_vip")
                 .values_list("player_id", flat=True))
    # Dotinha+ comprado em Diamantes também conta (PLAN-DOTA86-073); não separa Diamante comprado de ganho
    bought |= set(VipPurchase.objects.filter(sandbox=False, sku__startswith="dota86_vip")
                  .values_list("player_id", flat=True))
    rest = active.filter(subscriber=False)
    paid = rest.filter(pk__in=bought).count()
    return {
        "guide_done": suppress(G.done_batch(prod)),
        "decks_by_tactic": suppress(known),
        "cards_by_rarity": suppress({r: by_rarity.get(r, 0) for r in RARITIES}),
        "durability_ratio_avg": round(ratio, 4) if ratio is not None else None,
        "players_with_deck": Deck.objects.filter(owner__playtester=False).values("owner_id").distinct().count(),
        "defense_decks": DefenseDeck.objects.filter(player__playtester=False).count(),
        "rating_buckets": suppress(buckets),
        "pvp_defense_wins": rr["w"] or 0, "pvp_defense_losses": rr["l"] or 0,
        "vip_active": {"paid": paid, "trial": rest.count() - paid, "admin": active.filter(subscriber=True).count()},
        "playtester_players": Player.objects.filter(playtester=True).count(),
    }


def state_for(day: date, now: datetime) -> dict:
    """Hoje: ao vivo. Dia fechado: a foto congelada; sem foto, congela agora se ainda está no prazo, senão `null`."""
    if day >= timezone.localdate(now):
        return compute_state(now)
    snap = StateSnapshot.objects.filter(day=day).first()
    if snap is None and now - day_bounds(day)[1] <= SNAPSHOT_WINDOW:
        snap, _ = StateSnapshot.objects.get_or_create(day=day, defaults={"data": compute_state(now), "taken_at": now})
    if snap is None:
        return dict.fromkeys(STATE_KEYS)
    return {k: snap.data.get(k) for k in STATE_KEYS}


# --- envelope -------------------------------------------------------------------------------------------------

def compute_metrics(day: date, now: datetime | None = None) -> dict:
    now = now or timezone.now()
    first_day = first_activity_day()
    m: dict = {}
    m.update(layer0(day, first_day))
    m["players_24h"] = players_24h(day, now)
    m.update(funnel(day, first_day))
    m.update(combat(day))
    m.update(economy(day))
    m.update(community(day))
    m.update(playtest(day))
    st = state_for(day, now)
    for k in STATE_KEYS:                              # a ordem das chaves não depende de jsonb
        m[k] = st.get(k)
    return m


def leaf_count(value) -> int:
    if isinstance(value, dict):
        return sum(leaf_count(v) for v in value.values())
    if isinstance(value, list):
        return len(value)
    return 1


def envelope(day: date, env: str, now: datetime | None = None) -> dict:
    now = now or timezone.now()
    out = {
        "schema_version": SCHEMA_VERSION,
        "game_id": GAME_ID,
        "env": env,
        "period": {"day": day.isoformat(), "tz": TZ_NAME},
    }
    bid = build_id()
    if bid:
        out["build_id"] = bid
    out["data_epoch"] = data_epoch()
    out["generated_at"] = now.astimezone(dt_timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if day == timezone.localdate(now):
        out["partial"] = True
    out["metrics"] = compute_metrics(day, now)
    return out
