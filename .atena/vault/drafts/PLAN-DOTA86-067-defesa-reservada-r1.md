---
id: PLAN-DOTA86-067
title: Cartas na defesa ficam reservadas (não lutam em outro lugar)
status: APROVADO r1 (2026-12-07, "Aprovo, segue Lote A", D1 a D7), mais D8 pedido durante o lote. Lotes A e B implementados local (DEFESA-067-A, B1, B2, B3); playtest feito, reteste dos ajustes pendente.
base: SPEC-DOTA86-008 (defesa é retrato congelado), PLAN-DOTA86-060 (Mercado já bloqueia cartas da defesa)
papéis consultados (execução sequencial no mesmo assistente): Atena, Indiano, Miyazaki
---

# PLAN-DOTA86-067 · Defesa reservada

Regra do dono (2026-12-07): "O set de defesa, quando colocado para defender, não pode ser usado no resto do site. O jogador pode tirar e colocar a qualquer momento, mas não pode usar as que estão na defesa para combate."

## Hoje (verificado no código)

- A defesa (`DefenseDeck`) é um retrato do deck e guarda `market_card_ids`. Só o Mercado olha para essas cartas.
- Carreira, Ranked (ataque), Início e duelo usam as mesmas cartas da defesa sem restrição.
- Desmontar, fundir e queimar só recusam carta que está em algum deck: se o deck da defesa for editado ou apagado, as cartas dela podem ser destruídas.
- Não existe como **tirar** a defesa, só trocar.

## Efeito que o dono precisa saber antes

A defesa nasce de um deck salvo. Pela regra, esse deck deixa de lutar enquanto estiver defendendo. Para atacar na Ranked é preciso um segundo conjunto completo (time, 5 pro-players, 5 heróis e itens) com **outras cartas**. Conta gratuita tem 1 espaço de deck: pode editar o deck depois de colocar a defesa (o retrato não muda), mas precisa ter cartas de sobra.

## Decisões

- **D1 · O que é reservado.** Recomendo: todas as cartas físicas do retrato (time, pro-players, heróis e itens). Outra cópia da mesma carta continua livre.
- **D2 · Combate.** Carreira, Pro Net, Início, Ranked (ataque) e duelo (convidar, aceitar, iniciar) recusam deck com carta reservada, dizendo quais, com atalho para tirar a defesa. Formação emprestada do Pro Net não conta (não usa cartas do jogador).
- **D3 · Decks.** Recomendo: a carta pode continuar nos decks salvos (marcada "Na defesa"), nada é removido sozinho; o deck só não luta. Alternativa: tirar dos outros decks ao colocar a defesa (como o item quebrado).
- **D4 · "Resto do site".** Recomendo bloquear o que leva a carta embora ou a consome: desmontar, fundir, queimar (como material), trocar, leiloar. Continuam liberados reparar e treinar (não mudam o retrato). Alternativa: bloquear também reparar e treinar.
- **D5 · Tirar e colocar.** Botão **Tirar defesa** na Ranked, a qualquer momento e sem espera. Sem defesa, o jogador sai da lista de oponentes. Consequência aceita pela regra: dá para tirar, atacar e recolocar. Defesa colocada de novo refaz o retrato com o estado atual.
- **D6 · Defesas já gravadas.** Recomendo: valer na publicação, com aviso e o botão para tirar (nada é apagado). Defesa antiga sem lista de cartas usa o deck de origem se ele ainda bate com o retrato; senão fica sem reserva até ser recolocada. Alternativa: apagar todas as defesas e pedir para recolocar.
- **D7 · Playtester.** Partida casual segue a mesma regra, para o teste valer.
- **D8 · Ranked exige defesa** (pedido do dono em 2026-12-07: "o jogador só pode jogar ranked se o deck de defesa estiver ativo"). Sem defesa ativa a partida é recusada, inclusive contra bots e para playtester. Junto com D2, atacar pede dois conjuntos de cartas diferentes.

- **D9 · Deck de defesa fora das opções de ataque** (playtest de 2026-12-07: "ele não deve nem aparecer nas opções"). Vale para o deck de origem da defesa e para deck feito só de cartas dela; deck com parte das cartas continua, com aviso e contorno (critério a confirmar).

## Lotes

- **A (servidor):** lista única de cartas reservadas pela defesa, recusa nos combates e nas ações de D4, `DELETE /api/pvp/defense`, testes.
- **B (telas e Manual):** selo "Na defesa" na Coleção, Decks, Oficina, lojas da preparação; aviso no deck que não pode lutar; botão Tirar defesa; Manual.
- **C:** playtest do dono.

## Aceite

Com a defesa colocada, nenhum caminho de combate aceita carta reservada (teste por caminho); tirar a defesa libera na hora; colocar de novo reserva na hora; nenhuma ação de D4 destrói ou transfere carta reservada.

## Dependências e riscos

- Há trabalho não commitado do PLAN-DOTA86-066 em telas que o Lote B também toca (Coleção, Oficina, Manual). O Lote A não encosta nelas.
- Muda o custo de entrar na Ranked; sem calibração neste plano.
