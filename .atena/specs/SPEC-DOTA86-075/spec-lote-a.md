---
id: SPEC-DOTA86-075-A
plan: PLAN-DOTA86-075 r4
status: APPROVED (dono, 2026-12-08: "Libera o lote A", com a tabela da §10 como está)
batch: lote A (regras de build)
---

# Lote A · Regras de build (sem migração; tudo atrás de `COMBAT_V2`)

| # | Entrega | Aceite |
|---|---|---|
| R1 | Cada posição só vê, compra e equipa os itens da sua função (§10) | teste do motor e da loja |
| R2 | O mesmo item uma vez só, somando as três listas do herói | teste |
| R3 | Uma bota: Boots of Speed antes e no máximo uma evolução | teste |
| R4 | Evolução substitui o item inferior e cobra a diferença (famílias da §6); uma blink só | teste de compra e inventário |
| R5 | Mid aceita iniciais e completos; o que sobra de uma lista é comprado primeiro na loja seguinte | teste |
| R6 | Passivas de early em item completo passam para mid | teste |
| R7 | Deck antigo que fere regra abre marcado e não salva sem ajuste; na partida o item é ignorado e não gasta | teste de API |
| R8 | Bots, montador e deck do Pro Net seguem as regras | teste: nenhum fere regra |

Fora: sequência de compra/venda (D), fases novas (B), economia (C), item quebrado que ativa (PLAN-074 lote D),
calibração, produção. Commit, push e publicação exigem autorização própria.
