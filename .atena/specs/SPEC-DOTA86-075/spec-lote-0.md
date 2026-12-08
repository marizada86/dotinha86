---
id: SPEC-DOTA86-075-0
plan: PLAN-DOTA86-075 r4
status: APPROVED (dono, 2026-12-08: "Aprovo, libera o lote 0")
batch: lote 0 (preços)
---

# Lote 0 · Preços de compra e venda (sem migração)

| # | Entrega | Aceite |
|---|---|---|
| P1 | Chave `COMBAT_V2`, desligada por padrão; no local liga por `DOTA86_COMBAT_V2=1`, ignorada sem DEBUG | com a chave desligada o catálogo é o de hoje |
| P2 | Preços de compra da §6A do plano em `data/seed/prices_742.json`; `items.json` não muda | teste compara os 76 |
| P3 | Venda = metade do preço, arredondada para baixo, só para itens iniciais (D2); só existe com a chave | teste |
| P4 | Motor, bots, montador, API e telas leem o preço pelo catálogo; a carta de item inicial mostra o valor de venda | tela com a chave ligada |
| P5 | Caches que dependem do motor (índice dos bots) mudam de nome com a chave | teste |

Poor Man's Shield fica em 700 (D19), Necronomicon a 2.700 (D20), `required_rarity` sem recálculo (D21).

Fora: a ação de vender (lote D), regras de build (lote A), calibração, migração, dependências, produção.
Commit, push e publicação exigem autorização própria.
