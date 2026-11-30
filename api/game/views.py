"""API JSON do M1. Views finas: validam entrada e chamam services."""
from __future__ import annotations

import json
from functools import wraps

from django.conf import settings
from django.contrib.auth import get_user_model, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from dota86 import economy as E
from dota86 import rules as R

from . import services as S
from .models import Card, Deck, Match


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
        except S.GameError as e:
            return JsonResponse({"error": str(e)}, status=400)
        except (Deck.DoesNotExist, Card.DoesNotExist, Match.DoesNotExist):
            return JsonResponse({"error": "não encontrado"}, status=404)
        except (KeyError, TypeError, ValueError) as e:
            return JsonResponse({"error": f"requisição inválida: {e}"}, status=400)
    return wrapper


def card_json(c: Card) -> dict:
    d = {"id": c.pk, "kind": c.kind, "card_id": c.card_id, "rarity": c.rarity}
    if c.kind == "item":
        d["forged"] = c.forged
        d["durability"] = c.durability
        d["durability_max"] = R.RARITY_DURABILITY[c.rarity]
    if c.kind == "pro":
        d["level"] = c.level
        d["xp"] = c.xp
        d["next_level_xp"] = sum(E.XP_PER_LEVEL_STEP * n for n in range(1, c.level + 1))
    return d


def deck_json(d: Deck) -> dict:
    return {"id": d.pk, "name": d.name, "tactic": d.tactic, "team_card": d.team_card_id, "slots": d.slots}


# --- auth (login de desenvolvimento; conta Marizverso entra por adaptador) ---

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
    login(request, user)
    S.ensure_player(user)
    return JsonResponse({"ok": True})


@require_POST
def do_logout(request):
    logout(request)
    return JsonResponse({"ok": True})


@ensure_csrf_cookie
@require_GET
@api
def me(request, p):
    S._roll_day(p)
    tier = "subscriber" if p.subscriber else "free"
    return {"username": request.user.username, "points": p.points, "fragments": p.fragments,
            "subscriber": p.subscriber, "pve": {"cleared": p.pve_cleared, "total": S.pve.STAGE_COUNT},
            "today": {"full_reward_matches": p.full_reward_matches, "full_reward_cap": E.DAILY_FULL_REWARD_MATCHES,
                      "chests_bought": p.chests_bought, "chests_cap": E.DAILY_CHESTS[tier],
                      "singles_bought": p.singles_bought, "singles_cap": E.DAILY_SINGLE_CARDS,
                      "free_chests_claimed": p.free_chests_claimed, "free_chests_cap": E.DAILY_FREE_CHESTS[tier],
                      "forges": p.forges_today, "forges_cap": E.DAILY_FORGES},
            "prices": {"chest": E.CHEST_PRICE, "single": E.SINGLE_CARD_PRICE, "fusion": E.FUSION_COST,
                       "dismantle": E.DISMANTLE, "repair_per_point": E.REPAIR_FRAGMENTS_PER_POINT,
                       "training_xp_per_fragment": E.TRAINING_XP_PER_FRAGMENT,
                       "daily_training_xp": E.DAILY_TRAINING_XP}}


@require_GET
@api
def catalog_view(request, p):
    cat = S.catalog()
    return {
        "heroes": [{"id": h.id, "name": h.name, "attr": h.attr, "positions": h.positions, "profile": h.profile,
                    "base": h.base, "push": h.push, "farm": h.farm, "required_rarity": h.required_rarity}
                   for h in cat.heroes.values()],
        "items": [{"id": i.id, "name": i.name, "category": i.category, "tier": i.tier, "cost": i.cost,
                   "attrs": i.attrs, "push": i.push, "passive": i.passive, "required_rarity": i.required_rarity}
                  for i in cat.items.values()],
        "pros": [{"id": x.id, "name": x.name, "team": x.team, "position": x.position,
                  "signature_pool": x.signature_pool, "edition": x.edition, "required_rarity": x.required_rarity}
                 for x in cat.pros.values()],
        "teams": [{"id": t.id, "name": t.name, "edition": t.edition, "signature_tactic": t.signature_tactic,
                   "required_rarity": t.required_rarity} for t in cat.teams.values()],
        "tactics": {k: v["label"] for k, v in R.TACTICS.items()},
        "rarities": list(R.RARITIES),
    }


@require_GET
@api
def collection(request, p):
    in_decks = S._in_decks(p)
    return [{**card_json(c), "in_deck": c.pk in in_decks} for c in p.cards.order_by("kind", "card_id", "-rarity")]


@require_POST
@api
def chest(request, p):
    return [card_json(c) for c in S.open_chest(p.pk, _body(request)["source"])]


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
def dismantle(request, p):
    return {"fragments": S.dismantle(p.pk, [int(i) for i in _body(request)["cards"]])}


@require_POST
@api
def burn(request, p):
    b = _body(request)
    return {"repaired": S.burn(p.pk, int(b["target"]), int(b["burned"]))}


@require_POST
@api
def train(request, p):
    b = _body(request)
    return S.train(p.pk, int(b["card"]), int(b["fragments"]))


@api
def forge(request, p):
    if request.method == "POST":
        return card_json(S.forge(p.pk, str(_body(request)["item_id"])))
    return S.forge_state(p)


@require_POST
@api
def repair(request, p):
    return {"cost": S.repair(p.pk, int(_body(request)["card"]))}


@api
def decks(request, p):
    if request.method == "POST":
        b = _body(request)
        d = S.save_deck(p.pk, b["name"], b["tactic"], b.get("team_card"), b["slots"], b.get("id"))
        return deck_json(d)
    return [deck_json(d) for d in p.decks.order_by("-updated")]


@require_GET
@api
def deck_preview(request, p, deck_id):
    return S.deck_preview(p, Deck.objects.get(pk=deck_id, owner=p))


@require_POST
@api
def auto_repair(request, p, deck_id):
    return {"cost": S.auto_repair(p.pk, deck_id, int(_body(request)["expected_cost"]))}


@require_POST
@api
def deck_autofill(request, p):
    return S.autofill_deck(p, _body(request).get("tactic", "balanced"))


@require_GET
@api
def pve_circuits(request, p):
    return S.circuits(p)


@require_POST
@api
def pve(request, p):
    b = _body(request)
    m = S.battle_pve(p.pk, int(b["deck"]), int(b["stage"]))
    out = match_json(m)
    cc = m.rewards.get("circuit_clear")
    if cc:   # cartas dos baús do circuito, para a animação de abertura
        out["chest_cards"] = [card_json(c) for c in Card.objects.filter(owner=p, pk__in=cc["cards"])]
    return out


def match_json(m: Match) -> dict:
    return {"id": m.pk, "opponent": m.opponent, "stage": m.stage, "seed": m.seed, "won": m.won, "reason": m.reason,
            "ended_phase": m.ended_phase, "log": m.log, "rewards": m.rewards, "created": m.created.isoformat()}


@require_GET
@api
def matches(request, p):
    return [{k: v for k, v in match_json(m).items() if k != "log"} for m in p.matches.order_by("-created")[:20]]


@require_GET
@api
def match_detail(request, p, match_id):
    return match_json(Match.objects.get(pk=match_id, owner=p))
