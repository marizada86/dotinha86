---
id: SPEC-DOTA86-075-B
plan: PLAN-DOTA86-075 r4
status: APPROVED (dono, 2026-12-08: "Libera o lote B")
batch: lote B (quatro fases)
---

# Lote B · Quatro fases (sem migração; tudo atrás de `COMBAT_V2`)

| # | Entrega | Aceite |
|---|---|---|
| F1 | Early de 0 a 12 min com 4 rodadas das 3 rotas; só a T1 sofre dano | teste do motor |
| F2 | Mid de 12 a 25 min; trono só com o time inimigo morto | teste |
| F3 | Late de 25 a 40 min | teste |
| F4 | Super-late de 40 min até o trono cair, quase só 5x5; volta dos mortos 25% mais demorada | teste |
| F5 | Super-late usa poder, tática, pro, itens e estimativa de vitória de late; não tem loja nem número de poder novo | teste |
| F6 | Toda partida termina | teste em muitas seeds |
| F7 | Relógio, resultado, histórico, resumo, lote de testes e métricas mostram o super-late | teste e conferência na tela |
| F8 | Replay antigo abre igual; chave desligada não muda nada | teste e comparação com o commit anterior |

Fora: super/mega creeps, super creeps no trono e onda +50% no super-late (lote E); economia e ouro no late (lote C);
placar por fase, Manual, Guia e nota de atualização (lote I); calibração; produção. Commit, push e publicação exigem
autorização própria.
