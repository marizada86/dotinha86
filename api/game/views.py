"""API JSON do M1. Views finas: validam entrada e chamam services."""
from __future__ import annotations

import json
from functools import wraps

from django.conf import settings
from django.contrib.auth import get_user_model, login, logout
from django.http import Http404, HttpResponseNotAllowed, HttpResponseRedirect, JsonResponse
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from dota86 import economy as E
from dota86 import rules as R
from dota86.export import catalog_json

from . import achievements as AC
from . import account_roles as AR
from . import missions as M
from . import activity as A
from . import char_requests as CRQ
from . import chat as CH
from . import community as CM
from . import clock as CK
from . import combat as CBT
from . import diamond_gate
from . import diamonds as D
from . import diamond_pvp as DP
from . import federation as F
from . import founder as FD
from . import guide as G
from . import market as MK
from . import market_feed as MF
from . import nick as N
from . import notices as NT
from . import patch_notes as PN
from . import pvp as P
from . import pilot_operations as PO
from . import playtest as PT
from . import profile as PF
from . import social as SO
from . import sandbox as SB
from . import sponsorship as SPN
from . import services as S
from . import wallet as W
from . import vip_shop as VS
from . import weekly as WK
from . import wheel as WH
from .models import Card, CharacterRequest, ChatMember, Deck, Match, Player, Rating


def _body(request) -> dict:
    try:
        return json.loads(request.body or b"{}")
    except json.JSONDecodeError as e:
        raise S.GameError("JSON inválido") from e


def api(view):
    """Exige login, garante o Player e converte GameError em 400."""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "login necessário"}, status=401)
        player = S.ensure_player(request.user)
        try:
            return JsonResponse(view(request, player, *args, **kwargs), safe=False)
        except PT.Denied:
            return JsonResponse({"error": "modo playtester não liberado para esta conta"}, status=403)
        except S.GameError as e:
            return JsonResponse({"error": str(e)}, status=400)
        except W.WalletError as e:
            return JsonResponse({"error": e.code}, status=e.status)
        except Http404 as e:
            return JsonResponse({"error": str(e) or "não encontrado"}, status=404)
        except (Deck.DoesNotExist, Card.DoesNotExist, Match.DoesNotExist, CharacterRequest.DoesNotExist):
            return JsonResponse({"error": "não encontrado"}, status=404)
        except (KeyError, TypeError, ValueError) as e:
            return JsonResponse({"error": f"requisição inválida: {e}"}, status=400)
    return wrapper


@never_cache
@require_GET
@api
def recent_players_view(request, p):
    return {"nicks": A.recent_players()}


def card_json(c: Card) -> dict:
    d = {"id": c.pk, "kind": c.kind, "card_id": c.card_id, "rarity": c.rarity, "locked": c.locked}
    if c.kind == "item":
        d["forged"] = c.forged
        d["durability"] = c.durability
        d["durability_max"] = c.durability_max
        d["durability_range"] = list(R.RARITY_DURABILITY_RANGE[c.rarity])
        until = S.broken_until(c)
        d["broken_until"] = until.isoformat() if until else None   # some se não for consertado até aqui (PLAN-063)
    if c.kind == "pro":
        d["level"] = c.level
        d["xp"] = c.xp
        d["next_level_xp"] = sum(E.XP_PER_LEVEL_STEP * n for n in range(1, c.level + 1))
        d["trained_today"] = c.trained_today if c.trained_day == timezone.localdate() else 0   # prévia do treino
    return d


def deck_json(d: Deck, defending: set[int] = frozenset()) -> dict:
    return {"id": d.pk, "name": d.name, "tactic": d.tactic, "team_card": d.team_card_id, "slots": d.slots,
            "defending": d.pk in defending}                     # é a defesa: não vai para o ataque (PLAN-DOTA86-067)


# --- auth (login de desenvolvimento; conta Marizverso entra por adaptador) ---

def health(request):
    """Healthcheck do contêiner (B-D0 §3/§8): 200 sem login e sem consulta ao banco."""
    return JsonResponse({"ok": True})


@require_POST
def dev_login(request):
    if not settings.DOTA86_DEV_LOGIN:
        return JsonResponse({"error": "login de desenvolvimento desativado"}, status=403)
    try:
        username = _body(request)["username"].strip()[:40]
    except (S.GameError, KeyError, AttributeError):
        return JsonResponse({"error": "informe username"}, status=400)
    if not username:
        return JsonResponse({"error": "informe username"}, status=400)
    user, _ = get_user_model().objects.get_or_create(username=username)
    if not user.is_active:
        return JsonResponse({"error": "Esta conta está bloqueada."}, status=403)
    login(request, user)
    S.ensure_player(user)
    return JsonResponse({"ok": True})


@require_POST
def do_logout(request):
    if F.enabled() and request.user.is_authenticated and hasattr(request.user, "federated"):
        F.configured().sign_out(request)      # revoga o token no central e limpa a sessão
    else:
        logout(request)
    return JsonResponse({"ok": True})


@ensure_csrf_cookie
@require_GET
def auth_mode(request):
    """Como entrar: conta Marizverso (OIDC) e/ou login de desenvolvimento (só com DEBUG)."""
    return JsonResponse({"central": F.enabled(), "dev": bool(settings.DOTA86_DEV_LOGIN), "wallet": W.enabled()})


@require_POST
def federation_begin(request):
    try:
        try:
            return_to = _body(request).get("return_to")
        except (S.GameError, AttributeError):
            return_to = None
        return JsonResponse({"authorization_url": F.configured().begin(
            request, return_to if isinstance(return_to, str) else None).url})
    except F.FederationError as e:
        return JsonResponse({"error": e.code}, status=e.status)
    except Exception:
        return JsonResponse({"error": "federation_unavailable"}, status=503)


@require_GET
def federation_callback(request):
    try:
        user = F.configured().finish(request)
        S.ensure_player(user)                  # 1º login: cria o jogador com os baús iniciais
        back = {"marizetes": "#/marizetes", "bancada": "#/combate?bancada"}
        suffix = back.get(getattr(request, "dota86_return_to", None), "#/?conta=conectada")
    except F.FederationError as e:
        suffix = "#/?conta_erro=" + (e.code if e.code in {"account_disabled", "identity_link_conflict",
                                                           "federation_session_revoked"} else "federation_failed")
    except Exception:
        suffix = "#/?conta_erro=federation_unavailable"
    response = HttpResponseRedirect(settings.PUBLIC_APP_URL.rstrip("/") + "/" + suffix)
    response["Cache-Control"] = "private, no-store"
    response["Referrer-Policy"] = "no-referrer"
    return response


def _day_resets_at() -> str:
    """Próxima meia-noite no fuso do jogo: quando os contadores do dia (baú grátis, Forja, partidas…) reiniciam."""
    from datetime import datetime, time, timedelta
    return timezone.make_aware(datetime.combine(timezone.localdate() + timedelta(days=1), time.min)).isoformat()


@ensure_csrf_cookie
@require_GET
@api
def me(request, p):
    local_now = timezone.localtime()
    S._roll_day(p, local_now)
    single_start, single_end = S.singles_window_bounds(local_now)
    lim, vip_lim = E.limits(p.is_subscriber), E.DAILY_LIMITS["vip"]
    federated = hasattr(request.user, "federated")
    # Nunca o e-mail (PLAN-DOTA86-022 N1): conta Marizverso sem nick ainda fica sem nome e a tela pede a escolha.
    return {"username": p.nick or ("" if federated else request.user.username),
            "player": p.pk, "nick": p.nick, "needs_nick": federated and not p.nick,
            "nick_next_change": (lambda w: w.isoformat() if w else None)(N.next_change(p)),
            "account": "marizverso" if federated else "dev", "points": p.points, "fragments": p.fragments,
            "subscriber": p.is_subscriber, "vip": p.is_subscriber,
            "vip_shop": VS.profile(p),
            "diamond_pvp": DP.available_to(p),
            "subscriber_until": p.subscriber_until.isoformat() if p.subscriber_until else None,
            "pve": {"cleared": S.career_progress_counts(p)[0], "total": S.career_progress_counts(p)[1]},
            "single_allowed": {k: sorted(v) for k, v in S.single_allowed(p).items()},   # avulso (PLAN-074 D4)
            "single_purchases": sorted(S.single_purchases(p, single_start, single_end)),
            "playtester": p.playtester,
            "moderation": CH.moderation_access(request.user),
            "pilot_operations": PO.can_view(request.user),
            "manage_panel_accounts": AR.can_manage(request.user),
            "perks": S.owned_perks(p),
            "match_engine": R.MATCH_ENGINE,                 # textos do Guia (SPEC-DOTA86-030)
            "deck_slots": S.deck_slots(p), "auto_repair": S.auto_repair_settings(p),
            "starter": {"left": p.starter_chests_left, "total": E.STARTER_CHESTS,
                        "next": None if p.starter_chests_left <= 0
                        else E.STARTER_CHESTS - p.starter_chests_left + 1},
            "mission_chests": p.mission_chests,
            "clock": CK.state(p, local_now),                 # horários de reset (PLAN-DOTA86-065)
            "pity": {"enabled": E.PITY_ENABLED,
                     **{k: {"have": min(getattr(p, f"pity_{k}"), E.PITY[k]), "need": E.PITY[k],
                            "due": getattr(p, f"pity_{k}") >= E.PITY[k]} for k in ("epic", "legendary")}},
            "requests": CRQ.summary(p),
            "title": AC.title_of(p),
            "founder": FD.state(p),
            "community": CM.summary(p, request.user),        # None com a Comunidade desligada (PLAN-DOTA86-068)
            "wheel": WH.summary(p),                          # None com a Roleta desligada
            "sponsorship": SPN.summary(p),                   # None com o Patrocínio desligado (PLAN-DOTA86-064)
            "arena": AC.has_arena(p),
            "market": MK.enabled_for(p),
            "market_feed": MF.enabled_for(p),
            "market_chat": MK.enabled_for(p) and ChatMember.objects.filter(player=p, invited=True).exists(),
            # pontuação do Competitivo para o menu (SPEC-DOTA86-026); só leitura, sem criar o registro
            "rating": Rating.objects.filter(player=p).values_list("rating", flat=True).first()
                      or Rating._meta.get_field("rating").default,
            "locks": AC.locks(p),
            "achievements_new": AC.unseen(p),
            "has_cards": p.cards.exists(),
            "vip_offer": {"reward_mult": E.VIP_REWARD_MULT, "limits": vip_lim, "free_limits": E.DAILY_LIMITS["free"],
                          "first_clear_mult": E.VIP_FIRST_CLEAR_MULT, "price": E.MARIZETE_PRODUCTS["dota86_vip"]["price"]},
            "today": {"resets_at": _day_resets_at(), "full_reward_matches": p.full_reward_matches, "full_reward_cap": lim["full_reward_matches"],
                      "chests_bought": p.chests_bought, "chests_cap": lim["chests"],
                      "singles_bought": p.singles_bought, "singles_cap": lim["singles"], "singles_resets_at": single_end.isoformat(),
                      "free_chests_claimed": p.free_chests_claimed, "free_chests_cap": lim["free_chests"],
                      "forges": p.forges_today, "forges_cap": lim["forges"]},
            "prices": {"chest": E.CHEST_PRICE, "chest_cards": E.SHOP_CHEST_CARDS, "chest_bonus_rate": E.CHEST_BONUS_RATE,
                       "chest_odds": E.RARITY_ODDS, "item_odds": E.ITEM_RARITY_ODDS or E.RARITY_ODDS, "after_cap_mult": E.AFTER_CAP_MULT,
                       "single": E.SINGLE_CARD_PRICE, "fusion": E.FUSION_COST, "fuse_batch_max": E.FUSE_BATCH_MAX,
                       "themed": {"price": E.THEMED_CHEST_PRICE, "cards": E.THEMED_CHEST_CARDS,
                                  "chests": {k: v["label"] for k, v in E.THEMED_CHESTS.items()}},
                       "dismantle": E.DISMANTLE, "repair_per_point": E.REPAIR_FRAGMENTS_PER_POINT,
                       "training_xp_per_fragment": E.TRAINING_XP_PER_FRAGMENT,
                       "daily_training_xp": lim["training_xp"]}}


@api
def patch_notes_view(request, p):
    """GET: patches e se há um novo; POST {seen: versão}: marca como visto (PLAN-DOTA86-024 F0)."""
    if request.method == "POST":
        return PN.mark_seen(p, _body(request).get("seen"))
    return PN.state(p)


@api
def notices_view(request, p):
    """GET: avisos do Início e histórico; POST {read: id}: "Entendi" (SPEC-DOTA86-039)."""
    if request.method == "POST":
        return NT.mark_read(p, _body(request).get("read"))
    return NT.state(p)


@require_GET
@api
def profile_view(request, p):
    """O que só o dono da conta vê no Perfil (e-mail mascarado)."""
    return PF.state(request.user)


@never_cache
@require_GET
@api
def public_profile_view(request, p, nick):
    try:
        return PF.public_state(p, nick)
    except Player.DoesNotExist as e:
        raise Http404("Perfil indisponível.") from e


@never_cache
@require_GET
@api
def profile_privacy_view(request, p):
    return {"visibility": SO.visibility(p)}


@require_POST
@api
def set_profile_privacy(request, p):
    return SO.set_visibility(p, _body(request)["visibility"])


@never_cache
@require_GET
@api
def friends_view(request, p):
    return SO.state(p)


@require_POST
@api
def friends_change(request, p):
    data = _body(request)
    return SO.change(p, data["action"], nick=data.get("nick"), target_id=data.get("target_id"))


@require_POST
@api
def nick_set(request, p):
    """Escolhe ou troca o nick público (game/nick.py)."""
    return N.set_nick(p, _body(request).get("nick"))


@require_GET
@api
def nick_check(request, p):
    """Confere formato e disponibilidade do nick sem gravar."""
    return N.check(p, request.GET.get("nick", ""))


@require_GET
@api
def catalog_view(request, p):
    return {**catalog_json(S.catalog()), "art": settings.DOTA86_ART}


@require_GET
@api
def collection(request, p):
    S.expire_broken(p)
    in_decks = S._in_decks(p)
    in_defense = S.defense_card_ids(p)                    # não lutam enquanto defendem (PLAN-DOTA86-067)
    # `reserved`: carta à venda ou em lance no Mercado; o servidor a recusa em deck, então as lojas da preparação a marcam
    return [{**card_json(c), "in_deck": c.pk in in_decks, "reserved": c.market_reserved, "in_defense": c.pk in in_defense}
            for c in p.cards.order_by("kind", "card_id", "-rarity")]


@api
def collection_combat(request, p):
    """Modo Combate da Coleção (SPEC-DOTA86-039)."""
    return CBT.state(p, card_json)


@api
def deck_delete(request, p, deck_id):
    """DELETE: exclui um deck do jogador (PLAN-DOTA86-022 N2)."""
    if request.method != "DELETE":
        raise S.GameError("Método não permitido")
    return S.delete_deck(p.pk, deck_id)


@require_GET
@api
def perks_view(request, p):
    return S.perks_state(p)


@require_POST
@api
def perks_buy(request, p):
    S.buy_perk(p.pk, _body(request).get("id"))
    p.refresh_from_db()
    return S.perks_state(p)


@require_POST
@api
def chest(request, p):
    b = _body(request)
    pos = b.get("position")
    try:
        pos = int(pos) if pos not in (None, "") else None
    except (TypeError, ValueError):
        raise S.GameError("Posição inválida")
    # com `count`: uma lista por baú, tudo ou nada (PLAN-DOTA86-028); sem `count`: a lista de cartas de um baú
    if "count" in b:
        lists = S.open_chests(p.pk, b["source"], b["count"], b.get("theme"), pos)
        return [[card_json(c) for c in cards] for cards in lists]
    return [card_json(c) for c in S.open_chest(p.pk, b["source"], b.get("theme"), pos)]


@require_POST
@api
def single(request, p):
    b = _body(request)
    return card_json(S.buy_single(p.pk, b["kind"], b["card_id"]))


@require_POST
@api
def fuse(request, p):
    b = _body(request)
    return card_json(S.fuse(p.pk, int(b["a"]), int(b["b"])))


@require_POST
@api
def fuse_batch(request, p):
    S.require_perk(p, "fuse_batch")
    pairs = [[int(i) for i in pair] for pair in _body(request)["pairs"]]
    return [card_json(c) for c in S.fuse_batch(p.pk, pairs)]


@require_POST
@api
def lock_cards(request, p):
    b = _body(request)
    return {"locked": bool(b["locked"]), "count": S.set_lock(p.pk, [int(i) for i in b["cards"]], bool(b["locked"]))}


@require_POST
@api
def dismantle(request, p):
    return {"fragments": S.dismantle(p.pk, [int(i) for i in _body(request)["cards"]])}


@require_POST
@api
def burn(request, p):
    b = _body(request)
    return {"repaired": S.burn(p.pk, int(b["target"]), int(b["burned"]))}


@require_POST
@api
def repair_batch(request, p):
    S.require_perk(p, "repair_all")
    b = _body(request)
    return {"cost": S.repair_batch(p.pk, [int(i) for i in b["cards"]], int(b["expected_cost"]))}


@require_POST
@api
def repair_favorites(request, p):
    b = _body(request)
    return {"cost": S.repair_batch(p.pk, [int(i) for i in b["cards"]], int(b["expected_cost"]),
                                   favorites_only=True)}


@require_POST
@api
def forge_repair(request, p):
    S.require_perk(p, "forge_repair")
    return S.forge_repair(p.pk, int(_body(request)["target"]))


@require_POST
@api
def burn_batch(request, p):
    S.require_perk(p, "triage")
    return {"repaired": S.burn_batch(p.pk, [[int(i) for i in x] for x in _body(request)["pairs"]])}


@require_GET
@api
def char_requests_list(request, p):
    return CRQ.list_mine(p) if request.GET.get("view") == "mine" else CRQ.list_top(p)


@require_GET
@api
def char_requests_search(request, p):
    return CRQ.search(p, request.GET.get("kind", ""), request.GET.get("q", ""))


@require_POST
@api
def char_requests_create(request, p):
    b = _body(request)
    return CRQ.create_or_vote(p.pk, str(b.get("kind", "")), str(b.get("name", "")), str(b.get("ref", "")), str(b.get("note", "")))


@require_POST
@api
def char_requests_vote(request, p, rid):
    return CRQ.vote(p.pk, int(rid))


@require_GET
@api
def collections_view(request, p):
    return S.sets_state(p)


@require_POST
@api
def collections_claim(request, p):
    return S.claim_set(p.pk, str(_body(request)["set"]))


@require_POST
@api
def train(request, p):
    b = _body(request)
    return S.train(p.pk, int(b["card"]), int(b["fragments"]))


@require_POST
@api
def train_batch(request, p):
    S.require_perk(p, "train_all")
    b = _body(request)
    return S.train_batch(p.pk, int(b["deck"]), int(b["fragments"]), int(b["expected_cost"]))


@require_POST
@api
def quick_repair(request, p):
    S.require_perk(p, "quick_repair")
    return {"cost": S.repair(p.pk, int(_body(request)["card"]))}


@require_POST
@api
def quick_fuse(request, p):
    S.require_perk(p, "quick_fuse")
    b = _body(request)
    return card_json(S.fuse(p.pk, int(b["a"]), int(b["b"])))


@require_POST
@api
def quick_sell(request, p):
    S.require_perk(p, "quick_sell")
    return {"fragments": S.quick_sell(p.pk, int(_body(request)["card"]))}


@require_POST
@api
def auto_repair_settings(request, p):
    S.require_perk(p, "auto_repair")
    b = _body(request)
    return S.set_auto_repair(p.pk, bool(b["on"]), int(b["reserve"]), int(b["cap"]))


@require_POST
@api
def deck_fill_items(request, p):
    S.require_perk(p, "deck_helper")
    b = _body(request)
    return S.fill_items(p, b.get("tactic", "balanced"), b.get("slots", []))


@api
def forge(request, p):
    if request.method == "POST":
        return card_json(S.forge(p.pk, str(_body(request)["item_id"])))
    return S.forge_state(p)


@require_POST
@api
def favorite_item(request, p):
    body = _body(request)
    return {"favorite_items": S.set_item_favorite(p.pk, str(body["item_id"]), body["favorite"])}


@require_POST
@api
def forge_favorites(request, p):
    return {"cards": [card_json(card) for card in S.forge_favorites(p.pk)]}


@require_POST
@api
def repair(request, p):
    return {"cost": S.repair(p.pk, int(_body(request)["card"]))}


@api
def decks(request, p):
    if request.method == "POST":
        b = _body(request)
        d = S.save_deck(p.pk, b["name"], b["tactic"], b.get("team_card"), b["slots"], b.get("id"))
        return deck_json(d, S.defending_decks(p, [d]))
    S.expire_broken(p)
    rows = list(p.decks.order_by("-updated"))
    defending = S.defending_decks(p, rows)
    return [deck_json(d, defending) for d in rows]


@require_POST
@api
def deck_draft_preview(request, p):
    b = _body(request)
    return S.deck_draft_preview(p, b.get("tactic", "balanced"), b.get("team_card"), b.get("slots", []))


@require_GET
@api
def deck_preview(request, p, deck_id):
    return S.deck_preview(p, Deck.objects.get(pk=deck_id, owner=p))


@require_POST
@api
def auto_repair(request, p, deck_id):
    S.require_perk(p, "repair_all")
    return {"cost": S.auto_repair(p.pk, deck_id, int(_body(request)["expected_cost"]))}


@require_POST
@api
def deck_autofill(request, p):
    return S.autofill_deck(p, _body(request).get("tactic", "balanced"))


@require_GET
@api
def pve_circuits(request, p):
    return S.career_circuits(p)


@api
def missions(request, p):
    if request.method == "GET":
        return M.state(p)
    if request.method == "POST":
        body = _body(request)
        return M.claim(p.pk, body["kind"], body["period"], body.get("tier"))
    return HttpResponseNotAllowed(["GET", "POST"])


@require_POST
@api
def pve_region(request, p):
    S.set_career_region(p.pk, _body(request).get("region"))
    p.refresh_from_db()
    return S.career_circuits(p)


@api
def pronet_draft(request, p, stage):
    if request.method == "GET":
        return S.pronet_preparation(p, stage)
    if request.method == "POST":
        return S.pronet_preview(p, stage, _body(request))
    return HttpResponseNotAllowed(["GET", "POST"])


@require_POST
@api
def pve(request, p):
    b = _body(request)
    stage = int(b["stage"])
    state = p.career_progress or {}
    if 1 <= stage <= 5 and not state.get("legacy_migrated") and not p.playtester:
        raise S.GameError("O Circuito Amador deu lugar ao Campeonato Regional: escolha o desafio na Carreira")
    draft = b.get("draft")
    m = S.play_once(p.pk, b.get("nonce"), lambda: S.battle_pve(p.pk, int(b["deck"]) if draft is None else None, stage, draft=draft))
    out = match_json(m)
    cc = m.rewards.get("circuit_clear")
    if cc:   # cartas dos baús do circuito, para a animação de abertura
        out["chest_cards"] = [card_json(c) for c in Card.objects.filter(owner=p, pk__in=cc["cards"])]
    return out


def match_json(m: Match) -> dict:
    return {"id": m.pk, "opponent": m.opponent, "stage": m.stage, "seed": m.seed, "won": m.won, "reason": m.reason,
            "ended_phase": m.ended_phase, "log": m.log, "replay": m.replay, "rewards": m.rewards, "created": m.created.isoformat(),
            "casual": m.casual, "trace": m.trace, "mode": m.mode}


@require_GET
@api
def matches(request, p):
    qs = p.matches.order_by("-created")
    mode = request.GET.get("mode")
    if mode in ("pve", "career"):
        qs = qs.filter(mode__in=("pve", "career"))
    elif mode in ("pvp", "playtest"):                 # histórico por modo (PLAN-DOTA86-025 M2): 20 de cada
        qs = qs.filter(mode=mode)
    return [{k: v for k, v in match_json(m).items() if k not in ("log", "replay", "trace")} for m in qs[:20]]


@never_cache
@require_GET
@api
def matches_unseen(request, p):
    return {"matches": S.unseen_matches(p)}


@require_POST
@api
def match_watched(request, p, match_id):
    return S.mark_watched(p, match_id)


@require_POST
@api
def match_seen(request, p, match_id):
    return S.mark_seen(p, match_id)


@require_GET
@api
def match_detail(request, p, match_id):
    return match_json(Match.objects.get(pk=match_id, owner=p))


# --- Marizetes (PLAN-DOTA86-004) ------------------------------------------------

@require_GET
@api
def wallet_view(request, p):
    # `plans`: o catálogo inteiro (1, 3 e 6 meses) para a tela MOSTRAR os planos mesmo antes de a Central vendê-los;
    # `available` diz o que dá para comprar agora (PLAN-DOTA86-024 F0). `products` é só o que está à venda.
    on = {sku: offer for sku, offer in W.products().items() if not VS.migrated(sku)}
    plans = {k: {**v, "full_price": E.VIP_MONTH_PRICE * v["months"], "available": k in on} for k, v in E.MARIZETE_PRODUCTS.items()}
    # `vip_only`: com a conversão aberta, os planos deixam de ser vendidos em Marizetes
    out = {"enabled": W.enabled(), "vip_only": VS.migrated("dota86_vip"), "products": on, "plans": plans, "subscriber": p.is_subscriber,
           "subscriber_until": p.subscriber_until.isoformat() if p.subscriber_until else None,
           "intents": [W.envelope(i) for i in p.wallet_intents.order_by("-created")[:10]], "snapshot": None,
           "legacy_open": [W.envelope(i) for i in VS.open_legacy(p).filter(price__isnull=False).order_by("-created")]
           if VS.enabled() else [],
           "diamonds": {**D.summary(p), "conversion_available": diamond_gate.offered(),
                        "conversion_test": settings.DIAMOND_ACCEPT_TEST}}
    if W.enabled():
        try:
            out["snapshot"] = W.snapshot(request).get("snapshot")
        except W.WalletError as e:
            out["snapshot_error"] = e.code
    return out


@require_GET
@api
def vip_shop_view(request, p):
    return VS.catalog(p)


@require_POST
@api
def vip_shop_checkout(request, p):
    body = _body(request)
    return VS.checkout(p, body["sku"], body["key"], body["price"])


@require_POST
@api
def vip_shop_skin(request, p):
    body = _body(request)
    return VS.equip(p, body["sku"], body["equipped"])


@require_POST
@api
def wallet_prepare(request, p):
    body = _body(request)
    return W.prepare(request, p, str(body["product"]), body.get("quantity", 1))


@api
def wallet_intent(request, p, intent_id):
    if request.method == "POST":
        body, status = W.confirm(request, p, str(intent_id), _body(request)["key"])
        return body
    return W.status(request, p, str(intent_id))


@api
def weekly_reset(request, p):
    """Aviso da renovação semanal de Marizetes (SPEC-DOTA86-018). Nunca devolve erro por falha da Central."""
    return WK.notice(request)


@require_POST
@api
def weekly_reset_ack(request, p):
    try:
        body = _body(request)
    except S.GameError:
        body = {}
    return WK.acknowledge(request, body.get("week") if isinstance(body, dict) else None)


@api
def guide_view(request, p):
    """Guia (SPEC-DOTA86-011 G2): GET devolve o progresso calculado no servidor; POST {seen | dismiss}."""
    if request.method == "POST":
        b = _body(request)
        G.mark(p, seen=b.get("seen"), dismiss=b.get("dismiss"))
        p.refresh_from_db()
    elif request.method != "GET":
        raise S.GameError("Método não permitido")
    return G.progress(p)


# --- conquistas e títulos (PLAN-DOTA86-013 D8–D11) -------------------------------------------------------

@api
def achievements_view(request, p):
    """GET: lista por categoria, com progresso. POST {seen: [ids] | "all"}: marca os avisos de desbloqueio como vistos."""
    if request.method == "POST":
        seen = _body(request).get("seen")
        AC.mark_seen(p, None if seen == "all" else list(seen))
        return {"ok": True}
    if request.method != "GET":
        raise S.GameError("Método não permitido")
    return AC.state(p)


@require_POST
@api
def title_view(request, p):
    """POST {achievement: id | null}: escolhe o título (de uma conquista desbloqueada) ou tira."""
    return {"title": AC.set_title(p, _body(request).get("achievement"))}


# --- PvP assíncrono (SPEC-DOTA86-008 §12, M2.2) -----------------------------------------------------------

@api
def pvp_defense(request, p):
    """GET: defesa atual. PUT {deck}: congela o deck como defesa e calcula o índice de força. DELETE: tira a defesa."""
    if request.method == "PUT":
        return P.defense_json(P.set_defense(p.pk, int(_body(request)["deck"])))
    if request.method == "DELETE":
        P.remove_defense(p.pk)
        return {"defense": None}
    if request.method != "GET":
        raise S.GameError("Método não permitido")
    return {"defense": P.defense_json(getattr(p, "defense", None))}


@require_GET
@api
def pvp_opponents(request, p):
    deck = request.GET.get("deck")
    return P.opponents(p.pk, int(deck) if deck else None, refresh=request.GET.get("refresh") == "1")


@require_POST
@api
def pvp_battle(request, p):
    b = _body(request)
    opp = b["opponent"]
    if opp.get("kind") not in ("human", "bot"):
        raise S.GameError("Oponente inválido")
    return match_json(S.play_once(p.pk, b.get("nonce"), lambda: P.battle(p.pk, int(b["deck"]), opp["kind"], int(opp["id"]))))


@never_cache
@require_GET
@api
def pvp_ranking(request, p):
    return P.ranking(p)



# --- modo playtester: sandbox (PLAN-DOTA86-011 §2–§3, SPEC-DOTA86-012 PT2) --------------------------------

def playtest_api(view):
    """Como `api`, mas toda rota exige a permissão de playtester, reconferida a cada uso (cache de 5 min)."""
    @api
    @wraps(view)
    def inner(request, p, *args, **kwargs):
        if not PT.check(request, p):
            raise PT.Denied()
        return view(request, p, *args, **kwargs)
    return inner


@playtest_api
def playtest_decks(request, p):
    """GET: decks do sandbox. POST {name, deck}: cria (importar = colar o JSON exportado)."""
    if request.method == "POST":
        b = _body(request)
        return SB.deck_json(SB.save(p, b.get("name", ""), b["deck"]))
    if request.method != "GET":
        raise S.GameError("Método não permitido")
    return [SB.deck_json(d) for d in p.sandbox_decks.order_by("-updated")]


@playtest_api
def playtest_deck(request, p, deck_id):
    """GET: o deck (exportar). PUT {name, deck}: salva. DELETE: apaga."""
    if request.method == "PUT":
        b = _body(request)
        return SB.deck_json(SB.save(p, b.get("name", ""), b["deck"], deck_id))
    d = SB.get(p, deck_id)
    if request.method == "DELETE":
        d.delete()
        return {"ok": True}
    if request.method != "GET":
        raise S.GameError("Método não permitido")
    return SB.deck_json(d)


@require_POST
@playtest_api
def playtest_source(request, p):
    """Atalhos: {from: "deck", id} copia um deck real; {from: "bot", stage}; {from: "engine", rarity, tactic}."""
    b = _body(request)
    src = b.get("from")
    if src == "deck":
        return {"deck": SB.from_real_deck(p, int(b["id"]))}
    if src == "bot":
        return {"deck": SB.from_bot(int(b["stage"]))}
    if src == "engine":
        return {"deck": SB.autofill(b.get("rarity", "common"), b.get("tactic", "balanced"))}
    raise S.GameError("Origem inválida")


@require_POST
@playtest_api
def playtest_preview(request, p):
    b = _body(request)
    data = SB.get(p, int(b["sandbox"])).deck if "sandbox" in b else b["deck"]
    return SB.preview(data, with_index=bool(b.get("index")))


@require_POST
@playtest_api
def playtest_battle(request, p):
    b = _body(request)
    seed = b.get("seed")
    m = SB.battle(p.pk, b["a"], b["b"], seed=None if seed in (None, "") else int(seed),
                  no_variance=bool(b.get("no_variance")))
    return match_json(m)
