"""Constantes de regra do Dota86. Balancear aqui, não na lógica.

Referências: .atena/vault/canon/PLAN-DOTA86-001.md §4–5 e PLAN-DOTA86-002-farm.md.
"""

PHASES = ("early", "mid", "late")
POSITIONS = (1, 2, 3, 4, 5)
MAX_ITEMS = 6
MAX_LEVEL = 20

# --- Poder (PW) -----------------------------------------------------------
# Item comprado vale ×1,0 (o antigo multiplicador por fase saiu: o farm faz esse papel).
MAIN_ATTR_WEIGHT = 1.0
OFF_ATTR_WEIGHT = 0.3
# Herói universal: soma dos atributos × SUM + maior atributo do item × MAX.
# Calibrado para empatar com heróis de atributo único quando a build é otimizada.
UNIVERSAL_SUM_WEIGHT = 0.45
UNIVERSAL_MAX_WEIGHT = 0.35
PRO_LEVEL_BONUS = 0.01               # +1% por nível

SYN_SIGNATURE = 1.15                 # herói no pool assinatura do pro
SYN_APT = 1.00                       # herói apto para a posição do slot
SYN_INAPT = 0.80                     # herói fora das posições aptas
PRO_OFF_POSITION = 0.90              # pro jogando fora da própria posição

TEAM_BONUS = {0: 0.0, 1: 0.0, 2: 0.03, 3: 0.06, 4: 0.09, 5: 0.12}
TEAM_SIGNATURE_TACTIC_BONUS = 0.05   # na fase favorecida pela tática
TEAM_SIGNATURE_BALANCED_BONUS = 0.02 # assinatura "equilibrada": bônus menor em todas as fases

# --- Táticas pré-jogo -----------------------------------------------------
# mult: PW por fase · push_mult: empurrão por fase · gold_mult: renda por fase
# tower_gold: ouro por herói do time a cada duelo vencido (early/mid)
# mid_gold_bonus: fração extra do bônus de duelo para o mid quando vence a lane mid
TACTICS = {
    "balanced": {
        "label": "Equilibrada",
        "mult": {"early": 1.04, "mid": 1.04, "late": 1.04},
        "push_mult": {"early": 1.00, "mid": 1.00, "late": 1.00},
        "gold_mult": {"early": 1.00, "mid": 1.00},
        "tower_gold": 0,
        "mid_lane_weight": 1.0,
        "mid_gold_bonus": 0.0,
        "favored": None,
    },
    "early_push": {
        "label": "Push cedo",
        "mult": {"early": 1.12, "mid": 1.05, "late": 0.85},
        "push_mult": {"early": 1.20, "mid": 1.20, "late": 1.00},
        "gold_mult": {"early": 1.00, "mid": 1.00},
        "tower_gold": 150,
        "mid_lane_weight": 1.0,
        "mid_gold_bonus": 0.0,
        "favored": "early",
    },
    "farm_late": {
        "label": "Farmar para o late",
        "mult": {"early": 0.90, "mid": 1.00, "late": 1.20},
        "push_mult": {"early": 1.00, "mid": 1.00, "late": 1.00},
        "gold_mult": {"early": 1.50, "mid": 1.50},
        "tower_gold": 0,
        "mid_lane_weight": 1.0,
        "mid_gold_bonus": 0.0,
        "favored": "late",
    },
    "gank_mid": {
        "label": "Gank mid",
        "mult": {"early": 1.00, "mid": 1.12, "late": 0.90},
        "push_mult": {"early": 1.00, "mid": 1.00, "late": 1.00},
        "gold_mult": {"early": 1.00, "mid": 1.00},
        "tower_gold": 0,
        "mid_lane_weight": 1.5,
        "mid_gold_bonus": 0.5,
        "favored": "mid",
    },
}

# --- Partida e barra de push ---------------------------------------------
PUSH_LIMIT = 100.0
MARGIN_SCALE = 8.0      # margem relativa (a-b)/(a+b) × escala, limitada a 1
PUSH_STAT_SCALE = 0.5   # fator de push = 1 + (push médio dos participantes / 10) × escala
# Variação por duelo (revisão da D1, aprovada em 2026-11-30): cada lado rola um fator
# uniforme em [1 − v, 1 + v] sobre o PW do duelo. Só com seed; a mesma seed reproduz a partida.
DUEL_VARIANCE = 0.10
# High ground: empurrar além deste ponto da barra (rumo à base inimiga) rende menos.
HIGH_GROUND_THRESHOLD = 50.0
HIGH_GROUND_PUSH_MULT = 0.6

# Duelos por fase: (id, rótulo, posições do lado A, posições do lado B, peso de push)
DUELS = {
    "early": [
        ("safe", "Safe × Off", (1, 5), (3, 4), 35.0),
        ("mid", "Mid × Mid", (2,), (2,), 35.0),
        ("off", "Off × Safe", (3, 4), (1, 5), 35.0),
    ],
    "mid": [
        ("safe", "Safe × Off", (1, 5), (3, 4), 25.0),
        ("mid", "Mid × Mid", (2,), (2,), 25.0),
        ("off", "Off × Safe", (3, 4), (1, 5), 25.0),
        ("fight3", "Luta 3v3", (2, 4, 5), (2, 4, 5), 40.0),
    ],
    "late": [
        ("fight5", "Teamfight 5v5", (1, 2, 3, 4, 5), (1, 2, 3, 4, 5), 65.0),
    ],
}

# --- Partida por lutas (DESIGN-DOTA86-027, SPEC-DOTA86-022) --------------
# Chave do motor: "fights" (em uso desde o B-007b, SPEC-DOTA86-031) ou "duels" (anterior). Números das lutas são chutes
# iniciais, sem calibração: não publicar antes do B-008 recalibrar os bots.
MATCH_ENGINE = "fights"
# Combate novo (PLAN-DOTA86-075), entregue por lotes e desligado até o dono ligar. Já muda os preços (lote 0:
# data/seed/prices_742.json e venda pela metade) e as regras de build (lote A: dota86/builds.py).
COMBAT_V2 = False
# Trilhas do ponto de vista de A, com as posições de cada lado na rota (early).
FIGHT_LANES = {
    "top": {"A": (3, 4), "B": (1, 5)},
    "mid": {"A": (2,), "B": (2,)},
    "bot": {"A": (1, 5), "B": (3, 4)},
}
FIGHT_TOWER_HP = (4.0, 5.0, 6.0)   # T1, T2, T3 de cada trilha, em pontos de push (não se recuperam)
FIGHT_THRONE_HP = 8.0              # um trono por lado
# Barracas do combate novo (PLAN-075 §7, SPEC-DOTA86-075-E): uma por trilha, entre a T3 e o trono. Chutes iniciais.
FIGHT_BARRACKS_HP = 5.0
SUPER_WAVE_DAMAGE = 0.2            # onda de super creeps no trono, por trilha aberta e por confronto
MEGA_WAVE_DAMAGE = 0.8             # as três barracas caídas: mega creeps, sem condição de vivos
MEGA_PUSH_MULT = 1.25
# Vantagens entre heróis (lote F): leve +3%, forte +6%; a soma do time fica em ±12%; na rota, 10% a mais de last hits
COUNTER_FORCE = {"light": 0.03, "strong": 0.06}
COUNTER_CAP = 0.12
COUNTER_LH_MULT = 1.10
# Itens de time e mapa (lote H): chutes, sem calibrar
TROPA_PUSH = 0.5                  # dano por ponto de TROPA do time em estrutura
SPLIT_PUSH = 0.5                  # empurrão de quem está fora da luta
FIGHT_ANCIENT_HP = (6.0, 6.0)       # duas torres do ancient por lado, compartilhadas pelas trilhas (E2-a)
# E2-b: high-ground do ancient e tiro das torres (chutes, sem calibrar)
ANCIENT_SHOT_HIGH = 0.35           # chance de abate de cada tiro com o high-ground ativo (defensor ainda tem barraca)
ANCIENT_SHOT_LOW = 0.10            # com as três barracas caídas (mega creeps)
ANCIENT_HG_TOWER_MULT = 0.5        # com o high-ground ativo as torres do ancient levam metade do dano
SUPERLATE_WAVE_MULT = 1.5
# High-ground na barraca (pedido do dono, 2026-12-08): com defensor vivo, o dano na barraca cai; sem defensor, é cheio.
BARRACKS_HG_DAMAGE = 0.75         # multiplicador do dano na barraca enquanto a defesa tem alguém vivo
BARRACKS_HG_FIGHT = 1.15          # peso do poder de quem defende a barraca da trilha, na luta
BARRACKS_GOLD = (100, 225)         # (extra de quem bate, cada herói do time)
# trilha (do ponto de vista de A) de cada farmador, na ordem de prioridade: rota segura, meio, rota difícil
FARM_LANES = {"A": ("bot", "mid", "top"), "B": ("top", "mid", "bot")}
FIGHT_EARLY_END = 10.0             # minutos do relógio da partida
FIGHT_MID_END = 25.0
FIGHT_EARLY_ROUNDS = 3             # rodadas de rota contra rota
FIGHT_STEP = {"early": 3.0, "mid": 1.7, "late": 2.2}      # minutos entre confrontos
# (heróis por lado, peso) das lutas sorteadas
FIGHT_SIZES = {
    "mid": ((1, 25), (2, 30), (3, 30), (4, 10), (5, 5)),
    "late": ((1, 5), (2, 10), (3, 15), (4, 30), (5, 40)),
}
FIGHT_POWER_K = 4.0                # quanto a diferença de poder pesa em cada abate
FIGHT_RETREAT = 0.35               # chance de o lado em desvantagem fugir depois de um abate
FIGHT_ACE_MULT = 2.0               # time inimigo inteiro morto: push mais rápido
FIGHT_RESPAWN_BASE = 0.4           # minutos para voltar: base + por minuto de partida
FIGHT_RESPAWN_PER_MIN = 0.045
FIGHT_ESCALATE_AT = 45.0           # depois disso o push cresce (+100% a cada FIGHT_ESCALATE_SPAN minutos)
FIGHT_ESCALATE_SPAN = 10.0
FIGHT_FORCE_AT = 70.0              # depois disso só lutas completas, sem fuga
FIGHT_KILL_GOLD = 200.0
# Quatro fases do combate novo (SPEC-DOTA86-075-B): early 0–12, mid 12–25, late 25–40, super-late daí em diante.
# O super-late é fase da partida, sem número de poder novo: heróis, táticas, itens e pros usam o de late.
SUPERLATE = "superlate"
MATCH_PHASES = PHASES + (SUPERLATE,)
FIGHT_V2_EARLY_END = 12.0
FIGHT_V2_EARLY_ROUNDS = 4
FIGHT_V2_LATE_END = 40.0
FIGHT_V2_SUPER_STEP = 2.2
FIGHT_V2_SUPER_SIZES = ((4, 10), (5, 90))      # quase só 5x5
FIGHT_V2_SUPER_RESPAWN_MULT = 1.25
# estatística de apresentação (PLAN-DOTA86-030): não muda o resultado da luta
FIGHT_HERO_HP = 1000.0             # "vida" de um herói: base + por minuto de partida
FIGHT_HERO_HP_PER_MIN = 40.0
FIGHT_KILLER_SHARE = 0.6           # parte do dano de um abate que fica com quem matou (o resto: assistências)
FIGHT_CHIP_DAMAGE = 0.25           # dano nos sobreviventes do outro lado, em fração da vida de cada um

# Economia do combate novo (PLAN-075 §4 e §4A, SPEC-DOTA86-075-C). Referências do Dota 2, sem calibração.
PASSIVE_GOLD = 90.0                # por minuto, confiável (a morte não leva)
PASSIVE_XP = 50.0                  # por minuto, inclusive mortos
# creep: (ouro médio, crescimento do ouro a cada CREEP_GROWTH_EVERY, XP)
CREEPS = {"melee": (36.5, 1.5, 57), "ranged": (47.5, 6.0, 69), "siege": (87.0, 0.0, 88)}
SUPER_CREEPS = {"melee": (23.0, 0.0, 25), "ranged": (22.0, 0.0, 22)}   # quem perdeu a barraca da trilha
WAVE_MELEE, WAVE_RANGED, SIEGE_EVERY, WAVES_PER_MIN = 3, 1, 10, 2
CREEP_GROWTH_EVERY = 7.5
LH_PER_MIN = {"early": 6, "mid": 7, "late": 8, "superlate": 8}         # de quem está farmando
# PLAN-077 N1 (provisório, combate novo): aproxima a fatia de last hits por posição da do Dotabuff (33/26/22/11/8%)
LH_POS_WEIGHT = {1: 1.08, 2: 0.96, 3: 0.79, 4: 1.25, 5: 1.35}
EARLY_LANE_GROUPS = ((1, 5), (2,), (3, 4))
FARM_AWAY = {"lane": 0.5, "skirmish": 0.75, "teamfight": 1.25}         # minutos sem farm depois de lutar (D15)
KILL_GOLD_BASE, KILL_GOLD_PER_LEVEL, FIRST_BLOOD_GOLD = 100.0, 10.0, 100.0
STREAK_GOLD = {3: 60, 4: 100, 5: 150, 6: 210, 7: 280, 8: 360, 9: 450, 10: 550}
ASSIST_GOLD_BASE, ASSIST_GOLD_SHARED, ASSIST_NET_WORTH = 15.0, 50.0, 0.037
DEATH_NET_WORTH_DIVISOR = 40.0
KILL_XP_BASE, KILL_XP_SHARE = 100.0, 0.13
TOWER_GOLD = ((100, 75), (125, 100), (150, 125))                       # (quem bate, cada aliado) em T1, T2, T3
XP_TABLE = (0, 250, 650, 1200, 2000, 2850, 3775, 4825, 5975, 7200, 8500, 9875, 11325, 12850, 14450, 16125, 17875,
            19700, 21600, 23600, 25800, 28200, 30800, 33600, 36600, 40600, 45600, 51600, 58600, 66600)   # 7.42
LEVEL_POWER, ULT_POWER, ULT_LEVELS = 0.02, 0.04, (6, 12, 18)
# previsão do montador: last hits acumulados esperados por posição aos 12, 25 e 40 min (medição da §4.4)
FORECAST_MINUTES = (12.0, 25.0, 40.0)
FORECAST_LAST_HITS = {1: (53, 111, 171), 2: (51, 110, 169), 3: (52, 111, 167), 4: (2, 33, 57), 5: (2, 21, 37)}


def power_phase(phase: str) -> str:
    """Fase de poder de uma fase da partida: o super-late usa a de late."""
    return "late" if phase == SUPERLATE else phase


# --- Ouro da partida (PLAN-DOTA86-002) -----------------------------------
FARM_PHASES = ("early", "mid")      # fases que geram ouro
STARTING_GOLD = 600                 # ouro inicial por herói (como no Dota)
# Lojas: (nome, depois de qual fase — None = antes do early, tipo de item vendido).
# Itens iniciais até o mid; completos só na loja do late (PLAN-DOTA86-002 §9).
SHOPS = (
    ("inicial", None, "initial"),
    ("fim do early", "early", "initial"),
    ("late", "mid", "complete"),
)
BUILD_LISTS = ("starting", "mid_items", "items")
# Combate novo (SPEC-DOTA86-075-D): consumíveis acabam no fim do early; só item inicial pode ser vendido.
CONSUMABLES = ("tango", "healing_salve")
MAX_SALES = 12
SHOP_QUEUES = {"inicial": ("starting",), "fim do early": ("mid_items", "starting"), "late": ("items",)}
MID_COMPLETE_ITEMS = frozenset({"drum_of_endurance", "vanguard"})
# Regras de build do combate novo (SPEC-DOTA86-075-A). O Mid aceita qualquer completo, e o que sobra de uma lista é
# comprado antes da seguinte.
SHOP_QUEUES_V2 = {"inicial": ("starting",), "fim do early": ("starting", "mid_items"), "late": BUILD_LISTS}
BASIC_BOOT = "boots_of_speed"
BOOT_UPGRADES = frozenset({"power_treads", "phase_boots", "arcane_boots", "tranquil_boots", "boots_of_travel",
                           "guardian_greaves"})
BASIC_BLINK = "blink_dagger"
BLINK_UPGRADES = frozenset({"swift_blink", "overwhelming_blink", "arcane_blink"})
UPGRADES = {                         # evolução → itens que ela substitui, cobrando a diferença de preço
    **{boot: (BASIC_BOOT,) for boot in sorted(BOOT_UPGRADES)},
    **{blink: (BASIC_BLINK,) for blink in sorted(BLINK_UPGRADES)},
    "guardian_greaves": (BASIC_BOOT, "mekansm"),
    "sange_and_yasha": ("sange", "yasha"),
    "kaya_and_sange": ("kaya", "sange"),
    "spirit_vessel": ("urn_of_shadows",),
    "disperser": ("diffusal_blade",),
    "crimson_guard": ("vanguard",),
}
POSITION_GOLD = {                   # renda base por posição e fase (prioridade de farm)
    1: {"early": 4500, "mid": 15400},
    2: {"early": 4000, "mid": 13300},
    3: {"early": 3200, "mid": 10500},
    4: {"early": 2200, "mid": 9100},
    5: {"early": 1600, "mid": 6900},
}
DUEL_GOLD = {"early": 1500.0, "mid": 2500.0}   # bônus do duelo × margem, dividido entre os vencedores
COMEBACK_GOLD_MULT = 1.06                       # lado atrás na barra ao fim da fase

# --- Durabilidade e raridade ---------------------------------------------
DURABILITY_PER_MATCH = 1
# Circuitos PvE que não gastam durabilidade (SPEC-DOTA86-005 D1, aprovada em 2026-11-30: revê a D13
# do PLAN-001 só no tutorial). () = D13 puro, toda partida gasta.
PVE_NO_WEAR_CIRCUITS = (1,)
# Raridade (PLAN-DOTA86-003): define a durabilidade do item e o potencial de qualquer carta.
RARITIES = ("common", "rare", "epic", "legendary")
# Durabilidade máxima sorteada por carta numa faixa da raridade (PLAN-DOTA86-017): baixo/meio/alto = 25/50/25.
RARITY_DURABILITY_RANGE = {"common": (2, 6), "rare": (5, 8), "epic": (7, 10), "legendary": (9, 12)}
# Pesos por valor da faixa (do menor ao maior), simétricos: pontas raras, meio frequente. Um por raridade, do tamanho da faixa.
DURABILITY_ROLL_WEIGHTS = {"common": (1, 2, 3, 2, 1), "rare": (1, 2, 2, 1), "epic": (1, 2, 2, 1), "legendary": (1, 2, 2, 1)}
# Meio da faixa: Forja, kit inicial, tutorial, bots e cartas anteriores ao PLAN-017.
RARITY_DURABILITY = {r: (lo + hi) // 2 for r, (lo, hi) in RARITY_DURABILITY_RANGE.items()}
POTENTIAL_STEP = 0.15          # cada degrau abaixo do requisito tira 15%
PRO_LEVEL_CAP_STEP = 5         # teto de nível do pro: 20 − 5 por degrau abaixo do requisito
