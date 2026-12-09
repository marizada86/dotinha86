# PLAN-DOTA86-075 · Tarefa do Guia para o combate novo · r1 (RASCUNHO, pede a sua revisão)

Objetivo: quando a chave `COMBAT_V2` estiver ligada, o Guia ganha uma tarefa opcional que apresenta as três novidades que o
jogador vê na tela: **vantagens entre heróis**, **log da luta** e **barracas e ancient**. Com a chave desligada ela não existe
(o servidor a manda em `hidden`), como já acontece com o Patrocínio.

## Onde entra

- Capítulo "Manter e evoluir" (`rotina`), por último, depois de `sponsorship`. Não entra na trilha de primeiro uso: as 17 tarefas
  de hoje e a ordem delas não mudam.
- Id `combat-v2`. Título: **"Entender o combate novo"**.
- Fica fora da contagem, do "próximo" e das métricas `guide_done`, como a tarefa do Patrocínio (`FEATURE_TASKS`), então o contrato
  de métricas segue com as mesmas 17 tarefas.
- Conta como feita quando o jogador chega ao fim do roteiro (mesmo mecanismo das tarefas de leitura, `SEEN_TASKS`).

## Roteiro (cada texto com no máximo 160 caracteres, sem algarismos)

| # | Alvo | Avança | Texto |
|---|---|---|---|
| 1 | `nav.pve` | rota `pve` | "As partidas contra os bots ficam em Carreira, no grupo Jogar do menu. Clique para abrir." (já existe, é o passo `PVE`) |
| 2 | `pve.challenge` | clique | "Abra a preparação de uma etapa. Ela mostra seu time e o do adversário lado a lado." |
| 3 | `challenge.counters` (novo) | leitura | "Alguns heróis levam vantagem sobre outros. Aqui estão os pares, o motivo e quanto isso muda o poder de cada lado." |
| 4 | `challenge.marks` (novo, 1ª marca ▲/▼) | leitura | "A marca ▲ ou ▼ ao lado da posição diz quem tem vantagem ou desvantagem naquele confronto." |
| 5 | `pve.start` | clique | "Confira o deck e inicie a partida. Se preferir, volte e jogue depois: o guia espera." |
| 6 | `replay.log` (novo) | leitura | "Cada luta mostra os abates, o ouro de cada um e os anúncios: primeiro abate, multi-abates e sequências." |
| 7 | `replay.map` | leitura | "Cada trilha tem uma barraca. Derrubá-la libera super creeps; as três liberam mega creeps e tiram o high-ground do ancient." |
| 8 | sem alvo | leitura | "O Manual tem a seção Barracas, ancient e vantagens, com os números. Abra pelo ? da tela de Carreira." |

Passos 1 a 5 podem ser pulados se o jogador já estiver na tela (regra atual do Guia: passos de rota já satisfeitos são pulados).

## O que muda no código

1. `web/src/guide/anchors.js`: três âncoras novas (`challenge.counters`, `challenge.marks`, `replay.log`).
2. `web/src/pages/Challenge.jsx` e `web/src/battle/BattlePlayer.jsx`: um `data-guide` em cada alvo (sem mudar o visual).
3. `web/src/guide/tasks.js`: a tarefa `combat-v2` no capítulo `rotina`, com `why` curto ("Barracas, ancient, vantagens entre heróis
   e o log da luta: o que muda na partida com o combate novo.").
4. `api/game/guide.py`: `combat-v2` em `CHAPTERS` (`rotina`), em `FEATURE_TASKS` (`lambda p: R.COMBAT_V2`) e em `SEEN_TASKS`.
5. `HELP_PLACES`/`TASK_SECTION` em `manual.js`: ligar a tarefa à seção do Manual do combate novo (já existe).
6. Testes: `check_guide.mjs` (âncoras existem, textos até 160 caracteres, ids iguais aos do servidor) e um teste de API que
   confere que a tarefa só aparece com a chave ligada e fica fora das métricas.

## Perguntas para você

1. **Capítulo e ordem:** concorda com ficar por último em "Manter e evoluir"? Alternativa: um capítulo próprio, "Combate novo".
2. **Tamanho:** 8 passos (3 de leitura sobre o log, as vantagens e as barracas) é o suficiente? Posso cortar os passos 4 e 8.
3. **Texto do passo 5:** o jogo não deixa o Guia jogar por você, então o passo só orienta. Prefere que a tarefa exija ver uma
   partida até o fim, ou aceita a leitura dos passos como "feita"?

## O que não faz

- Não toca nas 17 tarefas atuais, nem na ordem do capítulo de primeiro uso.
- Não aparece com a chave desligada, nem para quem ainda não abriu a Carreira (o passo 1 leva até lá).
