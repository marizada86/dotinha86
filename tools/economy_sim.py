"""Simulador de economia (SPEC-DOTA86-003 M0.5): jogadores ao longo de dias.

Cada jogador persegue um deck-alvo fixo (time com critério, cada carta no seu requisito de
raridade). Por dia: joga partidas (matchmaking por poder → 50% de vitória), ganha Pontos e
Fragmentos, abre baús, funde, repara (queima primeiro, Fragmentos depois) e desmonta sobras.

    python -B tools/economy_sim.py                     # imprime
    python -B tools/economy_sim.py --rev 1             # grava .atena/evidence/ECON-r1.{md,json}
"""
from __future__ import annotations

import argparse
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

from dota86 import chests  # noqa: E402
from dota86 import economy as E  # noqa: E402
from dota86 import load_catalog  # noqa: E402
from dota86 import pve  # noqa: E402
from dota86 import rules as R  # noqa: E402
from dota86 import sets as SE  # noqa: E402
from dota86.builders import smart_lineup  # noqa: E402
from dota86.durability import mid_max, roll_max  # noqa: E402

RAR = R.RARITIES
USE_P = {"item_initial": 0.75, "item_complete": 0.34}   # chance de o item ser comprado numa partida (F1)
THRONE_SHARE_OF_WINS = 0.30
FODDER_KEEP = 6                                         # itens guardados para queimar
PRO_LOCK = 0.0                 # `--pro-lock`: fração dos pro-players do deck-alvo que o pacote avulso não vende (Carreira)
_LOCK_SALT = [0]
CAREER = {}                    # `--stage-days`: pro → etapa da Carreira que o libera
STAGE_DAYS = 0                 # `--stage-days N`: hipótese de uma etapa vencida a cada N dias
CHEST_BONUS_RATE = E.CHEST_BONUS_RATE
SHOP_CHEST_CARDS = E.SHOP_CHEST_CARDS
SINGLES_WHEN_UNMET = 25                                 # política: compra avulsa quando faltam poucas


# Durabilidade máxima por cópia (PLAN-DOTA86-017): "roll" sorteia na faixa da raridade como o jogo; "fixed" usa o
# meio (comportamento até o ECON-r6, para comparação). O sorteio usa um gerador próprio, então a sequência principal
# (baús, vitórias, uso) é a mesma nos dois modos e a diferença medida é só a da durabilidade.
DUR_MODE = "roll"
DUR_RNG = random.Random(0)

# --- Cenários candidatos do PLAN-DOTA86-019 B-004: SÓ SIMULAÇÃO, nada disto está no jogo --------------------------
# Todos desligados por padrão; cada um liga por uma opção da linha de comando e usa geradores próprios, para a sequência
# principal (baús, vitórias, uso) ser a mesma com o cenário ligado ou desligado.
SCEN = {"patro": 0.0, "joker": 0.0, "spin": 0.0}      # escala do Patrocínio, multiplicador do Coringa e do custo do Girar
PATRO_FIXED = 2.0                                      # Pontos por patrocínio, mesmo sem coleção
PATRO_TIERS = ((400, 0.025), (1200, 0.0125), (3000, 0.005), (10 ** 9, 0.0015))   # (teto do valor da coleção, % da faixa)
JOKER_P = {0: 0.009, 1: 0.003}                         # por carta de baú: Coringa Comum e Coringa Rara (o cartinha usa 0,9% e 0,3%)
JOKER_RNG = random.Random(5)
SPIN_RNG = random.Random(6)

# --- Cenários da Forja do PLAN-DOTA86-022 E1: SÓ SIMULAÇÃO ----------------------------------------------------------
# repair: a carga de Forja do dia que NÃO foi usada para completar o deck vira reparo ("Forja grátis" da Oficina, U3): forja
#         uma Comum (meio da faixa) e a queima no item mais gasto do deck.
# bank:   a carga que sobra se acumula, até `bank` vezes o limite diário (0 = não acumula, como no jogo hoje).
# skip:   chance de o jogador NÃO jogar num dia (jogador intermitente): nada acontece nesse dia além do acúmulo de cargas.
FORGE_SCEN = {"repair": False, "bank": 0, "skip": 0.0}
SKIP_RNG = random.Random(11)
# Treino (PLAN-DOTA86-022 E1c, só simulação): o que sobra de Fragmentos (acima da reserva para o reparo do dia seguinte) vira
# XP dos 5 pros do deck, o pro de menos XP primeiro, até o limite diário por pro e o teto de nível da carta (20 − 5 por degrau
# abaixo do requisito). Os pros também ganham XP por partida (PRO_XP_WIN/LOSS, com o mesmo multiplicador de recompensa).
TRAIN = {"on": False, "reserve": 200}
# A Forja exige a posse (PLAN-DOTA86-022): só forja o item de que o jogador tem uma cópia que não é da Forja AGORA. Antes bastava
# ter descoberto o item. `--forge-discovery` volta à regra antiga, para comparar.
FORGE_POSSESSION = True

# Raridade dos itens (PLAN-DOTA86-024 F1, ECON-r13): as tabelas candidatas. Ligam por `--item-odds`; o teto do pacote inicial por
# `--starter-item-cap rare` e a garantia sem item por `--pity-no-item` (os três vivem em engine/dota86/economy.py, desligados).
ITEM_ODDS_PRESETS = {
    "I1": {"common": 0.82, "rare": 0.15, "epic": 0.025, "legendary": 0.005},
    "I2": {"common": 0.90, "rare": 0.085, "epic": 0.013, "legendary": 0.002},
    "I3": {"common": 0.94, "rare": 0.055, "epic": 0.0045, "legendary": 0.0005},
}
ITEM_RNG = random.Random(13)         # gerador próprio: a garantia sem item não muda a sequência principal


def patro_window(value: float, scale: float) -> float:
    """Pontos de UM patrocínio: parte fixa mais uma porcentagem por faixa do valor da coleção (faixas fixas, sem mediana)."""
    pts, lo = PATRO_FIXED, 0
    for top, rate in PATRO_TIERS:
        pts += max(0, min(value, top) - lo) * rate
        lo = top
        if value <= top:
            break
    return pts * scale


class Copy:
    __slots__ = ("r", "dur", "mx", "forged")

    def __init__(self, r: int, dur: int | None, forged: bool = False, mx: int | None = None):
        self.r = r          # índice em RARITIES
        self.dur = dur      # durabilidade (None para pro/herói/time)
        self.mx = mx if mx is not None else dur   # durabilidade máxima da cópia
        self.forged = forged  # cópia da Forja: Comum, não funde nem desmonta, pode ser queimada


def card_pool(cat):
    return {
        "item_complete": sorted(i for i, it in cat.items.items() if it.tier == "complete"),
        "item_initial": sorted(i for i, it in cat.items.items() if it.tier == "initial"),
        "hero": sorted(cat.heroes),
        "pro": sorted(cat.pros),
        "team": sorted(cat.teams),
    }


def required(cat, kind, cid) -> int:
    if kind.startswith("item"):
        return RAR.index(cat.items[cid].required_rarity)
    if kind == "hero":
        return RAR.index(cat.heroes[cid].required_rarity)
    if kind == "pro":
        return RAR.index(cat.pros[cid].required_rarity)
    return RAR.index(cat.teams[cid].required_rarity)


def target_entries(cat, rng):
    """Lista de (chave, requisito) do deck-alvo, com multiplicidade."""
    lu = smart_lineup(cat, rng.choice(sorted(cat.bot_teams())), rng)
    ent = [(("team", lu.team_id), required(cat, "team", lu.team_id))]
    for s in lu.slots:
        ent.append((("pro", s.pro_id), required(cat, "pro", s.pro_id)))
        ent.append((("hero", s.hero_id), required(cat, "hero", s.hero_id)))
        for inst in s.items:
            ent.append((("item_complete", inst.item_id), required(cat, "item_complete", inst.item_id)))
        for inst in s.starting:
            ent.append((("item_initial", inst.item_id), required(cat, "item_initial", inst.item_id)))
    return ent


def new_copy(kind, r, floor: int | None = None):
    """Cópia nova: item com máximo sorteado (baú, avulsa) ou no meio da faixa (DUR_MODE="fixed").
    `floor`: piso da fusão (maior máximo das cópias fundidas)."""
    if not kind.startswith("item"):
        return Copy(r, None)
    rar = RAR[r]
    mx = roll_max(rar, DUR_RNG, floor=floor) if DUR_MODE == "roll" else max(mid_max(rar), floor or 0)
    return Copy(r, mx, mx=mx)


def assign(entries, coll):
    """Associa a cada entrada a melhor cópia livre. Retorna (lista de (entrada, cópia|None), satisfeitas)."""
    used = set()
    out = []
    ok = 0
    # entradas mais exigentes primeiro
    for (key, req) in sorted(entries, key=lambda e: -e[1]):
        best = None
        for c in coll.get(key, []):
            if id(c) in used:
                continue
            usable = c.dur is None or c.dur > 0
            score = (c.r >= req, usable, c.r, c.dur or 0)
            if best is None or score > best[0]:
                best = (score, c)
        if best:
            used.add(id(best[1]))
            out.append(((key, req), best[1]))
            ok += best[1].r >= req
        else:
            out.append(((key, req), None))
    return out, ok, used


def forge_price(cat, key) -> int | None:
    """Preço da Forja (PLAN-DOTA86-005) ou None se a Forja estiver desligada."""
    if not E.FORGE_ENABLED:
        return None
    kind, cid = key
    if kind == "item_initial":
        return E.FORGE_PRICE["initial"]
    return E.FORGE_PRICE[cat.items[cid].required_rarity]


def simulate_player(cat, rng, subscriber: bool, matches_per_day: int, days: int, themed: bool = False):
    _LOCK_SALT[0] += 1
    lock_salt = _LOCK_SALT[0]
    """themed=True: compra só baús temáticos (PLAN-DOTA86-012) do tipo com mais faltas no deck-alvo (E6)."""
    pool = card_pool(cat)
    bonus_rng = random.Random(repr(rng.getstate())) if CHEST_BONUS_RATE else None
    entries = target_entries(cat, rng)
    keys_needed = defaultdict(list)
    for key, req in entries:
        keys_needed[key].append(req)
    coll = defaultdict(list)
    st = {"points": float(E.STARTER_KIT_POINTS), "frags": float(E.STARTER_KIT_FRAGMENTS),   # kit do dia 1 (PLAN-013 D2)
          "broken": 0, "chests": 0, "fusions": 0,
          "repair_burn": 0, "repair_frag": 0, "dismantled": 0, "points_spent": 0.0, "singles": 0,
          "repair_frag_spent": 0, "matches": 0, "charges": 0, "forge_repair_n": 0, "forge_repair_points": 0,
          "wear_points": 0, "frags_wins": 0.0, "frags_fusion": 0, "train_frags": 0, "train_xp": 0}
    pro_xp = defaultdict(int)
    snapshots = {}
    usable = {}
    done_day = None
    discovered = set()
    st["forged"] = 0
    st["chest_bonus_cards"] = 0
    # Sorte acumulada (PLAN-DOTA86-019 B-002): contadores, garantias usadas e a maior sequência sem Épica+/Lendária
    pity = {"epic": 0, "legendary": 0}
    run_len = {"epic": 0, "legendary": 0}
    st.update(pity_forced=0, max_run_epic=0, max_run_legendary=0)
    # Coleções completas (PLAN-DOTA86-019 B-003): prêmio único resgatado assim que o conjunto fecha (jogador atento)
    card_sets = SE.build_sets(cat)
    claimed_sets: set[str] = set()
    st.update(sets_done=0, set_points=0.0, set_frags=0.0, set_points_90=0.0, match_points_90=0.0)
    # Cenários B-004
    jokers = {0: 0, 1: 0}
    st.update(patro_points=0.0, patro_90=0.0, jokers_drawn=0, jokers_used=0, spins=0, frags_dismantle=0.0)

    def collection_value():
        return sum(E.DISMANTLE[RAR[c.r]] for cs in coll.values() for c in cs if not c.forged)

    def claim_sets(day):
        if not E.SET_REWARDS_ENABLED:
            return
        have = {("item" if k.startswith("item") else k, cid) for k, cid in discovered}
        for cs in card_sets:
            if cs.id not in claimed_sets and SE.have_count(cs, have) == cs.size:
                claimed_sets.add(cs.id)
                pts, fr = cs.reward
                st["points"] += pts
                st["frags"] += fr
                st["sets_done"] += 1
                st["set_points"] += pts
                st["set_frags"] += fr
                if day <= 90:
                    st["set_points_90"] += pts

    def give_chest(draws, starter=False):
        """draws: [(tipo, id, índice de raridade)] sorteados. Fora do pacote inicial, aplica a sorte acumulada (só troca a
        raridade da 1ª carta, depois do sorteio: a sequência do gerador é a mesma com a garantia ligada ou desligada)."""
        rars = [RAR[r] for *_, r in draws]
        if starter:
            rars = [E.clamp_starter_item(k, rn) for (k, _c, _r), rn in zip(draws, rars)]     # teto dos itens do pacote inicial
        if not starter:
            rars, new, forced = E.pity_apply(rars, pity)
            pity.update(new)
            st["pity_forced"] += bool(forced)
            if forced and E.PITY_NO_ITEM and E.is_item(draws[0][0]):
                k = E.draw_non_item_kind(ITEM_RNG)           # a carta garantida não é item
                draws = [(k, ITEM_RNG.choice(pool[k]), draws[0][2]), *draws[1:]]
        for (kind, cid, _), rn in zip(draws, rars):
            coll[(kind, cid)].append(new_copy(kind, RAR.index(rn)))
            discovered.add((kind, cid))
            if SCEN["joker"] and not starter:         # Coringa: vem junto da carta, sem tirar o lugar de nenhuma
                for jr, jp in JOKER_P.items():
                    if JOKER_RNG.random() < jp * SCEN["joker"]:
                        jokers[jr] += 1
                        st["jokers_drawn"] += 1
            if not starter:
                for key, rank in (("epic", 2), ("legendary", 3)):
                    run_len[key] = 0 if RAR.index(rn) >= rank else run_len[key] + 1
                    st[f"max_run_{key}"] = max(st[f"max_run_{key}"], run_len[key])

    def open_chest(starter=False):
        types = list(E.CARD_TYPE_WEIGHTS)
        draws = []
        for _ in range(E.CHEST_CARDS if starter else SHOP_CHEST_CARDS):
            kind = rng.choices(types, [E.CARD_TYPE_WEIGHTS[t] for t in types])[0]
            cid = rng.choice(pool[kind])
            odds = E.rarity_odds(kind)
            r = RAR.index(rng.choices(list(odds), list(odds.values()))[0])
            draws.append((kind, cid, r))
        give_chest(draws, starter)
        if not starter and bonus_rng is not None:
            bonus = chests.draw_chest_bonus(pool, bonus_rng, CHEST_BONUS_RATE)
            if bonus:
                kind, cid, rarity = bonus
                coll[(kind, cid)].append(new_copy(kind, RAR.index(rarity)))
                discovered.add((kind, cid))
                st["chest_bonus_cards"] += 1
        st["chests"] += 1

    def open_themed():
        # tipo (pro, herói ou item completo) com mais entradas do deck-alvo ainda sem carta da raridade exigida
        unmet = Counter()
        for (key, req), c in assign(entries, coll)[0]:
            if (c is None or c.r < req) and key[0] in ("pro", "hero", "item_complete"):
                unmet[key[0]] += 1
        kind = unmet.most_common(1)[0][0] if unmet else "item_complete"
        draws = []
        for _ in range(E.THEMED_CHEST_CARDS):
            cid = rng.choice(pool[kind])
            odds = E.rarity_odds(kind)
            r = RAR.index(rng.choices(list(odds), list(odds.values()))[0])
            draws.append((kind, cid, r))
        give_chest(draws)
        st["chests"] += 1

    def fuse():
        changed = True
        while changed:
            changed = False
            for key, reqs in keys_needed.items():
                _, _, used = assign([(key, q) for q in reqs], {key: coll.get(key, [])})
                satisfied = [c for c in coll.get(key, []) if id(c) in used and c.r >= min(reqs)]
                unmet = len(reqs) - sum(1 for q in sorted(reqs, reverse=True)
                                        if any(c.r >= q for c in coll.get(key, [])))
                need_r = max(reqs)
                spare = [c for c in coll.get(key, []) if c.r < need_r and c not in satisfied and not c.forged]
                if not spare and unmet <= 0:
                    continue
                for r in range(need_r):
                    same = [c for c in spare if c.r == r]
                    if len(same) >= E.FUSION_COPIES:
                        cost = E.FUSION_COST[RAR[r + 1]]
                        if st["frags"] < cost:
                            break
                        for c in same[:E.FUSION_COPIES]:
                            coll[key].remove(c)
                        floor = max((c.mx or 0) for c in same[:E.FUSION_COPIES]) if key[0].startswith("item") else None
                        coll[key].append(new_copy(key[0], r + 1, floor=floor))
                        st["frags"] -= cost
                        st["frags_fusion"] += cost
                        st["fusions"] += 1
                        changed = True
                        break
                    if SCEN["joker"] and len(same) == 1 and jokers.get(r, 0) > 0:
                        cost = E.FUSION_COST[RAR[r + 1]]            # Coringa vale uma das duas cópias da fusão
                        if st["frags"] < cost:
                            break
                        coll[key].remove(same[0])
                        jokers[r] -= 1
                        floor = (same[0].mx or 0) if key[0].startswith("item") else None
                        coll[key].append(new_copy(key[0], r + 1, floor=floor))
                        st["frags"] -= cost
                        st["frags_fusion"] += cost
                        st["fusions"] += 1
                        st["jokers_used"] += 1
                        changed = True
                        break

    def repair(assigned):
        fodder = [c for key, cs in coll.items() if key[0].startswith("item") for c in cs
                  if c.dur and id(c) not in assigned[2]]
        fodder.sort(key=lambda c: -c.dur)
        for (key, req), c in assigned[0]:
            if c is None or c.dur is None or c.dur > 0:
                continue
            cap = c.mx
            if fodder:
                f = fodder.pop(0)
                for k, cs in coll.items():
                    if f in cs:
                        cs.remove(f)
                        break
                c.dur = min(cap, c.dur + f.dur)
                st["repair_burn"] += 1
            else:
                cost = (cap - c.dur) * E.REPAIR_FRAGMENTS_PER_POINT
                if st["frags"] >= cost:
                    st["frags"] -= cost
                    st["repair_frag_spent"] += cost
                    c.dur = cap
                    st["repair_frag"] += 1

    def dismantle(assigned):
        used = assigned[2]
        fodder_kept = 0
        spare_cards = []                                       # sobras que seriam desmontadas (candidatas ao Girar)
        for key in list(coll):
            reqs = keys_needed.get(key)
            keep = []
            for c in sorted(coll[key], key=lambda c: -(c.dur or 0)):
                if id(c) in used:
                    keep.append(c)
                    continue
                if c.forged:
                    keep.append(c)              # cópia da Forja: não desmonta (vira reserva de queima)
                    continue
                if reqs and c.r < max(reqs):
                    keep.append(c)              # material de fusão
                    continue
                if key[0].startswith("item") and c.dur and fodder_kept < FODDER_KEEP:
                    keep.append(c)              # reserva para queima
                    fodder_kept += 1
                    continue
                if SCEN["spin"] and c.r < 2:
                    spare_cards.append((key, c))
                    continue
                st["frags"] += E.DISMANTLE[RAR[c.r]]
                st["frags_dismantle"] += E.DISMANTLE[RAR[c.r]]
                st["dismantled"] += 1
            coll[key] = keep
        if SCEN["spin"]:
            # Girar: 3 sobras da mesma raridade e do mesmo tipo viram 1 carta sorteada do mesmo tipo, 1 raridade acima, por
            # um custo igual ao da fusão para essa raridade; o que não der para girar é desmontado como sempre.
            groups = defaultdict(list)
            for key, c in spare_cards:
                groups[("item" if key[0].startswith("item") else key[0], c.r)].append((key, c))
            for (kind, r), cards in groups.items():
                cost = E.FUSION_COST[RAR[r + 1]] * SCEN["spin"]
                while len(cards) >= 3 and st["frags"] >= cost:
                    del cards[:3]                                  # as 3 sobras já saíram da coleção (não entraram em `keep`)
                    keys = [k for k in E.CARD_TYPE_WEIGHTS if ("item" if k.startswith("item") else k) == kind]
                    pk = SPIN_RNG.choices(keys, [E.CARD_TYPE_WEIGHTS[k] for k in keys])[0]
                    cid = SPIN_RNG.choice(pool[pk])
                    coll[(pk, cid)].append(new_copy(pk, r + 1))
                    discovered.add((pk, cid))
                    st["frags"] -= cost
                    st["spins"] += 1
                for key, c in cards:                           # sobrou: desmonta
                    st["frags"] += E.DISMANTLE[RAR[c.r]]
                    st["frags_dismantle"] += E.DISMANTLE[RAR[c.r]]
                    st["dismantled"] += 1

    def forge_day(wallet):
        """Forja: para cada item do deck-alvo já descoberto, completa as cópias utilizáveis que faltam."""
        items_needed = [(k, v) for k, v in keys_needed.items() if k[0].startswith("item")]
        for key, reqs in sorted(items_needed, key=lambda kv: forge_price(cat, kv[0]) or 0):
            if key not in discovered:
                continue
            if FORGE_POSSESSION and not any(not c.forged for c in coll.get(key, [])):
                continue                                # descobriu, mas não tem mais a carta: não forja
            price = forge_price(cat, key)
            if price is None:
                continue
            short = len(reqs) - sum(1 for c in coll.get(key, []) if (c.dur or 0) > 0)
            while short > 0 and st[wallet] >= price and st["charges"] > 0:
                st["charges"] -= 1
                st[wallet] -= price
                coll[key].append(Copy(0, mid_max("common"), forged=True))      # Forja: meio da faixa (Q4)
                st["forged"] += 1
                short -= 1

    def forge_repair_day():
        """E1/R2: a carga que sobrou vira reparo (forja uma Comum, grátis, e a queima no item mais gasto do deck)."""
        if not FORGE_SCEN["repair"] or not E.FORGE_ENABLED:
            return
        if not any(k[0].startswith("item") and forge_price(cat, k) == 0
                   and (not FORGE_POSSESSION or any(not c.forged for c in coll.get(k, []))) for k in discovered):
            return                                   # precisa de um item forjável de graça (e que ele possua, na regra nova)
        while st["charges"] > 0:
            worn = [c for _, c in assign(entries, coll)[0] if c is not None and c.mx and c.dur is not None and c.dur < c.mx]
            if not worn:
                return
            t = max(worn, key=lambda c: c.mx - c.dur)
            gain = min(t.mx - t.dur, mid_max("common"))
            t.dur += gain
            st["charges"] -= 1
            st["forged"] += 1
            st["forge_repair_n"] += 1
            st["forge_repair_points"] += gain

    def train_day():
        """E1c: gasta os Fragmentos que sobram no Treino dos pros do deck (o de menos XP primeiro)."""
        spendable = int(st["frags"] - TRAIN["reserve"])
        if not TRAIN["on"] or spendable <= 0:
            return
        day_cap = lim["training_xp"]
        pros = [(k, req, c) for (k, req), c in assign(entries, coll)[0] if k[0] == "pro" and c is not None]
        pros.sort(key=lambda t: pro_xp[t[0]])
        for k, req, c in pros:
            if spendable <= 0:
                break
            lvl_cap = max(1, R.MAX_LEVEL - R.PRO_LEVEL_CAP_STEP * max(0, req - c.r))
            room = E.XP_PER_LEVEL_STEP * lvl_cap * (lvl_cap - 1) // 2 - pro_xp[k]      # XP total do nível N = 50 × N(N−1)/2
            xp = min(room, day_cap, spendable * E.TRAINING_XP_PER_FRAGMENT)
            if xp <= 0:
                continue
            fr = -(-xp // E.TRAINING_XP_PER_FRAGMENT)
            st["frags"] -= fr
            spendable -= fr
            pro_xp[k] += xp
            st["train_frags"] += fr
            st["train_xp"] += xp

    def end_of_day(day):
        nonlocal done_day
        _, ok, _ = assign(entries, coll)
        if done_day is None and ok == len(entries):
            done_day = day
        if day in (3, 7, 14):
            # utilizável = há uma cópia com durabilidade para a entrada (qualquer raridade)
            total = ok_n = undisc = 0
            for key, reqs in keys_needed.items():
                if not key[0].startswith("item"):
                    continue
                have = min(len(reqs), sum(1 for c in coll.get(key, []) if (c.dur or 0) > 0))
                total += len(reqs)
                ok_n += have
                undisc += 0 if key in discovered else len(reqs)
            usable[day] = ok_n / total
            usable[f"undiscovered_{day}"] = undisc / total
            usable[f"frags_{day}"] = st["frags"]
        if day in (30, 60, 90):
            snapshots[day] = {"points": round(st["points"]), "frags": round(st["frags"]),
                              "progress": round(ok / len(entries), 3), "value": collection_value()}

    for _ in range(E.STARTER_CHESTS):
        open_chest(starter=True)                     # o pacote inicial não conta para a sorte acumulada
    lim, rmult = E.limits(subscriber), E.reward_mult(subscriber)      # VIP (PLAN-DOTA86-007)
    bank_cap = FORGE_SCEN["bank"] * lim["forges"]
    daily, free_daily = lim["chests"], lim["free_chests"]
    for day in range(1, days + 1):
        st["charges"] = min(bank_cap, st["charges"] + lim["forges"]) if bank_cap else lim["forges"]
        if FORGE_SCEN["skip"] and SKIP_RNG.random() < FORGE_SCEN["skip"]:
            end_of_day(day)                          # não jogou: o dia passa (e, com banco, a carga fica guardada)
            continue
        if SCEN["patro"]:
            # Patrocínio: 4 por dia (00, 08, 14 e 20 h) e 1 atrasado guardado. Quem joga muito resgata 3 vezes ao dia e leva as
            # 4; o casual resgata 1 vez e leva 2 (o atual e o guardado).
            windows = 4 if matches_per_day >= 10 else 2
            pts = windows * patro_window(collection_value(), SCEN["patro"])
            st["points"] += pts
            st["patro_points"] += pts
            if day <= 90:
                st["patro_90"] += pts
        assigned = assign(entries, coll)
        for m in range(matches_per_day):
            win = rng.random() < 0.5
            st["matches"] += 1
            mult = (1.0 if m < lim["full_reward_matches"] else E.AFTER_CAP_MULT) * rmult
            st["points"] += (E.POINTS_WIN if win else E.POINTS_LOSS) * mult
            if day <= 90:
                st["match_points_90"] += (E.POINTS_WIN if win else E.POINTS_LOSS) * mult
            if win:
                got = (E.FRAGMENTS_WIN + (E.FRAGMENTS_THRONE_BONUS if rng.random() < THRONE_SHARE_OF_WINS else 0)) * mult
                st["frags"] += got
                st["frags_wins"] += got
            if TRAIN["on"]:
                gain_xp = (E.PRO_XP_WIN if win else E.PRO_XP_LOSS) * mult
                for (k, _), c in assigned[0]:
                    if k[0] == "pro" and c is not None:
                        pro_xp[k] += gain_xp
            for (key, _), c in assigned[0]:
                if c is not None and c.dur and rng.random() < USE_P[key[0]]:
                    c.dur -= R.DURABILITY_PER_MATCH
                    st["wear_points"] += R.DURABILITY_PER_MATCH
                    if c.dur <= 0:
                        c.dur = 0
                        st["broken"] += 1
        for _ in range(free_daily):
            open_chest()
        # carta avulsa primeiro quando faltam poucas cartas; baús enquanto falta muita coisa
        assigned_now = assign(entries, coll)
        unmet = [(key, req) for (key, req), c in assigned_now[0] if c is None or c.r < req]
        singles = 0
        if len(unmet) <= SINGLES_WHEN_UNMET:
            for key, req in sorted(unmet, key=lambda e: -e[1]):
                if singles >= lim["singles"] or st["points"] < E.SINGLE_CARD_PRICE:
                    break
                if PRO_LOCK and key[0] == "pro" and random.Random(f"{lock_salt}:{key}").random() < PRO_LOCK:
                    continue                  # pro-player ainda não vencido na Carreira (pior caso: nunca libera)
                if STAGE_DAYS and key[0] == "pro" and CAREER.get(key[1], 0) > day // STAGE_DAYS:
                    continue                  # etapa da Carreira ainda não vencida nesse dia
                st["points"] -= E.SINGLE_CARD_PRICE
                st["points_spent"] += E.SINGLE_CARD_PRICE
                coll[key].append(new_copy(key[0], 0))
                discovered.add(key)
                st["singles"] += 1
                singles += 1
        if E.FORGE_CURRENCY == "points":
            forge_day("points")            # Forja em Pontos: disputa com os baús, não com a fusão
        opened = 0
        price = E.THEMED_CHEST_PRICE if themed else E.CHEST_PRICE
        while opened < daily and st["points"] >= price:
            st["points"] -= price
            st["points_spent"] += price
            open_themed() if themed else open_chest()
            opened += 1
        claim_sets(day)
        fuse()
        assigned = assign(entries, coll)
        repair(assigned)
        dismantle(assign(entries, coll))     # desmonta as sobras antes de forjar (Fragmentos do dia)
        if E.FORGE_CURRENCY == "fragments":
            forge_day("frags")
        forge_repair_day()
        train_day()
        end_of_day(day)
    return done_day, snapshots, st, len(entries), usable


E5_SEEDS = 3


def e5_usable7(cat, seed: int, players: int, forge: bool) -> float:
    """Itens do deck-alvo utilizáveis no dia 7 (gratuito ativo), com ou sem Forja, com a seed e o sorteio de
    durabilidade do perfil. Simula só 14 dias: como os jogadores dividem o mesmo gerador, o valor não é igual ao da
    rodada de 180 dias (outra amostra, do mesmo tamanho); por isso os dois lados do E5 usam sempre esta função."""
    was = E.FORGE_ENABLED
    E.FORGE_ENABLED = forge
    try:
        rng = random.Random(seed)
        DUR_RNG.seed(seed * 7919 + 17)
        return round(statistics.mean(simulate_player(cat, rng, False, 10, 14)[4][7] for _ in range(players)), 3)
    finally:
        E.FORGE_ENABLED = was


def run(players: int, days: int, seed: int) -> dict:
    cat = load_catalog()
    profiles = {
        "gratuito ativo (10 partidas/dia)": (False, 10),
        "VIP ativo (10 partidas/dia)": (True, 10),
        "gratuito casual (5 partidas/dia)": (False, 5),
    }
    out = {}
    for name, (sub, mpd) in profiles.items():
        rng = random.Random(seed)       # mesma seed → mesmos decks-alvo entre perfis
        DUR_RNG.seed(seed * 7919 + 17)
        res = [simulate_player(cat, rng, sub, mpd, days) for _ in range(players)]
        done = [r[0] for r in res]
        finished = sorted(d for d in done if d is not None)
        snap = {d: {k: round(statistics.mean(r[1][d][k] for r in res), 3) for k in ("points", "frags", "progress")}
                for d in (30, 60, 90)}
        out[name] = {
            "median_days": statistics.median(done) if len(finished) == players else None,
            "completed_share": round(len(finished) / players, 3),
            "p25_p75": [finished[len(finished) // 4], finished[3 * len(finished) // 4]] if finished else None,
            "snapshots": snap,
            "per_player_avg": {k: round(statistics.mean(r[2][k] for r in res), 1)
                               for k in ("chests", "chest_bonus_cards", "singles", "fusions", "repair_burn", "repair_frag",
                                         "dismantled", "broken", "forged", "repair_frag_spent", "matches", "wear_points",
                                         "forge_repair_n", "forge_repair_points", "frags_wins", "frags_fusion",
                                         "train_frags", "train_xp")},
            "deck_entries": res[0][3],
            "usable_items": {d: round(statistics.mean(r[4][d] for r in res), 3) for d in (3, 7, 14)},
            "undiscovered_items": {d: round(statistics.mean(r[4][f"undiscovered_{d}"] for r in res), 3) for d in (3, 7, 14)},
            "frags_early": {d: round(statistics.mean(r[4][f"frags_{d}"] for r in res), 1) for d in (3, 7, 14)},
            "sets": {"done_per_player": round(statistics.mean(r[2]["sets_done"] for r in res), 2),
                     "points_per_player": round(statistics.mean(r[2]["set_points"] for r in res), 1),
                     "fragments_per_player": round(statistics.mean(r[2]["set_frags"] for r in res), 1),
                     "points_by_day90": round(statistics.mean(r[2]["set_points_90"] for r in res), 1),
                     "match_points_by_day90": round(statistics.mean(r[2]["match_points_90"] for r in res), 1)},
            "scenarios": {"patro_points_per_player": round(statistics.mean(r[2]["patro_points"] for r in res), 1),
                          "patro_points_by_day90": round(statistics.mean(r[2]["patro_90"] for r in res), 1),
                          "jokers_drawn": round(statistics.mean(r[2]["jokers_drawn"] for r in res), 2),
                          "jokers_used": round(statistics.mean(r[2]["jokers_used"] for r in res), 2),
                          "spins": round(statistics.mean(r[2]["spins"] for r in res), 2),
                          "fragments_from_dismantle": round(statistics.mean(r[2]["frags_dismantle"] for r in res), 1),
                          "dismantled": round(statistics.mean(r[2]["dismantled"] for r in res), 1),
                          "collection_value": {d: round(statistics.mean(r[1][d]["value"] for r in res)) for d in (30, 60, 90)}},
            "pity": {"forced_per_player": round(statistics.mean(r[2]["pity_forced"] for r in res), 2),
                     "max_run_epic": max(r[2]["max_run_epic"] for r in res),
                     "max_run_legendary": max(r[2]["max_run_legendary"] for r in res)},
        }
    free = out["gratuito ativo (10 partidas/dia)"]
    # E5: ganho da Forja no dia 7 (gratuito ativo) contra o mesmo perfil sem Forja, pareado por seed, na MÉDIA de
    # E5_SEEDS seeds (seed, seed+1, …). Decisão do dono em 2026-12-01 (DUR-r3): numa seed só, o ganho oscila ±0,01.
    e5 = []
    for k in range(E5_SEEDS):
        s_ = seed + k
        with_forge = e5_usable7(cat, s_, players, forge=True)
        e5.append([s_, e5_usable7(cat, s_, players, forge=False), with_forge])
    base7 = round(statistics.mean(v[1] for v in e5), 3)
    forge7 = round(statistics.mean(v[2] for v in e5), 3)
    # E6 (PLAN-DOTA86-012): só baús temáticos x só baús comuns, mesma seed e mesma renda
    e6 = {}
    for name, sub_flag in (("gratuito", False), ("VIP", True)):
        rng = random.Random(seed)
        DUR_RNG.seed(seed * 7919 + 17)
        th = [simulate_player(cat, rng, sub_flag, 10, days, themed=True)[0] for _ in range(players)]
        base = out[f"{'VIP' if sub_flag else 'gratuito'} ativo (10 partidas/dia)"]["median_days"]
        med = statistics.median(th) if all(d is not None for d in th) else None
        e6[name] = [base, med, None if (base is None or med is None) else round(1 - med / base, 3)]
    sub = out["VIP ativo (10 partidas/dia)"]
    e2 = free["median_days"]
    e3 = None if (free["median_days"] is None or sub["median_days"] is None) else \
        round(free["median_days"] / sub["median_days"], 3)
    pts = [free["snapshots"][d]["points"] for d in (30, 60, 90)]
    criteria = {
        # meta era 30–60; o dono ampliou em 2026-12-03 ao manter o baú de 6 cartas + 20% (SPEC-DOTA86-042)
        "E2": {"metric": "mediana de dias até o 1º deck a 100% (gratuito ativo)", "value": e2, "target": "30–65",
               "pass": e2 is not None and 30 <= e2 <= 65},
        "E3": {"metric": "VIP progride X vezes o gratuito (dias do gratuito ÷ dias do VIP; PLAN-DOTA86-007)",
               "value": e3, "target": "1.4–1.6", "pass": e3 is not None and 1.4 <= e3 <= 1.6},
        "E4": {"metric": "Pontos parados (gratuito ativo) nos dias 30/60/90", "value": pts,
               "target": "estável", "pass": pts[2] <= max(pts[1] * 1.10, pts[1] + 50)},
        "E5": {"metric": f"itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho); "
                         f"média de {E5_SEEDS} seeds",
               "value": [base7, forge7, round(forge7 - base7, 3)],
               "per_seed": [[s_, b, f, round(f - b, 3)] for s_, b, f in e5],
               "target": "com Forja >= 0.65 e ganho >= +0.04 (PLAN-DOTA86-024 Q14)",
               "pass": forge7 >= 0.65 and round(forge7 - base7, 3) >= 0.04},
        "E6": {"metric": "dias até o 1º deck: só baús comuns → só temáticos (encurtamento), gratuito e VIP",
               "value": e6, "target": "encurtamento <= 20% (PLAN-DOTA86-012)",
               "pass": all(v[2] is not None and v[2] <= 0.20 for v in e6.values())},
    }
    # E8 (PLAN-DOTA86-019 B-002): sorte acumulada. E8a teto da sequência sem Épica+/Lendária (o limite mais o resto do
    # baú em que ele estoura); E8b (a garantia só na 1ª carta) é teste do motor (`tests/test_pity.py`); E8c: E2–E6
    # continuam passando com a garantia ligada.
    tail = max(SHOP_CHEST_CARDS, E.THEMED_CHEST_CARDS) - 1
    cap_e, cap_l = E.PITY["epic"] + tail, E.PITY["legendary"] + tail
    worst_e = max(p["pity"]["max_run_epic"] for p in out.values())
    worst_l = max(p["pity"]["max_run_legendary"] for p in out.values())
    criteria["E8a"] = {"metric": "maior sequência de cartas de baú sem Épica+ / sem Lendária (todos os perfis)",
                       "value": [worst_e, worst_l], "target": f"<= {cap_e} / <= {cap_l}",
                       "pass": (not E.PITY_ENABLED) or (worst_e <= cap_e and worst_l <= cap_l)}
    criteria["E8c"] = {"metric": "E2–E6 continuam passando com a garantia ligada",
                       "value": {k: criteria[k]["pass"] for k in ("E2", "E3", "E4", "E5", "E6")},
                       "target": "todos PASS", "pass": all(criteria[k]["pass"] for k in ("E2", "E3", "E4", "E5", "E6"))}
    # E9 (PLAN-DOTA86-019 B-003): prêmio único das coleções completas. E9a: peso nos Pontos dos primeiros 90 dias
    # (cada perfil); E9b: E2–E6 continuam passando com os prêmios ligados (a comparação com a rodada sem prêmios é o ECON-r8).
    share = {n: round(p["sets"]["points_by_day90"] / p["sets"]["match_points_by_day90"], 3)
             for n, p in out.items() if p["sets"]["match_points_by_day90"]}
    criteria["E9a"] = {"metric": "Pontos de prêmios de coleção até o dia 90 ÷ Pontos de partidas até o dia 90 (por perfil)",
                       "value": share, "target": "<= 0.05",
                       "pass": (not E.SET_REWARDS_ENABLED) or all(v <= 0.05 for v in share.values())}
    criteria["E9b"] = {"metric": "E2–E6 continuam passando com os prêmios de coleção ligados",
                       "value": {k: criteria[k]["pass"] for k in ("E2", "E3", "E4", "E5", "E6")},
                       "target": "todos PASS", "pass": all(criteria[k]["pass"] for k in ("E2", "E3", "E4", "E5", "E6"))}
    # E10 (PLAN-DOTA86-019 B-004, só simulação): cenário candidato ligado. E10a: Patrocínio ≤ 20% dos Pontos de partidas até o
    # dia 90 (D6); E10b: E2–E6 continuam passando com o cenário ligado.
    if any(SCEN.values()):
        crit_ok = all(criteria[k]["pass"] for k in ("E2", "E3", "E4", "E5", "E6"))
        if SCEN["patro"]:
            pshare = {n: round(p["scenarios"]["patro_points_by_day90"] / p["sets"]["match_points_by_day90"], 3)
                      for n, p in out.items() if p["sets"]["match_points_by_day90"]}
            criteria["E10a"] = {"metric": "Pontos de Patrocínio ÷ Pontos de partidas até o dia 90 (por perfil)", "value": pshare,
                                "target": "<= 0.20", "pass": all(v <= 0.20 for v in pshare.values())}
        criteria["E10b"] = {"metric": f"E2–E6 com o cenário ligado {SCEN}", "value": {k: criteria[k]["pass"] for k in ("E2", "E3", "E4", "E5", "E6")},
                            "target": "todos PASS", "pass": crit_ok}
    return {"date": date.today().isoformat(), "players": players, "days": days, "seed": seed,
            "scenario": {**SCEN, "shop_chest_cards": SHOP_CHEST_CARDS, "chest_bonus_rate": CHEST_BONUS_RATE},
            "pity_cards_per_hit": pity_cards_per_hit(seed),
            "economy": {k: getattr(E, k) for k in dir(E) if k.isupper()},
            "criteria": criteria, "profiles": out}


def pity_cards_per_hit(seed: int, chests: int = 200_000) -> dict:
    """Cartas da sorte acumulada por Épica+ e por Lendária, com e sem a garantia."""
    out = {}
    for label, on in (("sem garantia", False), ("com garantia", True)):
        rng = random.Random(seed)
        rars, odds = list(E.RARITY_ODDS), list(E.RARITY_ODDS.values())
        c = {"epic": 0, "legendary": 0}
        cards = epic = leg = 0
        for _ in range(chests):
            nat = rng.choices(rars, odds, k=SHOP_CHEST_CARDS)
            if on:
                rs, c, _f = E.pity_apply(nat, c)
            else:
                rs = nat
            cards += len(rs)
            epic += sum(r in ("epic", "legendary") for r in rs)
            leg += sum(r == "legendary" for r in rs)
        out[label] = {"cartas_por_epica_ou_melhor": round(cards / epic, 1), "cartas_por_lendaria": round(cards / leg, 1)}
    return out


def to_md(rep, rev):
    L = [f"# Economia — simulação r{rev}", "",
         f"Data: {rep['date']} · jogadores por perfil: {rep['players']} · dias: {rep['days']} · seed: {rep['seed']}",
         "Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).", "",
         "| Critério | Métrica | Valor | Alvo | Resultado |", "|---|---|---|---|---|"]
    for k, c in rep["criteria"].items():
        L.append(f"| {k} | {c['metric']} | {c['value']} | {c['target']} | {'PASS' if c['pass'] else 'FALHA'} |")
    L += ["", "| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |",
          "|---|---|---|---|---|---|---|"]
    for name, p in rep["profiles"].items():
        s = p["snapshots"]
        L.append(f"| {name} | {p['median_days']} | {p['completed_share']:.0%} | {p['p25_p75']} | "
                 f"{s[30]['progress']:.0%} / {s[60]['progress']:.0%} / {s[90]['progress']:.0%} | "
                 f"{s[90]['points']} | {s[90]['frags']} |")
    L += ["", "Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:", ""]
    for name, p in rep["profiles"].items():
        u = p["usable_items"]
        L.append(f"- {name}: {u[3]:.0%} / {u[7]:.0%} / {u[14]:.0%}")
    L += ["", "Sorte acumulada (PLAN-DOTA86-019): cartas de baú por Épica+ e por Lendária, em média (200 000 baús de 7 cartas):", ""]
    for label, v in rep["pity_cards_per_hit"].items():
        L.append(f"- {label}: {v['cartas_por_epica_ou_melhor']} por Épica+, {v['cartas_por_lendaria']} por Lendária")
    L.append(f"- limites usados: {rep['economy']['PITY']} (garantia {'ligada' if rep['economy']['PITY_ENABLED'] else 'desligada'})")
    for name, p in rep["profiles"].items():
        L.append(f"- {name}: garantias usadas por jogador {p['pity']['forced_per_player']}; maior sequência sem Épica+ "
                 f"{p['pity']['max_run_epic']}, sem Lendária {p['pity']['max_run_legendary']}")
    if any(rep["scenario"].values()):
        L += ["", f"Cenário candidato do B-004 (só simulação): {rep['scenario']}", ""]
        for name, p in rep["profiles"].items():
            L.append(f"- {name}: {p['scenarios']}")
    L += ["", "Coleções completas (PLAN-DOTA86-019 B-003): prêmio único, resgatado assim que o conjunto fecha:", ""]
    for name, p in rep["profiles"].items():
        s = p["sets"]
        L.append(f"- {name}: {s['done_per_player']} coleções por jogador em {rep['days']} dias; {s['points_per_player']} Pontos e "
                 f"{s['fragments_per_player']} Fragmentos de prêmio; até o dia 90, {s['points_by_day90']} Pontos "
                 f"(de {s['match_points_by_day90']} vindos de partidas)")
    f = rep["economy"]
    L += ["", f"Forja: {'ligada, preços ' + str(f['FORGE_PRICE']) + ', até ' + str(f['DAILY_FORGES']) + ' por dia' if f['FORGE_ENABLED'] else 'desligada'}."]
    L += ["", "Médias por jogador no período:", ""]
    for name, p in rep["profiles"].items():
        L.append(f"- {name}: {p['per_player_avg']}")
    return "\n".join(L) + "\n"


def main():
    global CHEST_BONUS_RATE, SHOP_CHEST_CARDS, E5_SEEDS
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--players", type=int, default=100)
    ap.add_argument("--days", type=int, default=180)
    ap.add_argument("--seed", type=int, default=86)
    ap.add_argument("--rev", type=int, default=0)
    ap.add_argument("--chest-bonus-rate", type=float, default=CHEST_BONUS_RATE, help="chance da carta extra (0 a 1)")
    ap.add_argument("--shop-chest-cards", type=int, default=SHOP_CHEST_CARDS, help="cartas garantidas no baú comum da Loja")
    ap.add_argument("--e5-seeds", type=int, default=E5_SEEDS, help="número de sementes pareadas no E5")
    ap.add_argument("--forge-daily", type=int)
    ap.add_argument("--forge-currency", choices=("fragments", "points"))
    ap.add_argument("--no-forge", action="store_true", help="desliga a Forja (comparação)")
    ap.add_argument("--forge-limits", help="limite diário da Forja gratuito,VIP (ex.: 2,3); muda DAILY_LIMITS só na simulação")
    ap.add_argument("--forge-discovery", action="store_true", help="regra antiga da Forja: basta ter descoberto o item (comparação)")
    ap.add_argument("--item-odds", help="ECON-r13: tabela de raridade só dos itens: hoje (a dos outros tipos), I1, I2, I3 ou comum,rara,épica,lendária em %% (ex.: 90,8.5,1.3,0.2)")
    ap.add_argument("--starter-item-cap", choices=("common", "rare", "epic"), help="ECON-r13: teto de raridade dos itens do pacote inicial")
    ap.add_argument("--pity-no-item", action="store_true", help="ECON-r13: a carta garantida da sorte acumulada nunca é item")
    ap.add_argument("--pro-lock", type=float, help="fração dos pro-players bloqueados no pacote avulso (pior caso da trava da Carreira)")
    ap.add_argument("--stage-days", type=int, help="trava da Carreira: o jogador vence uma etapa a cada N dias")
    ap.add_argument("--singles-windows", type=int, help="janelas de avulsos que o jogador usa por dia (reset de 8 em 8 h: até 3)")
    ap.add_argument("--singles-limit", type=int, help="ECON-r13 (alavanca): cartas avulsas por dia, gratuito (VIP +1)")
    ap.add_argument("--single-price", type=int, help="ECON-r13 (alavanca): preço da carta avulsa em Pontos")
    ap.add_argument("--fusion-scale", type=float, help="ECON-r13 (alavanca): multiplica o custo de fusão em Fragmentos")
    ap.add_argument("--train", action="store_true", help="E1c: os Fragmentos que sobram vão para o Treino dos pros do deck")
    ap.add_argument("--train-reserve", type=int, default=200, help="E1c: Fragmentos guardados para o reparo do dia seguinte")
    ap.add_argument("--repair-price", type=int, help="E1b: Fragmentos por ponto de durabilidade no reparo (hoje 5); só na simulação")
    ap.add_argument("--forge-repair", action="store_true", help="E1: a carga de Forja que sobra vira reparo no item mais gasto")
    ap.add_argument("--skip-days", type=float, default=0.0, help="E1: chance de o jogador não jogar num dia (0,43 = joga ~4 de 7 dias)")
    ap.add_argument("--forge-bank", type=int, default=0, help="E1: acumula cargas de Forja até N vezes o limite diário (0 = não)")
    ap.add_argument("--forge", help="preços da Forja: inicial,comum,rara,épica,lendária; '-' = não forjável (ex.: 0,0,0,-,-)")
    ap.add_argument("--themed-price", type=int, help="preço do baú temático em Pontos (E6; PLAN-DOTA86-012)")
    ap.add_argument("--fixed-durability", action="store_true",
                    help="máximo fixo no meio da faixa (como até o ECON-r6), para comparar com o sorteio (PLAN-DOTA86-017)")
    ap.add_argument("--patro", type=float, help="cenário B-004: liga o Patrocínio na escala dada (1 = tabela-base do simulador)")
    ap.add_argument("--joker", type=float, help="cenário B-004: liga o Coringa (1 = 0,9%% Comum e 0,3%% Rara por carta de baú)")
    ap.add_argument("--spin", type=float, help="cenário B-004: liga o Girar (multiplicador do custo da fusão; 1 = igual)")
    ap.add_argument("--e5-study", type=int, help="mede o ganho do E5 em N seeds seguidas (ruído do critério) e sai")
    ap.add_argument("--set-scale", type=float, help="multiplica a tabela de prêmios das coleções (calibração; PLAN-DOTA86-019 B-003)")
    ap.add_argument("--no-sets", action="store_true", help="desliga o prêmio das coleções completas (comparação; PLAN-DOTA86-019 B-003)")
    ap.add_argument("--pity", help="sorte acumulada: limite da Épica+ e da Lendária (ex.: 40,150); 'off' desliga (PLAN-DOTA86-019)")
    ap.add_argument("--json", help="grava o relatório completo neste arquivo (sem gravar evidência)")
    args = ap.parse_args()
    if not 0 <= args.chest_bonus_rate <= 1 or args.e5_seeds < 1 or args.shop_chest_cards < 1:
        ap.error("use --chest-bonus-rate entre 0 e 1 e valores positivos para --e5-seeds e --shop-chest-cards")
    CHEST_BONUS_RATE = args.chest_bonus_rate
    SHOP_CHEST_CARDS = args.shop_chest_cards
    E5_SEEDS = args.e5_seeds
    for k in ("patro", "joker", "spin"):
        if getattr(args, k):
            SCEN[k] = getattr(args, k)
    if args.no_sets:
        E.SET_REWARDS_ENABLED = False
    if args.set_scale:
        E.SET_REWARD_BANDS = tuple((top, (max(1, round(p * args.set_scale)), max(1, round(f * args.set_scale))))
                                   for top, (p, f) in E.SET_REWARD_BANDS)
    if args.pity:
        if args.pity == "off":
            E.PITY_ENABLED = False
        else:
            e_, l_ = (int(x) for x in args.pity.split(","))
            E.PITY = {"epic": e_, "legendary": l_}
    global DUR_MODE
    if args.fixed_durability:
        DUR_MODE = "fixed"
    if args.no_forge:
        E.FORGE_ENABLED = False
    if args.forge_currency:
        E.FORGE_CURRENCY = args.forge_currency
    if args.forge_daily is not None:
        E.DAILY_FORGES = args.forge_daily
        E.DAILY_LIMITS["free"]["forges"] = args.forge_daily       # antes só mudava a constante, que o simulador não lia
    if args.forge_limits:
        free_f, vip_f = (int(x) for x in args.forge_limits.split(","))
        E.DAILY_LIMITS["free"]["forges"], E.DAILY_LIMITS["vip"]["forges"] = free_f, vip_f
    global FORGE_POSSESSION
    FORGE_POSSESSION = not args.forge_discovery
    if args.item_odds:
        if args.item_odds == "hoje":
            E.ITEM_RARITY_ODDS = None
        elif args.item_odds in ITEM_ODDS_PRESETS:
            E.ITEM_RARITY_ODDS = dict(ITEM_ODDS_PRESETS[args.item_odds])
        else:
            vals = [float(x) / 100 for x in args.item_odds.split(",")]
            assert len(vals) == 4 and abs(sum(vals) - 1) < 1e-6, "--item-odds: quatro valores em %, somando 100"
            E.ITEM_RARITY_ODDS = dict(zip(RAR, vals))
    if args.starter_item_cap:
        E.STARTER_ITEM_MAX_RARITY = args.starter_item_cap
    if args.pity_no_item:
        E.PITY_NO_ITEM = True
    if args.pro_lock:
        global PRO_LOCK
        PRO_LOCK = args.pro_lock
    if args.singles_limit is not None:
        E.DAILY_LIMITS["free"]["singles"] = args.singles_limit
        E.DAILY_LIMITS["vip"]["singles"] = args.singles_limit + 1
    if args.stage_days:
        global STAGE_DAYS
        STAGE_DAYS = args.stage_days
        CAREER.update(pve.career_pros(load_catalog()))
    if args.singles_windows:
        for plan in ("free", "vip"):
            E.DAILY_LIMITS[plan]["singles"] *= args.singles_windows
    if args.single_price:
        E.SINGLE_CARD_PRICE = args.single_price
    if args.fusion_scale:
        E.FUSION_COST = {k: max(1, round(v * args.fusion_scale)) for k, v in E.FUSION_COST.items()}
    TRAIN["on"], TRAIN["reserve"] = bool(args.train), args.train_reserve
    if args.repair_price:
        E.REPAIR_FRAGMENTS_PER_POINT = args.repair_price
    FORGE_SCEN["repair"], FORGE_SCEN["bank"], FORGE_SCEN["skip"] = bool(args.forge_repair), args.forge_bank, args.skip_days
    if args.forge:
        E.FORGE_PRICE = dict(zip(("initial", *RAR), (None if x == "-" else int(x) for x in args.forge.split(","))))
    if args.themed_price:
        E.THEMED_CHEST_PRICE = args.themed_price
    if args.e5_study:
        cat = load_catalog()
        gains = []
        for k in range(args.e5_study):
            s_ = args.seed + k
            with_forge = e5_usable7(cat, s_, args.players, forge=True)
            gains.append((s_, e5_usable7(cat, s_, args.players, forge=False), with_forge))
        g = [round(w - b, 3) for _, b, w in gains]
        mean, sd = statistics.mean(g), statistics.pstdev(g)
        print(f"E5 em {len(g)} seeds ({args.players} jogadores, 14 dias): ganho médio {mean:.3f}, desvio {sd:.3f}, "
              f"mínimo {min(g):.3f}, máximo {max(g):.3f}; seeds com ganho >= 0,05: {sum(x >= 0.05 for x in g)}/{len(g)}")
        print("por seed:", [(s_, round(w - b, 3)) for s_, b, w in gains])
        print("médias móveis de 3 seeds:", [round(statistics.mean(g[i:i + 3]), 3) for i in range(len(g) - 2)])
        return
    rep = run(args.players, args.days, args.seed)
    rep["durability_mode"] = DUR_MODE
    if args.json:
        Path(args.json).write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, c in rep["criteria"].items():
        print(f"{k} {'PASS ' if c['pass'] else 'FALHA'} {c['metric']}: {c['value']} (alvo {c['target']})")
    for name, p in rep["profiles"].items():
        print(name, "| mediana", p["median_days"], "| completaram", p["completed_share"], "|", p["snapshots"],
              "|", p["per_player_avg"])
    if args.rev:
        ev = ROOT / ".atena" / "evidence"
        (ev / f"ECON-r{args.rev}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
        (ev / f"ECON-r{args.rev}.md").write_text(to_md(rep, args.rev), encoding="utf-8")
        print("evidência gravada em", ev)


if __name__ == "__main__":
    main()
