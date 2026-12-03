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
        "fragments": 200,
    },
}
