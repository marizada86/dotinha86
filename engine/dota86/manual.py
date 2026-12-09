"""Números do Manual do jogo (PLAN-DOTA86-016, SPEC-DOTA86-014 MAN0).

O Manual no Guia não escreve número à mão: cita chaves deste dicionário (`{chest_price}`, `{rarity_odds.common|pct}`),
e o front troca pelo valor vivo. Tudo aqui é lido de `rules.py`, `economy.py` e `pve.py`; nada é copiado.
Ficam de fora os números de bots e da calibração do circuito (só o que o jogador vê na tela).
"""
from __future__ import annotations

from . import charrequests as CR
from . import economy as E
from . import perks as P
from . import pve
from . import wheel as W
from . import rules as R
from . import sponsorship as SP


def _career_route(route_id: str) -> dict:
    return next(route for route in pve.career_routes().values() if route["id"] == route_id)


def _career_path_stages() -> dict[str, int]:
    """Etapas do caminho de cada região até o fim do TI."""
    out = {}
    for region in pve.career_regions():
        qualifiers = "EU" if region in ("WEU", "EEU") else region
        ids = (f"REG_{region}", f"OPEN_{qualifiers}", f"CLOSED_{qualifiers}", "ROAD", "TI")
        out[region] = 40 + sum(len(_career_route(i)["teams"]) for i in ids)
    return out


def _flat(prefix: str, value, out: dict) -> None:
    if isinstance(value, dict):
        for k, v in value.items():
            _flat(f"{prefix}.{k}" if prefix else str(k), v, out)
    elif isinstance(value, (list, tuple)):
        for i, v in enumerate(value):
            _flat(f"{prefix}.{i}", v, out)
    elif isinstance(value, bool) or value is None:
        return
    elif isinstance(value, (int, float)):
        out[prefix] = value


def tree() -> dict:
    """Os números agrupados como o Manual os usa."""
    xp_to_max = sum(E.XP_PER_LEVEL_STEP * n for n in range(1, R.MAX_LEVEL))
    return {
        # a partida
        "max_items": R.MAX_ITEMS,
        "push_limit": R.PUSH_LIMIT,
        "high_ground_threshold": R.HIGH_GROUND_THRESHOLD,
        "high_ground_push_mult": R.HIGH_GROUND_PUSH_MULT,
        "duel_variance": R.DUEL_VARIANCE,
        "duel_push": {ph: {d[0]: d[4] for d in duels} for ph, duels in R.DUELS.items()},
        "duels_per_phase": {ph: len(duels) for ph, duels in R.DUELS.items()},
        "starting_gold": R.STARTING_GOLD,
        "comeback_gold_mult": R.COMEBACK_GOLD_MULT,
        "position_gold": {str(pos): g for pos, g in R.POSITION_GOLD.items()},
        # partida por lutas: `fights_on` diz ao Manual qual texto mostrar (SPEC-DOTA86-030)
        "fights_on": int(R.MATCH_ENGINE == "fights"),
        "fight_early_end": R.FIGHT_V2_EARLY_END if R.COMBAT_V2 else R.FIGHT_EARLY_END,
        "fight_mid_end": R.FIGHT_MID_END,
        "fight_early_rounds": R.FIGHT_V2_EARLY_ROUNDS if R.COMBAT_V2 else R.FIGHT_EARLY_ROUNDS,
        # combate novo (PLAN-DOTA86-075): barracas, ancient, high-ground e vantagens entre heróis
        "counter": {"light": R.COUNTER_FORCE["light"], "strong": R.COUNTER_FORCE["strong"], "cap": R.COUNTER_CAP},
        "mega_push_mult": R.MEGA_PUSH_MULT,
        "barracks_hg_damage": R.BARRACKS_HG_DAMAGE,
        "barracks_hg_fight": R.BARRACKS_HG_FIGHT,
        "ancient_hg_tower_mult": R.ANCIENT_HG_TOWER_MULT,
        # o duelo
        "syn_signature": R.SYN_SIGNATURE,
        "syn_apt": R.SYN_APT,
        "syn_inapt": R.SYN_INAPT,
        "pro_off_position": R.PRO_OFF_POSITION,
        "pro_level_bonus": R.PRO_LEVEL_BONUS,
        "team_bonus": {str(n): b for n, b in R.TEAM_BONUS.items()},
        "team_signature_tactic_bonus": R.TEAM_SIGNATURE_TACTIC_BONUS,
        "team_signature_balanced_bonus": R.TEAM_SIGNATURE_BALANCED_BONUS,
        "tactic": {t: {"mult": v["mult"], "push_mult": v["push_mult"], "gold_mult": v["gold_mult"],
                       "tower_gold": v["tower_gold"], "mid_lane_weight": v["mid_lane_weight"]}
                   for t, v in R.TACTICS.items()},
        # cartas
        "max_level": R.MAX_LEVEL,
        "potential_step": R.POTENTIAL_STEP,
        "pro_level_cap_step": R.PRO_LEVEL_CAP_STEP,
        "rarity_durability": R.RARITY_DURABILITY,
        "rarity_durability_range": {r: list(v) for r, v in R.RARITY_DURABILITY_RANGE.items()},
        "durability_per_match": R.DURABILITY_PER_MATCH,
        "xp_per_level_step": E.XP_PER_LEVEL_STEP,
        "xp_to_max": xp_to_max,
        "pro_xp_win": E.PRO_XP_WIN,
        "pro_xp_loss": E.PRO_XP_LOSS,
        # moedas e lojas
        "points_win": E.POINTS_WIN,
        "points_loss": E.POINTS_LOSS,
        "fragments_win": E.FRAGMENTS_WIN,
        "fragments_throne_bonus": E.FRAGMENTS_THRONE_BONUS,
        "after_cap_mult": E.AFTER_CAP_MULT,
        "chest_price": E.CHEST_PRICE,
        "chest_cards": E.SHOP_CHEST_CARDS,
        "chest_bonus_rate": E.CHEST_BONUS_RATE,
        "themed_chest_price": E.THEMED_CHEST_PRICE,
        "themed_chest_cards": E.THEMED_CHEST_CARDS,
        "single_card_price": E.SINGLE_CARD_PRICE,
        "rarity_odds": E.RARITY_ODDS,
        "item_rarity_odds": E.ITEM_RARITY_ODDS or E.RARITY_ODDS,
        "pity": E.PITY,
        "deck_slots_max": P.DECK_SLOTS_MAX,
        "perks": {k: {"need": v["need"]["count"], "fragments": v["fragments"]} for k, v in P.PERKS.items() if "pack" not in v},
        "request_limits": {"new_per_day": CR.NEW_PER_DAY, "open_max": CR.OPEN_MAX, "votes_per_day": CR.VOTES_PER_DAY},
        "set_reward": {"small": dict(zip(("points", "fragments"), E.set_reward(3))),
                       "team": dict(zip(("points", "fragments"), E.set_reward(6))),
                       "mid": dict(zip(("points", "fragments"), E.set_reward(12))),
                       "big": dict(zip(("points", "fragments"), E.set_reward(20)))},
        "card_type_weights": E.CARD_TYPE_WEIGHTS,
        "starter_chests": E.STARTER_CHESTS,
        "starter_kit_points": E.STARTER_KIT_POINTS,
        "starter_kit_fragments": E.STARTER_KIT_FRAGMENTS,
        "limits": E.DAILY_LIMITS,
        "singles_reset_hours": E.SINGLES_RESET_HOURS,
        # oficina
        "dismantle": E.DISMANTLE,
        "fusion_copies": E.FUSION_COPIES,
        "fusion_cost": E.FUSION_COST,
        "fuse_batch_max": E.FUSE_BATCH_MAX,
        "repair_fragments_per_point": E.REPAIR_FRAGMENTS_PER_POINT,
        "training_xp_per_fragment": E.TRAINING_XP_PER_FRAGMENT,
        "forge_price": {k: v for k, v in E.FORGE_PRICE.items() if v is not None},
        # progressão
        "career_path_min": min(_career_path_stages().values()),
        "career_path_max": max(_career_path_stages().values()),
        "career_season": 2026,
        "career_regional_stages": len(_career_route("REG_SA")["teams"]),
        "career_road_stages": len(_career_route("ROAD")["teams"]),
        "career_ti_stages": len(_career_route("TI")["teams"]),
        "pro_net_challenges": sum(phase["count"] for phase in pve.career_manifest()["pro_net"]["phases"]),
        "pro_net_phases": pve.career_manifest()["pro_net"]["phases"],
        "career_region_count": len(pve.career_regions()),
        "circuit_stages": {str(c.id): len(c.stages) for c in pve.CIRCUITS},
        "pve_first_clear": {str(c): {"points": p, "fragments": f} for c, (p, f) in E.PVE_FIRST_CLEAR.items()},
        "pve_circuit_clear": {str(c): {"chests": ch, "fragments": f} for c, (ch, f) in E.PVE_CIRCUIT_CLEAR.items()},
        # arena
        "pvp_defense_win_points": E.PVP_DEFENSE_WIN_POINTS,
        "pvp_defense_daily": E.PVP_DEFENSE_DAILY,
        "pvp_ranked_per_defender": E.PVP_RANKED_PER_DEFENDER,
        "pvp_offer_hours": E.PVP_OFFER_HOURS,
        "pvp_idle_days": E.PVP_IDLE_DAYS,
        # Roleta (SPEC-DOTA86-047)
        "wheel": {"spins": W.SPINS_PER_WINDOW, "cap": W.SPINS_CAP, "window_hours": W.WINDOW_HOURS,
                  "vip_days": W.VIP_DAYS, "vip_cooldown_days": W.VIP_COOLDOWN_DAYS, "diamonds": W.DIAMOND_PRIZE,
                  "pool_cards": sum(n for _, n in W.WEEKLY_POOL),
                  "odds": {k: v / W.WEIGHT_TOTAL for k, v in W.PRIZES.items()},
                  "fragments": W.FRAGMENT_PRIZES,
                  "weekly": W.WEEKLY_RARITY_ODDS},
        # Patrocínio (PLAN-DOTA86-064): em Pontos (as taxas do motor estão em centésimos de Ponto por dia)
        "sponsorship": {
            "windows_per_day": SP.WINDOWS_PER_DAY, "max_pending": SP.MAX_PENDING, "hours": list(SP.WINDOW_STARTS),
            "ruler": SP.RULER / SP.CP, "team_factor": SP.TEAM_FACTOR,
            "pro": {r: v / SP.CP for r, v in SP.RATES["pro"].items()},
            "team": {r: v / SP.CP for r, v in SP.RATES["team"].items()},
            "band_first": SP.BAND_PERCENT[0] / 100, "band_last": SP.BAND_PERCENT[-1] / 100,
        },
        # DOTA86+
        "vip_reward_mult": E.VIP_REWARD_MULT,
        "vip_first_clear_mult": E.VIP_FIRST_CLEAR_MULT,
        "vip_trial_days": E.VIP_TRIAL_DAYS,
        "vip": {k: {"price": v["price"], "days": v["days"]} for k, v in E.MARIZETE_PRODUCTS.items()},
    }


def numbers() -> dict:
    """Dicionário plano chave → número (o que o Manual pode citar)."""
    out: dict = {}
    _flat("", tree(), out)
    return out
