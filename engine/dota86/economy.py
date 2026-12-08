"""Parâmetros de economia do Dota86 (PLAN-DOTA86-003). Balancear aqui; o M1 reaproveita.

Moedas: Pontos (loja de colecionáveis, vêm do combate) e Fragmentos (loja de combate, vêm de
desmontar cartas e de desempenho). Marizetes (dinheiro real) nunca compram Pontos nem Fragmentos.
Valores calibrados pelo simulador de economia (ECON-r1, 2026-11-30).
"""

# --- Pontos (loja de colecionáveis) --------------------------------------
# --- VIP (PLAN-DOTA86-007, aprovado em 2026-11-30) ------------------------
# O VIP (3 Marizetes por mês) acelera a progressão em relação ao plano gratuito:
# a fórmula de combate é a mesma para todos. Valores calibrados no simulador de economia (ECON-r4).
SINGLES_RESET_HOURS = 8      # o limite de pacotes avulsos vale por janela: 00h, 08h e 16h no fuso do jogo
DAILY_LIMITS = {
    "free": {"full_reward_matches": 10, "chests": 5, "free_chests": 1, "forges": 1, "singles": 5, "training_xp": 500},
    "vip": {"full_reward_matches": 15, "chests": 8, "free_chests": 2, "forges": 2, "singles": 5, "training_xp": 750},
}
VIP_REWARD_MULT = 1.5               # Pontos, Fragmentos e XP do pro por partida
VIP_FIRST_CLEAR_MULT = 1.5          # 1ª vitória nas etapas do circuito PvE
VIP_TRIAL_DAYS = 3                  # cortesia ao fechar o Circuito Amador (uma vez por conta)


def tier(vip: bool) -> str:
    return "vip" if vip else "free"


def limits(vip: bool) -> dict:
    return DAILY_LIMITS[tier(vip)]


def reward_mult(vip: bool) -> float:
    return VIP_REWARD_MULT if vip else 1.0


POINTS_WIN = 30
POINTS_LOSS = 10                    # derrota rende ~1/3
DAILY_FULL_REWARD_MATCHES = DAILY_LIMITS["free"]["full_reward_matches"]   # depois disso, recompensa reduzida
AFTER_CAP_MULT = 0.25

CHEST_PRICE = 60                    # Pontos
CHEST_CARDS = 7                     # pacote inicial e recompensas da Carreira
SHOP_CHEST_CARDS = 6                # cartas garantidas no baú comum da Loja, incluindo o grátis
CHEST_BONUS_RATE = 0.20             # SPEC-DOTA86-042: uma carta extra no baú comum da Loja

# Pacote inicial (PLAN-DOTA86-013, D1–D2; substitui os baús com tema do PLAN-012): a conta nasce sem cartas
# e abre 5 baús comuns aleatórios de CHEST_CARDS cartas, um a um, com as chances normais. Piso invisível só
# contra o pior caso: ao abrir o último baú, a coleção chega a STARTER_FLOOR pros e heróis distintos.
# O resto do deck sai do caminho do colecionador, pago pelo kit do dia 1 (critério E7′, tools/collector_sim.py).
STARTER_CHESTS = 5
STARTER_FLOOR = {"pro": 3, "hero": 3}
# Cartas diferentes garantidas, em qualquer posição: o time que abre o Modo Carreira (PLAN-DOTA86-073 §9-B, C3).
STARTER_DISTINCT = {"pro": 5, "hero": 5}
STARTER_KIT_POINTS = 160
STARTER_KIT_FRAGMENTS = 10
# Garantias antigas do PLAN-001 §8.1 (pve.starter_pack): só para os bots e testes de referência.
STARTER_INITIAL_ITEMS = 5
STARTER_COMPLETE_ITEMS = 3

# Baús temáticos (PLAN-DOTA86-012, D4–D5): mais caros, só em Pontos, contam no limite diário de baús.
# Cartas do tema com as chances normais de raridade (sem garantia de raridade). Preço calibrado no ECON-r5
# dentro de 80–140 (critério E6).
THEMED_CHEST_CARDS = 5
THEMED_CHEST_PRICE = 80             # Pontos (ECON-r5: neutro contra o baú comum, E6)
THEMED_CHESTS = {
    "pros": {"label": "Baú de Pro-players", "types": ("pro",)},
    "heroes": {"label": "Baú de Heróis", "types": ("hero",)},
    "items": {"label": "Baú de Itens", "types": ("item_complete",)},
    "position": {"label": "Baú de Posição", "types": ("pro", "hero")},   # pros e heróis aptos à posição escolhida
}

# Carta avulsa (PLAN-003 §4.1): cópia Comum de uma carta escolhida, na loja de colecionáveis.
SINGLE_CARD_PRICE = 30              # Pontos (era 40; PLAN-024 F1b, ECON-r13: compensa os itens fortes mais raros nos baús)

CARD_TYPE_WEIGHTS = {               # o que sai em cada carta do baú
    "item_complete": 0.35,
    "item_initial": 0.25,
    "hero": 0.18,
    "pro": 0.17,
    "team": 0.05,
}
RARITY_ODDS = {"common": 0.70, "rare": 0.22, "epic": 0.07, "legendary": 0.01}

# --- Raridade dos itens (PLAN-DOTA86-024 F1): item forte tem de ser raro nas caixas; o resto vem de avulsa + fusão ------------
# Valores escolhidos na ECON-r13 (tabela I2 + teto Rara + garantia sem item). O simulador ainda os desliga/troca por opção
# (`--item-odds hoje|I1|I2|I3`, `--starter-item-cap`, `--pity-no-item`) para comparar.
#   ITEM_RARITY_ODDS: chances de raridade só para itens (iniciais e completos); None = as mesmas dos outros tipos.
#   STARTER_ITEM_MAX_RARITY: teto de raridade dos itens dos baús do pacote inicial (ex.: "rare" = nenhum item Épico+); None = sem teto.
#   PITY_NO_ITEM: a carta garantida da sorte acumulada nunca é item (senão a garantia desfaria o item raro).
#                 Exceção: no Baú de Itens, que só traz itens, a garantida é um item (PLAN-DOTA86-074 A1).
ITEM_RARITY_ODDS: dict | None = {"common": 0.90, "rare": 0.085, "epic": 0.013, "legendary": 0.002}
STARTER_ITEM_MAX_RARITY: str | None = "rare"
PITY_NO_ITEM = True


def is_item(kind: str) -> bool:
    return kind.startswith("item")


def rarity_odds(kind: str) -> dict:
    """Chances de raridade para uma carta deste tipo ("item", "item_complete", "item_initial", "pro", "hero", "team")."""
    return ITEM_RARITY_ODDS if ITEM_RARITY_ODDS is not None and is_item(kind) else RARITY_ODDS


def clamp_starter_item(kind: str, rarity: str) -> str:
    """Pacote inicial: item acima do teto vira o teto (PLAN-024 F1); outros tipos não mudam."""
    cap = STARTER_ITEM_MAX_RARITY
    if cap is None or not is_item(kind):
        return rarity
    order = list(RARITY_ODDS)
    return cap if order.index(rarity) > order.index(cap) else rarity


def draw_non_item_kind(rng) -> str:
    """Tipo de uma carta garantida quando a sorte acumulada não pode ser item: sorteado entre os tipos que não são item."""
    kinds = [t for t in CARD_TYPE_WEIGHTS if not is_item(t)]
    return rng.choices(kinds, [CARD_TYPE_WEIGHTS[t] for t in kinds])[0]

# --- Coleções completas (PLAN-DOTA86-019 B-003, D4–D5) ---------------------------------------------
# Prêmio ÚNICO por conjunto do álbum (time, edição, posição, atributo, loja), resgatado à mão; cresce com o tamanho do
# conjunto. É a exceção à regra "conquista não paga moeda" (PLAN-013 D8): quem paga é o resgate, não a conquista.
# Faixas: (tamanho máximo do conjunto, (Pontos, Fragmentos)). Calibradas no ECON-r9: a tabela inicial (20/5 a 160/40) pagava
# ~11% dos Pontos de partidas até o dia 90 e reprovava o E5; esta (escala 0,33) paga ~3,5% (gratuito ativo) e ~5,5% (casual).
SET_REWARDS_ENABLED = True
SET_REWARD_BANDS = ((4, (7, 2)), (9, (13, 3)), (14, (26, 7)), (19, (40, 10)), (10 ** 6, (53, 13)))


def set_reward(size: int) -> tuple[int, int]:
    """(Pontos, Fragmentos) do prêmio único de um conjunto com `size` cartas."""
    return next(r for top, r in SET_REWARD_BANDS if size <= top)


def card_value(rarity: str) -> int:
    """Valor de uma carta na coleção (D4): o mesmo do desmontar, igual para pro, herói, item e time."""
    return DISMANTLE[rarity]


# --- Sorte acumulada (PLAN-DOTA86-019 B-002) -------------------------------------------------------
# Dois contadores por conta: cartas de baú desde a última Épica ou melhor, e desde a última Lendária. Passou do
# limite, a garantia vale para a PRIMEIRA carta do próximo baú aberto (nunca no meio de um baú). Conta só cartas de
# baú (comum, grátis e temático); o pacote inicial, a carta avulsa e a Forja ficam de fora. Gratuito e VIP iguais.
# Valores iniciais: calibrados no ECON-r8 (E8).
PITY_ENABLED = True
PITY = {"epic": 40, "legendary": 150}
_RARITY_RANK = {"common": 0, "rare": 1, "epic": 2, "legendary": 3}


def pity_apply(rarities, counters, pity=None):
    """Aplica a sorte acumulada a um baú. `rarities`: raridades sorteadas, na ordem das cartas; `counters`:
    {"epic": n, "legendary": n}. Devolve (raridades finais, contadores novos, raridade garantida ou None).

    A garantia só mexe na 1ª carta e nunca a rebaixa: se ela já saiu à altura, o sorteio normal cumpriu a garantia.
    Lendária vencida tem prioridade e também zera o contador da Épica; uma Épica garantida não zera o da Lendária."""
    pity = PITY if pity is None else pity
    rs, c, forced = list(rarities), dict(counters), None
    if PITY_ENABLED and rs:
        due = "legendary" if c["legendary"] >= pity["legendary"] else "epic" if c["epic"] >= pity["epic"] else None
        if due and _RARITY_RANK[rs[0]] < _RARITY_RANK[due]:
            rs[0] = forced = due
    for r in rs:
        c["epic"] += 1
        c["legendary"] += 1
        if _RARITY_RANK[r] >= 2:
            c["epic"] = 0
        if r == "legendary":
            c["legendary"] = 0
    return rs, c, forced

# --- Fragmentos (loja de combate) ---------------------------------------
FRAGMENTS_WIN = 4                   # desempenho: vitória
FRAGMENTS_THRONE_BONUS = 2          # desempenho: vitória por trono antes do late
DISMANTLE = {"common": 10, "rare": 30, "epic": 90, "legendary": 270}
FUSION_COPIES = 2                   # cópias iguais da mesma raridade para subir um degrau
FUSION_COST = {"rare": 10, "epic": 30, "legendary": 90}   # Fragmentos para fundir NESTA raridade
FUSE_BATCH_MAX = 20                 # pares por pedido de fusão em lote (PLAN-DOTA86-019 S-002); mesmo custo por par
# --- XP do pro (proposta aprovada em 2026-11-30) -------------------------
PRO_XP_WIN = 30                     # por pro do deck, por partida (mesma redução após o limite diário)
PRO_XP_LOSS = 10
XP_PER_LEVEL_STEP = 50              # subir do nível n para n+1 custa 50 × n XP (1→20: 9.500 XP)
TRAINING_XP_PER_FRAGMENT = 5        # treino na loja de combate


def pro_levels_up(rarity: str) -> bool:
    """Pro-player Comum não ganha XP, nem em treino nem em partida (PLAN-DOTA86-066 C1). O XP que já tem fica (C2).
    Vale para cartas de jogador; os bots do Modo Carreira têm o nível deles na escalação."""
    return rarity != "common"


def level_from_xp(xp: int, max_level: int = 20) -> int:
    """Nível alcançado com o XP total (sem o teto de raridade, que o motor aplica no combate)."""
    level, need = 1, XP_PER_LEVEL_STEP
    while level < max_level and xp >= need:
        xp -= need
        level += 1
        need = XP_PER_LEVEL_STEP * level
    return level


# Reparo por Fragmentos (a queima continua sendo a via barata). 5 → 4 em 2026-12-02 (PLAN-DOTA86-022 E1b, ECON-r11/r12): o
# reparo era 87–93% de tudo que se gasta em Fragmentos; a 4 ele cai ~9% (gratuito) e ~20% (VIP) por partida e E2–E6 não se mexem.
REPAIR_FRAGMENTS_PER_POINT = 4

# --- Forja (PLAN-DOTA86-005, opção C aprovada em 2026-11-30; valores do ECON-r2) ----------
# Item que o jogador TEM na coleção agora (uma cópia que não é da Forja; desde 2026-12-02, antes bastava ter descoberto) pode
# ser forjado: cópia Comum, que não funde
# nem desmonta, mas pode ser queimada. Calibrada no ECON-r2: paga em Fragmentos ou Pontos, a Forja
# disputa a moeda da fusão (ou dos baús), atrasa o gratuito mais que o assinante e quebra E2/E3. Grátis e
# com limite diário, ela só economiza reparo. Só entram itens de raridade-base Rara (B-006).
FORGE_ENABLED = True
FORGE_CURRENCY = "fragments"         # moeda quando o preço é > 0 ("fragments" ou "points")
FORGE_PRICE = {"initial": None, "common": None, "rare": 0, "epic": None, "legendary": None}

# --- Circuito PvE (SPEC-DOTA86-005, M1.3) ---------------------------------
# 1ª vitória em cada etapa (uma vez por conta; não conta no limite diário). Por circuito 1–5 (provisório até o B-008c).
PVE_FIRST_CLEAR = {1: (20, 5), 2: (30, 10), 3: (35, 12), 4: (40, 15), 5: (60, 20)}     # (Pontos, Fragmentos)
# Ao fechar o circuito (1ª vitória na etapa final): baús abertos na hora + Fragmentos.
PVE_CIRCUIT_CLEAR = {1: (1, 20), 2: (1, 30), 3: (1, 40), 4: (2, 50), 5: (3, 80)}       # (baús, Fragmentos)


def draw_chest_slots(rng, n: int = CHEST_CARDS) -> list[tuple[str, str]]:
    """O que sai em cada carta de um baú: [(tipo, raridade)] com as chances acima."""
    types = list(CARD_TYPE_WEIGHTS)
    out = []
    for _ in range(n):
        t = rng.choices(types, [CARD_TYPE_WEIGHTS[x] for x in types])[0]
        odds = rarity_odds(t)
        out.append((t, rng.choices(list(odds), list(odds.values()))[0]))
    return out


def draw_rarity(rng, kind: str | None = None) -> str:
    """Raridade de uma carta; com `kind` usa a tabela do tipo (itens podem ter a sua)."""
    odds = rarity_odds(kind) if kind else RARITY_ODDS
    return rng.choices(list(odds), list(odds.values()))[0]


# --- PvP assíncrono (SPEC-DOTA86-008 §3 e §12, M2.2) ----------------------------------------------
# A partida PvP paga como a do PvE e divide o MESMO limite diário de recompensa cheia (MM5: E2–E5 não mudam).
PVP_DEFENSE_WIN_POINTS = 5          # Pontos ao defensor por defesa vencida (partida ranqueada)
PVP_DEFENSE_DAILY = 5               # defesas pagas por dia
PVP_RANKED_PER_DEFENDER = 3         # partidas ranqueadas por dia contra o mesmo defensor (anti-abuso)
PVP_OFFER_HOURS = 1                 # a lista de oponentes troca no máximo 1× por hora
PVP_IDLE_DAYS = 14                  # defesa de quem não joga há 14 dias sai da busca

# --- MMR da Ranked (SPEC-DOTA86-019, M5). AINDA NÃO LIGADO no jogo: a API segue com o Elo de `strength` até a M5.2.
MMR_START = 2000
MMR_INDEX_BAND = 8.0                # lista: só decks com índice de força (0–20) a até esta distância…
MMR_MATCH_RANGE = 500               # "mesmo nível": diferença máxima de MMR; sem ninguém, bot (±10)
MMR_BOT_WIN = 10                    # vitória contra bot (dono, 2026-12-02); sem dobro e sem contar na calibração
MMR_BOT_LOSS = 10                   # derrota contra bot (dono, 2026-12-02)
MMR_NEAREST_POOL = 6                # …e, dentro disso, os N de MMR mais próximo (sorteia a lista entre eles)
MMR_BASE = 50                       # variação = BASE × (resultado − esperado): ±25 entre MMR iguais
MMR_SCALE = 1000                    # diferença de MMR que dá 10:1 no esperado
MMR_MIN_STEP, MMR_MAX_STEP = 10, 40
MMR_CALIBRATION = 10                # primeiras partidas ranqueadas, valendo MMR_CALIBRATION_MULT
MMR_CALIBRATION_MULT = 2
MMR_STARS = 5
# (piso, nome, pontos por estrela); a última não tem estrelas. Tabela inspirada na comunidade do Dota 2 (R5a: não oficial)
MMR_MEDALS = ((0, "Arauto", 154), (770, "Guardião", 154), (1540, "Cruzado", 154), (2310, "Arconte", 154),
              (3080, "Lenda", 154), (3850, "Ancestral", 154), (4620, "Divino", 200), (5620, "Imortal", 0))


# --- Produtos com Marizetes (PLAN-DOTA86-004) ------------------------------
# Marizetes nunca compram Pontos, Fragmentos, cartas, raridade ou vantagem de combate (PLAN-003 §4.4).
# Aqui só a assinatura; as Melhorias por Marizete (PLAN-DOTA86-038) têm os produtos em perks.py.
# O preço que vale é o do central (carteira); este é o preço esperado, mostrado antes do orçamento.
# Pacotes (PLAN-DOTA86-060 B-004): mês de 30 dias a 3 Marizetes;
# pacotes de 1, 3 e 6 meses SEM desconto (15 e 30), só para pagar de uma vez; soma ao que restar, sem reembolso nem
# renovação automática. O central precisa ter os mesmos produtos e preços (passagem S2); até lá os pacotes ficam
# escondidos (settings.WALLET_BUNDLES_ENABLED). O pacote de 12 meses deixou de existir.
VIP_MONTH_PRICE = 3
VIP_MONTH_DAYS = 30
VIP_BUNDLE_DISCOUNT = {1: 0.0, 3: 0.0, 6: 0.0}


def _vip_product(months: int) -> dict:
    label = "1 mês" if months == 1 else f"{months} meses"
    return {"label": f"Dotinha+ ({label})", "price": round(VIP_MONTH_PRICE * months * (1 - VIP_BUNDLE_DISCOUNT[months])),
            "days": VIP_MONTH_DAYS * months, "months": months, "bundle": months > 1}


MARIZETE_PRODUCTS = {("dota86_vip" if m == 1 else f"dota86_vip_{m}m"): _vip_product(m) for m in VIP_BUNDLE_DISCOUNT}


# Nomes antigos = valores do gratuito (ferramentas e testes que não distinguem o nível)
DAILY_SINGLE_CARDS = DAILY_LIMITS["free"]["singles"]
DAILY_TRAINING_XP = DAILY_LIMITS["free"]["training_xp"]
DAILY_FORGES = DAILY_LIMITS["free"]["forges"]
DAILY_CHESTS = {t: v["chests"] for t, v in DAILY_LIMITS.items()}
DAILY_FREE_CHESTS = {t: v["free_chests"] for t, v in DAILY_LIMITS.items()}
