"""Catálogo de Melhorias (PLAN-DOTA86-024 §1.11): facilidades de conveniência, nunca poder de combate. Fonte única de
ids, pré-requisito e custo. A base nasceu no PLAN-DOTA86-028 B-003 com uma entrada só; as demais entram na F2.
Custos e pré-requisitos são ponto de partida do canon, ainda sem simulação.
"""
from __future__ import annotations

PERKS = {
    "open_all": {
        "name": "Mãos extras",
        "family": "Lote",
        "description": "Mostrar juntos os versos das cartas ao abrir vários baús de uma vez.",
        "need": {"kind": "chests_opened", "count": 20},
        "need_text": "abrir baús",
        "unit": "baús abertos",
        "fragments": 200,
    },
    "repair_all": {
        "name": "Bancada de reparo",
        "family": "Lote",
        "description": "Reparar tudo e Reparar o que couber, na aba Reparo.",
        "need": {"kind": "items_repaired", "count": 10},
        "need_text": "reparar itens",
        "unit": "itens reparados",
        "fragments": 150,
    },
    "fuse_batch": {
        "name": "Prensa",
        "family": "Lote",
        "description": "Fundir vários pares de uma vez.",
        "need": {"kind": "pairs_fused", "count": 8},
        "need_text": "fundir pares",
        "unit": "pares fundidos",
        "fragments": 250,
    },
    "triage": {
        "name": "Triagem",
        "family": "Lote",
        "description": "Selecionar as repetidas na Coleção e Queimar sugeridas na Oficina.",
        "need": {"kind": "cards_dismantled", "count": 30},
        "need_text": "desmontar cartas",
        "unit": "cartas desmontadas",
        "fragments": 250,
    },
    "forge_repair": {
        "name": "Fornalha",
        "family": "Lote",
        "description": "Forja grátis no reparo: forja e já queima no item gasto, num clique.",
        "need": {"kind": "forges", "count": 5},
        "need_text": "forjar",
        "unit": "forjas feitas",
        "fragments": 200,
    },
    "train_all": {
        "name": "Treino em grupo",
        "family": "Lote",
        "description": "Treinar de uma vez os pro-players de um deck.",
        "need": {"kind": "trainings", "count": 10},
        "need_text": "treinar",
        "unit": "treinos feitos",
        "fragments": 300,
    },
    "quick_repair": {
        "name": "Quick reparar",
        "family": "Quick",
        "description": "Reparar um item em um clique, no detalhe da carta, em Decks e no Início.",
        "need": {"kind": "has_repair_all", "count": 1},
        "need_text": "ter a Bancada de reparo",
        "unit": "Bancada de reparo liberada",
        "fragments": 300,
    },
    "quick_fuse": {
        "name": "Quick fundir",
        "family": "Quick",
        "description": "Fundir um par em um clique, no detalhe da carta.",
        "need": {"kind": "pairs_by_hand", "count": 5},
        "need_text": "fundir pares um a um",
        "unit": "pares fundidos um a um",
        "fragments": 250,
    },
    "quick_sell": {
        "name": "Quick sell",
        "family": "Quick",
        "description": "Desmontar uma carta repetida em um clique, no detalhe da carta.",
        "need": {"kind": "cards_dismantled", "count": 15},
        "need_text": "desmontar cartas",
        "unit": "cartas desmontadas",
        "fragments": 250,
    },
    "quick_open": {
        "name": "Quick abrir",
        "family": "Quick",
        "description": "Abrir o baú grátis do dia de qualquer tela, pelo botão Agora.",
        "need": {"kind": "chests_opened", "count": 10},
        "need_text": "abrir baús",
        "unit": "baús abertos",
        "fragments": 150,
    },
    "sure": {
        "name": "Sim, tenho certeza",
        "family": "Conforto",
        "description": "Rotinas seguras param de pedir confirmação. Você escolhe quais.",
        "need": {"kind": "confirmed_actions", "count": 50},
        "need_text": "comprar, reparar em lote e desmontar",
        "unit": "compras, lotes e desmontes",
        "fragments": 150,
    },
    "dashboard": {
        "name": "Dashboard",
        "family": "Painel",
        "description": "No Início, as pendências do dia com contagem e atalho.",
        "need": {"kind": "free_chest_days", "count": 3},
        "need_text": "abrir o baú grátis",
        "unit": "dias com o baú grátis aberto",
        "fragments": 200,
        "retired": True,                   # PLAN-DOTA86-074 §2.2: a informação virou o "Agora", livre para todos
    },
    "card_marks": {
        "name": "Monitor de cartas",
        "family": "Painel",
        "description": "Selos na Coleção: desgastada, pronta para fundir e repetida.",
        "need": {"kind": "free_chest_days", "count": 3},
        "need_text": "abrir o baú grátis",
        "unit": "dias com o baú grátis aberto",
        "fragments": 150,
    },
    "deck_helper": {
        "name": "Montador",
        "family": "Painel",
        "description": "Preencher só os itens do deck, sem mexer em pro-players e heróis.",
        "need": {"kind": "decks_saved", "count": 3},
        "need_text": "salvar decks",
        "unit": "vezes que salvou um deck",
        "fragments": 250,
    },
    "auto_repair": {
        "name": "Reparo automático",
        "family": "Conforto",
        "description": "Antes da partida, repara o deck usado, com reserva e teto do dia. Você liga na Bancada.",
        "need": {"kind": "items_for_auto", "count": 30},
        "need_text": "reparar itens, já com a Bancada de reparo",
        "unit": "itens reparados (com a Bancada de reparo)",
        "fragments": 400,
    },
    "skip_open": {                         # SPEC-DOTA86-048: trava o Pular da abertura de baú (só na tela)
        "name": "Pular abertura",
        "family": "Conforto",
        "description": "Permite pular a animação do baú e ir direto aos versos das cartas.",
        "need": {"kind": "chests_opened", "count": 10},
        "need_text": "abrir baús",
        "unit": "baús abertos",
        "fragments": 150,
    },
    "wheel_multi": {                       # SPEC-DOTA86-049: só aparece com a Roleta ligada
        "name": "Motor da roleta",
        "family": "Quick",
        "description": "Girar todas: gasta de uma vez os giros guardados da Roleta e mostra o resumo.",
        "need": {"kind": "wheel_spins", "count": 50},
        "need_text": "girar a roleta",
        "unit": "giros feitos",
        "fragments": 250,
    },
    "flip_all": {                          # SPEC-DOTA86-060 B-016: só existe dentro da Melhoria do Baú (Diamantes)
        "name": "Virar todas",
        "family": "Baú",
        "description": "Vira de uma vez os versos das cartas do baú aberto.",
        "need": {"kind": "chests_opened", "count": 0},
        "need_text": "abrir baús",
        "unit": "baús abertos",
        "fragments": 0,
        "pack": "chest_kit",
    },
    "replay_fast": {                       # SPEC-DOTA86-045: um só desbloqueio para os dois botões
        "name": "Batalha rápida",
        "family": "Conforto",
        "description": "Na batalha nova, libera o 2× e o Ir para o resultado. Rever uma batalha já é livre.",
        "need": {"kind": "battles_watched", "count": 20},
        "need_text": "assistir batalhas até o fim",
        "unit": "batalhas assistidas",
        "fragments": 300,
    },
    "deck_slots": {
        "name": "Novo deck",
        "family": "Capacidade",
        "description": "Mais uma vaga de deck, até 10.",
        "need": {"kind": "has_deck", "count": 1},
        "need_text": "salvar um deck",
        "unit": "deck salvo",
        "fragments": 300,
    },
}

# Vagas de deck (Q33): começa com 1; o preço é o da vaga que se compra (2ª, 3ª, 4ª; dali em diante o último).
# Segundo caminho (PLAN-DOTA86-038): 1 Marizete libera na hora, sem uso e sem Fragmentos. Cada Melhoria é um produto
# da carteira; o preço que vale é o da Central.
MARIZETE_PRICE = 1
PRODUCT_PREFIX = "dota86_perk_"


def product_id(perk_id: str) -> str:
    return PRODUCT_PREFIX + perk_id


def perk_of(product: str) -> str | None:
    """Id da Melhoria de um produto da carteira; None se o produto não for de Melhoria."""
    perk_id = product.removeprefix(PRODUCT_PREFIX)
    return perk_id if product.startswith(PRODUCT_PREFIX) and perk_id in PERKS else None


# Pacotes de Melhorias vendidos em Diamantes (SPEC-DOTA86-060 B-016). Um pacote entrega todas as Melhorias que faltam,
# nunca remove nem cobra de novo o que a conta já tem. Melhoria com `pack` não se compra à parte (Fragmentos ou Marizetes).
CHEST_KIT = "chest_kit"
PACKS = {CHEST_KIT: ("open_all", "skip_open", "quick_open", "flip_all")}
CHEST_KIT_PRICE = 1                        # Diamantes


def pack_product(pack_id: str) -> str:
    return PRODUCT_PREFIX + pack_id


def pack_of(product: str) -> str | None:
    pack_id = product.removeprefix(PRODUCT_PREFIX)
    return pack_id if product.startswith(PRODUCT_PREFIX) and pack_id in PACKS else None


DECK_SLOTS_MAX = 10
DECK_SLOT_PRICES = (300, 600, 1000, 1500)


def deck_slot_price(owned: int) -> int:
    return DECK_SLOT_PRICES[min(max(owned, 1), len(DECK_SLOT_PRICES)) - 1]
