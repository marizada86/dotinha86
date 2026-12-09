---
id: PLAN-DOTA86-074-EXEC
title: Execução do restante do PLAN-074 numa só aprovação (lotes D a H) e pendências no fim
status: APROVADO pelo dono (2026-12-08: "O resto está aprovado"), sem o lote E, que o dono dispensou ("prefiro do jeito que está"). Lotes: D, F, G, H.
depende de: PLAN-DOTA86-074 r3 (D1 a D14 já decididas)
approval_mode: single (cobre D, F, G e H; E dispensado; I fica fora)
participação: Atena, com Miyazaki (jogo), Indiano (código) e Odin (nomes), em sequência pelo mesmo assistente. Sem revisão independente.
---

# Execução do restante do PLAN-074

## 1. O que você aprova

Uma aprovação libera **implementar, testar e documentar** os lotes **D, E, F, G e H**, um depois do outro, sem
você por perto. O lote **I** (Diamantes) não entra: depende de autorizações suas ao site.

Dentro da aprovação, e só dentro dela:

| Ação | Incluída? |
|---|---|
| Implementar e testar cada lote num worktree próprio | Sim |
| **Commit local** no ramo de cada lote, com a evidência | **Sim, pedido aqui** (política exige aprovação) |
| Merge na `main` | **Não.** Fica para a manhã, lote a lote |
| Push, pacote de publicação, VPS, ligar interruptor | **Não** |
| Dependência nova | Não. Se algum lote precisar, ele para e vira pendência |
| Calibrar números | Não (decisão anterior). Todo valor novo é provisório |

A pasta principal (com o lote E do PLAN-075 ainda sem commit) **não é tocada**: eu só trabalho nos worktrees.

## 2. Ordem e escopo

Encadeados em ramos sucessivos (cada um nasce do anterior), para não gerar conflito entre eles.

| # | Lote | Entrega | Migração | Aceite automático |
|---|---|---|---|---|
| 1 | **D** Oficina | já pronto e testado (motor 332, API 752, telas 23, build). Falta commit | `0060` | os mesmos testes, de novo depois do commit |
| 2 | **E** Pro Net e Desafiar | nomes por região (§2.8 do r3) e botão Desafiar no cartão de cada etapa da Carreira (D8) | não | força dos bots idêntica (teste); nenhum nome fora da lista verificada |
| 3 | **F** Elenco | times no Elenco, passiva do time só para os pros dele (D10), Comum sem barra de XP | não | Patrocínio sem time igual ao de hoje (teste) |
| 4 | **G** Trocas | página nova com 4 abas, feed (Rara ou melhor, D11), pro negociado leva nível e XP em Trocas e no Leilão | sim (tabela do feed) | troca e leilão preservam XP e treino do dia; feed respeita bloqueio e playtester fica fora |
| 5 | **H** Melhorias | 4 pacotes por área (D7), 1 Diamante cada, **atrás de chave desligada** | sim | ninguém perde melhoria nem paga duas vezes (teste de migração); chave desligada = loja de hoje |

Em cada lote: spec curta em `.atena/specs/SPEC-DOTA86-074/`, testes, evidência em `.atena/evidence/LOTE-X-074.md`,
nota de atualização e roteiro de playtest. Verificação por lote: motor, API (Docker `lotex074`), os `test:*` da web e o build.

## 3. Minhas recomendações (onde havia dúvida)

1. **Nomes do Pro Net (D9).** Entram só os que eu **confirmar na Liquipedia** durante o lote; Newbee sai. Quem não for confirmado
   recebe um nome neutro provisório (por exemplo "Equipe Sul-Americana 7") num arquivo de dados único, e entra na lista de pendências
   para você trocar. Nenhum nome real sem verificação. A análise de propriedade intelectual continua pendente (DEFERRED).
2. **Lote H atrás de chave.** O código e a migração entram, mas a chave fica **desligada**: a venda avulsa continua como hoje até a onda 8
   (lote I) ir ao ar. Assim não cobro Diamante antes do site estar pronto, e ninguém é afetado se você publicar o resto antes.
3. **Preços dos pacotes.** 1 Diamante cada ou Fragmentos, com requisito de uso por pacote: números provisórios, marcados como tal.
4. **Playtest.** Você dorme, então nenhum lote chega "aceito". Todos terminam como **implementado e testado, playtest pendente**.
   Deixo cada ambiente pronto de manhã (portas separadas, login por `localhost`) e o roteiro na evidência.
5. **Falha de um lote.** Se um lote não passar nos testes depois de tentativas razoáveis de corrigir, **eu paro nele**, registro o motivo e
   sigo para o próximo que não dependa dele (F e G não dependem de E). Nunca commito lote com teste vermelho.
6. **Conflito com o PLAN-075.** Cada lote é verificado contra a `main` atual no começo. O lote E do 075 (sem commit) pode conflitar em
   `match_economy.py` ao juntar; fica anotado na evidência e é problema do merge de amanhã, não de esta noite.

## 4. Pendências (ficam para o final, nada disso é feito esta noite)

| # | Pendência | Quem destrava |
|---|---|---|
| P1 | **Playtest** de D, E, F, G e H e aceite de cada um | você |
| P2 | **Merge** dos ramos na `main`, na ordem D, E, F, G, H | sua autorização |
| P3 | **Publicação** dos lotes (inclusive o pacote do lote C, já pronto: `Dota86-31ff563ff6d3.tar`) | sua autorização |
| P4 | **Lote I (Diamantes, onda 8):** publicar a chave nova no site, conferência dos dois lados, ligar, converter 1 e comprar, recusar cotações antigas | você e o site, passo a passo |
| P5 | **Ligar a chave do lote H** (só depois do P4) | você |
| P6 | **Nomes do Pro Net** que não foram verificados (lista no fim da evidência do lote E) | você ou Odin |
| P7 | Análise jurídica do duelo e propriedade intelectual dos nomes reais | DEFERRED |
| P8 | Calibração de Forja, item quebrado, pacotes, passiva e Diamantes | DEFERRED (decisão sua anterior) |
| P9 | Tirar o serviço `janitor` na publicação (o `broken_expire` ficou sem efeito no lote D) | junto da publicação |

## 5. Como você acompanha de manhã

Um resumo único em `.atena/evidence/RESUMO-074-EXEC.md`: o que passou, o que parou, ramos e commits de cada lote,
resultado dos testes e as pendências acima. O `plan.yaml` da conversa é atualizado a cada lote.

## 6. Riscos

- Cinco lotes numa noite: o G e o H são os maiores (tabela nova, XP no Leilão, migração de melhorias). Se o tempo ou os testes
  apertarem, **H é o primeiro a ficar de fora** e vira pendência.
- Sem revisão independente nem playtest: os testes automáticos não substituem sua conferência em tela.
- O Docker precisa continuar ligado. Se cair, eu paro e registro.
