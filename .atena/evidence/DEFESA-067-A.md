# PLAN-DOTA86-067 · Lote A: defesa reservada (servidor)

Aprovação: "Aprovo, segue Lote A" (D1 a D7), 2026-12-07, e D8 pedido durante o lote. Local, sem commit e sem publicação. Sem migração.

## O que muda

- `defense_card_ids`: as cartas físicas da defesa. Defesa antiga sem lista usa o deck de origem se ainda tem as mesmas cartas; senão não reserva.
- Combate recusado com carta reservada (Carreira, Pro Net, Início, ataque na Ranked, duelo no convite, no aceite e no início), sem gravar nem cobrar. Cartas emprestadas do Pro Net não contam.
- Desmontar, fundir, queimar como material e venda rápida recusam carta reservada. Troca e leilão já recusavam. Reparar e treinar liberados.
- `DELETE /api/pvp/defense` tira a defesa (Ledger `pvp_defense_removed`).
- D8: Ranked só com defesa ativa.
- `GET /api/collection` traz `in_defense` (para o Lote B).

## Testes

- `api/game/test_defense_reserved.py` (12).
- Testes antigos de Ranked passam a armar uma defesa com um segundo conjunto (`arm_defense`).

## Limites

- Sem telas: não há botão **Tirar defesa**, selo nem Manual (Lote B). O jogador só vê a mensagem de recusa.
- Duelo aceito antes deste lote não guarda a lista de cartas e não é reconferido no início.

## Suite completa (2026-12-07)

`python manage.py test game`: 651 testes passam, 1 pulado. A arvore incluia o trabalho em andamento do PLAN-066.
