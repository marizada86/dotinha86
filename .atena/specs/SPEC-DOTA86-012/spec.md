---
id: SPEC-DOTA86-012
title: Execução do modo playtester (PLAN-DOTA86-011)
plan: PLAN-DOTA86-011 (APROVADO r2, Q1–Q9)
status: EM EXECUÇÃO (PT1 feita em 2026-11-30, commit e2fe5ad; PT0 e PT2 feitas em 2026-12-01; PT3 em execução, recorte aprovado em 2026-12-01)
order: COORD-DOTA86-001 §4 (migrações: 0010 PT0 → 0011 M2.2 → 0012 PT2)
---

# SPEC-DOTA86-012: modo playtester

## Etapas

| Etapa | Conteúdo | Migração | Estado | Critérios |
|---|---|---|---|---|
| PT0 Regras | `Player.playtester` + `playtester_checked` (espelho do claim `marizverso_playtester`), leitura no `bind`, reconferência com cache de 5 min e falha fechada; `Match.casual` + `Match.trace`; `_is_casual(p)`; `battle_pve` casual; guia ignora casual; admin | 0010 | **feita** (2026-12-01) | PC1–PC4 ok |
| PT1 Motor | `trace=True`, fatores do `slot_power` | — | **feita** (e2fe5ad) | T1, T2 |
| PT2 Sandbox API | `SandboxDeck` (até 30), `/api/playtest/*` com 403 sem permissão: decks, prévia, batalha (qualquer etapa, espelho, seed, sem variação), copiar real e bot, preencher pelo motor, exportar e importar | 0012 | **feita** (2026-12-01) | PS1–PS3 ok |
| PT3 Front | faixa "MODO PLAYTESTER", editor do sandbox, console com filtros e detalhe sincronizado ao replay, selo Teste e filtro em Partidas | — | **feita**: PT3a (d68c424, evidência PT3a), PT3b (7ea73d1, evidência PT3b), PT3c (evidência PT3c) | U1–U7 |
| PT4 Lote e ferramentas | lote de 50, 200 ou 1000 (1 por conta, 5.000 partidas/dia, em segundo plano), pacote de reprodução, zerar limites do dia, definir etapa (Ledger `playtest_*`) | — | **feita** (evidência PT4; corte abaixo) | PL1–PL4 |
| PT5 PvP | defesas de playtester fora da busca; desafio casual a defesas reais sem efeito no defensor; defesa real como lado B da partida de teste | — | em execução: **PT5a feita** (evidência PT5a); PT5b a fazer | PV1–PV4 |

## Critérios

- **PC1 (permissão fecha)**: sem o campo, com o campo falso, com erro de rede ou com o central desligado, a conta **não**
  é playtester. Conta de dev só é playtester com `DEBUG` e marcada no admin.
- **PC2 (nada vaza para a economia)**: partida casual não muda Pontos, Fragmentos, XP de pro, durabilidade,
  `full_reward_matches`, `pve_cleared`, `subscriber_until` nem `vip_trial_used`, e não grava Ledger de recompensa
  (`match_reward`, `pve_first_clear`, `pve_circuit_clear`, `vip_trial`). Um teste por efeito.
- **PC3 (teria ganho)**: a partida casual guarda em `rewards.would_get` o que uma conta normal ganharia
  (Pontos, Fragmentos, XP e 1ª vitória), e guarda o trace do motor em `Match.trace`.
- **PC4 (guia)**: partidas casuais não concluem tarefas do guia.
- **T1, T2**: os do PLAN-011 §4.2 (`tests/test_trace.py`).

## Decisões de execução

- Partida casual não tem trava de etapa (PLAN-011 §3: "bot de qualquer etapa"); como não avança o circuito, a conta
  playtester joga qualquer etapa com deck real.
- Para auditoria, toda partida casual grava um Ledger `playtest_match` sem movimento de moeda.
- A reconferência roda ao usar `/api/playtest/*` (PT2). A PT0 deixa pronta a função `playtest.check(request, p)`.
- O `battle_pve` decide pelo valor guardado em `Player.playtester`. Se a permissão cair no central, a partida
  continua casual até a próxima reconferência. É o lado seguro: casual não paga nada.

## PT0: peças (2026-12-01)

| Peça | Arquivo |
|---|---|
| Campos `Player.playtester`, `playtester_checked`, `Match.casual`, `Match.trace` | `models.py`, migração `0010_playtester` |
| Permissão: `claim_value`, `is_casual` (ponto único), `sync_from_proof`, `check` (cache de 5 min, falha fechada) | `api/game/playtest.py` |
| Leitura do claim a cada login federado | `federation.bind` |
| Partida casual (sem trava de etapa, nada aplicado, `would_get`, trace, Ledger `playtest_match`) | `services.battle_pve` |
| Guia ignora casual | `guide.progress` |
| Admin: `playtester` só editável com DEBUG e em conta de dev; filtros | `admin.py` |
| API: `me.playtester`; partida com `casual` e `trace` (o trace só no detalhe) | `views.py` |

Testes (92 da API no total):
- PC1: claim espelhado no login (só o booleano True liga); cache, reconferência e falha fechada; conta de dev só com DEBUG.
- PC2: um teste joga 4 partidas casuais (Amador, fecho do Amador, Regional com desgaste, fecho do Regional) e confere,
  de uma vez, Pontos, Fragmentos, `full_reward_matches`, `pve_cleared`, VIP, cartas, durabilidade, XP e nível de
  cada carta, e que o Ledger só ganhou `playtest_match` sem movimento.
- PC3: `would_get` e trace com duelos e resultado; detalhe da partida traz o trace, a lista não.
- PC4: partida casual não conclui "Desafiar a 1ª etapa".
- Conta normal mantém a trava de etapa, as recompensas e fica sem trace.

Até o central publicar o claim, o modo só pode ser testado com conta de dev marcada no admin (com DEBUG).

## PT2: peças (2026-12-01)

Formato do deck do sandbox: o **retrato** do motor (`dota86.snapshot`, v1), em vez de um esquema novo. Ele já leva
ids do catálogo, raridade, nível, durabilidade, tática e time; exportar e importar usam o mesmo JSON, e o deck vira
`Lineup` sem passar por cartas (`_draft`).

| Rota (`/api/playtest/…`, 403 sem a permissão, reconferida a cada uso) | Faz |
|---|---|
| `GET/POST decks` | lista; cria (importar = colar o JSON exportado); até 30 por conta |
| `GET/PUT/DELETE decks/<id>` | exporta, salva, apaga |
| `POST source {from: deck, id}` · `{from: bot, stage}` · `{from: engine, rarity, tactic}` | copiar deck real, copiar o bot de qualquer etapa, preencher pelo motor com o catálogo inteiro numa raridade (devolve o JSON; salvar é outra chamada) |
| `POST preview {deck \| sandbox, index?}` | poder efetivo, potenciais, build, poder por lane e fase, sinergia; índice de força só se pedido (~0,5 s) |
| `POST battle {a, b, seed?, no_variance?}` | A = sandbox, deck real ou JSON; B = bot de qualquer etapa, sandbox (espelho) ou JSON; seed fixa ou sorteada; sem variação = seed nula; `Match.mode = "playtest"`, casual, com trace e os dois decks no replay; Ledger `playtest_match` |

Critérios (6 testes; 109 da API no total):
- **PS1**: as 6 rotas dão 403 para conta sem permissão, e conta de dev sem DEBUG também.
- **PS2**: três partidas (sandbox × bot, deck real × bot, espelho) não mudam Pontos, Fragmentos, cartas, durabilidade
  do deck real nem circuito; nenhum Ledger de recompensa.
- **PS3**: herói repetido, item no tier errado, nível fora de 1–20, versão desconhecida, id inexistente e campo
  faltando são recusados (400); exportar → importar devolve o mesmo deck.
- Também: mesma seed dá o mesmo log; sem variação marca a partida; limite de 30 decks; atalhos com entrada inválida dão 400.

## PT3: recorte e critérios (aprovados pelo dono em 2026-12-01)

Três subetapas, cada uma com testes, percurso no navegador e pedido de commit próprio.

| Subetapa | Conteúdo |
|---|---|
| PT3a | rota `#/playtest` (no menu só com `me.playtester`) e faixa fixa **MODO PLAYTESTER · partidas não contam** em todas as páginas; editor do sandbox reaproveitando a tela de Decks (as lanes, a linha do tempo, a lista de itens e o seletor de carta saem de `Decks.jsx` para um componente compartilhado; a "fonte" é a coleção nos decks reais e o catálogo inteiro no sandbox), com seletor de raridade e nível em cada carta e os botões Tudo Comum / Tudo Lendário; conversão modelo do editor ↔ retrato v1; prévia por `/playtest/preview`; atalhos copiar deck real, copiar bot da etapa N, preencher pelo motor, exportar (copiar e baixar JSON) e importar (colar) |
| PT3b | partida de teste: A = sandbox ou deck real, B = bot de qualquer etapa ou sandbox (espelho); campo de seed, **Rejogar com a mesma seed** e **Sem variação**; console de eventos do `Match.trace` com filtros (tipo, lane, lado), busca por herói e painel de detalhe com a conta do duelo, sincronizado ao `ReplayBoard` nos dois sentidos |
| PT3c | selo **Teste** e filtro Teste/Reais em Partidas; console de eventos ao abrir uma partida casual em Partidas (PLAN-011 §4.1: o console aparece em toda partida da conta playtester); percurso em 1440 e 390 px; `ui_checks` com ação nova do modo playtester (`--playtest`); evidência `.atena/evidence/PT3c.md` · **feita** |

Critérios:
- **U1 (faixa)**: aparece em todas as páginas para o playtester e nunca para conta normal; não cobre conteúdo em 1440 nem em 390 px.
- **U2 (editor)**: monta qualquer carta do catálogo em qualquer raridade e nível; Tudo Comum e Tudo Lendário funcionam;
  erros do motor (tier, herói repetido) aparecem na tela; salvar, renomear, apagar; o limite de 30 tem mensagem.
- **U3 (atalhos)**: os cinco funcionam; exportar → importar devolve o mesmo deck.
- **U4 (partida)**: a mesma seed dá o mesmo log; sem variação fica marcado na partida; bot de qualquer etapa e espelho.
- **U5 (console)**: lista todos os eventos do trace; os filtros funcionam; o detalhe do duelo mostra os fatores e o total bate com o log.
- **U6 (sincronia)**: clicar num duelo do console destaca o replay e vice-versa.
- **U7 (Partidas e regressão)**: selo e filtro em Partidas; a tela de Decks reais sem regressão (`guide_shots` e
  `ui_checks` sem achados); visual conforme a bíblia r5.

## PT4: recorte e critérios (aprovados pelo dono em 2026-12-01)

Decisão: o lote roda na própria requisição, sem fila. Medido: 1000 partidas em 1,3 s no motor e 2,25 s no container.
Os limites do PLAN-011 §3 ficam: um lote por vez por conta (pela trava da conta) e 5.000 partidas de lote por dia. Se
o servidor de produção ficar lento, o lote passa para o worker do compose.

| Subetapa | Conteúdo |
|---|---|
| PT4a API | `POST/GET /api/playtest/batch` (N = 50, 200 ou 1000, seeds seguidas, sem trace; `PlaytestBatch` guarda os decks como estavam, as seeds e o agregado); `GET /batch/<id>`; `POST /batch/<id>/open {seed}` (recalcula com trace); `POST /tools {reset_day \| set_stage}`; `GET /versions`; "teria ganho" na partida de sandbox contra bot; Ledger `playtest_batch`, `playtest_reset`, `playtest_stage` sem movimento |
| PT4b Front | seção Lote na aba Partida de teste (agregado e "Abrir" em cada seed); "Copiar para relatório" no console e no lote (decks, seed, versões do motor e do catálogo, evento escolhido); aba Ferramentas |

Critérios:
- **PL1 (agregado)**: o agregado do lote bate com o motor rodado direto para os mesmos decks e seeds.
- **PL2 (limites)**: um lote por vez, 5.000 por dia, só os tamanhos 50/200/1000, 403 sem permissão; nada da economia se move.
- **PL3 (reprodução)**: abrir uma seed do lote dá o mesmo resultado que ela teve no lote.
- **PL4 (ferramentas)**: zerar limites e definir etapa funcionam, vão para o Ledger e não creditam moeda.

## PT5: recorte e critérios (aprovados pelo dono em 2026-12-01)

Já veio do M2.2: defesas de playtester fora da busca; desafio do playtester casual, sem ranking e sem mexer no
defensor, com "teria ganho"; playtesters fora da tabela do ranking.

| Subetapa | Conteúdo |
|---|---|
| PT5a Arena | a Arena diz ao playtester que o desafio é de teste (cartão "Fora do ranking", aviso, selo dos oponentes, resultado sem ranking e com "teria ganho"); "Abrir no console"; o playtester não recebe posição no ranking; teste do ranking |
| PT5b Defesa real na partida de teste | `GET /api/playtest/defenses` (defesas ativas de não-playtesters, ordenadas pela distância ao índice do lado A, até 50); lado B `{"defense": id}` com o retrato congelado, na partida de teste (seed, sem variação) e no lote; nada muda para o defensor |

Critérios:
- **PV1 (fora da busca e do ranking)**: nenhuma defesa de playtester na busca; nenhum playtester no ranking.
- **PV2 (sem efeito)**: o desafio do playtester, pela Arena ou pela partida de teste, não muda nada do defensor nem do atacante, e a tela diz isso.
- **PV3 (defesa real como lado B)**: mesma seed, mesmo log; entra no lote.
- **PV4 (console)**: o console abre para a partida da Arena.
