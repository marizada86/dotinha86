"""Catálogo de Melhorias (PLAN-DOTA86-024 §1.11): facilidades de conveniência, nunca poder de combate. Fonte única de
ids, pré-requisito e custo. A base nasceu no PLAN-DOTA86-028 B-003 com uma entrada só; as demais entram na F2.
Custos e pré-requisitos são ponto de partida do canon, ainda sem simulação.
"""
from __future__ import annotations

PERKS = {
    "open_all": {
        "name": "Mãos extras",
        "family": "Lote",
        "description": "Abrir todos os baús de uma vez quando você compra ou abre vários.",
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
}
