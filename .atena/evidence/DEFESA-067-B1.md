# PLAN-DOTA86-067 · Lote B, parte 1: Ranked e preparação do desafio

Pedido: "segue o Lote B" (2026-12-07). Feita só a parte que não toca nos arquivos do Elenco (PLAN-066), que ainda não está commitado. Local, sem commit.

## O que muda

- Ranked: botão **Tirar defesa** com confirmação; aviso de que a Ranked exige defesa; **Desafiar** desativado sem ela.
- Preparar desafio (Carreira e Ranked): aviso com as cartas que estão na defesa e **Iniciar partida** desativado.
- `web/src/defense.js` e `npm run test:defense`.

## Conferências

- `test:defense`, guide, manual, battle, shop, unseen, lock e build passam.
- Navegador, porta 5190, conta `qa-067-ana`: sem defesa aparece o aviso; com a defesa no mesmo deck o desafio avisa e desativa o início; tirar a defesa (com confirmação) volta ao aviso e a API devolve defesa nula.
- Não exercitado: atacar com um segundo conjunto de cartas, Carreira com deck da defesa, 390 px.

## Falta no Lote B (depois do commit do PLAN-066)

- Selo "Na defesa" na Coleção, no Elenco, nos Decks e na Oficina; tirar essas cartas das listas de desmontar, fundir e queimar.
- Manual.
