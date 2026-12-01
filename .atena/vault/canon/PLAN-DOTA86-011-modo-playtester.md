---
id: PLAN-DOTA86-011
title: Modo playtester (sandbox de decks, partidas casuais e console de eventos)
status: APROVADO r2 (2026-11-30): Q1 decidido pelo dono (permissão vem da conta Marizverso); Q2–Q9 aprovados como recomendados
date: 2026-11-30
depends: SPEC-DOTA86-004 (M1: Deck, Match, Ledger), SPEC-DOTA86-005 (circuito PvE), SPEC-DOTA86-009 (replay estruturado)
related: SPEC-DOTA86-008 (M2 PvP e ranking), PLAN-DOTA86-010 (guia: tarefas detectadas pelo estado real), PLAN-DOTA86-007 (VIP), PLAN-DOTA86-004 (conta Marizverso)
---

# Modo playtester

## 0. Resumo

Hoje só há duas formas de testar o equilíbrio: os simuladores em `tools/` (fora do site, só para quem roda Python) e
jogar de verdade com a própria coleção (lento: depende de baús, desgaste e limites diários). Falta o meio-termo: uma
pessoa de confiança, dentro do site, montar **qualquer** deck, jogar contra **qualquer** oponente e **ver por que** a
partida terminou como terminou.

A proposta tem três peças:

1. **Permissão de playtester** vinda da **conta playtester do Marizverso** (a aprovação de playtester do site). Toda partida dessa conta é **casual**: não mexe no
   ranking, não gasta durabilidade, não conta nos limites diários, não paga recompensa e não avança o circuito.
2. **Sandbox de decks**: um editor igual ao de Decks, mas a "coleção" é o **catálogo inteiro**, com a raridade, o nível
   do pro e a durabilidade escolhidos à mão. Os decks do sandbox ficam separados dos decks reais e não criam cartas.
3. **Console de eventos**: um painel que lista em ordem tudo o que aconteceu na partida (lojas, duelos, ouro, fim de
   fase, trono, resultado). Clicar num evento abre o **detalhe** dele: a conta completa do poder de cada herói,
   a rolagem, o empurrão, o ouro distribuído e a barra antes e depois.

Princípio: **o playtester enxerga a conta do motor sem conseguir mexer na economia de ninguém.** Tudo o que é
"poder de deus" vive no sandbox; nada do sandbox vira carta, moeda, ponto de ranking ou progresso.

## 1. Permissão e regras da conta

| Tema | Recomendação |
|---|---|
| Onde fica a permissão | **Vem do central** (decisão do dono, r2): a conta Marizverso aprovada como playtester (DEC-001 do site) é playtester no Dota86. O central publica um claim booleano `marizverso_playtester` no userinfo e na introspecção do cliente `dota86`. O Dota86 espelha o valor em `Player.playtester` (+ `playtester_checked`), **só leitura no admin** |
| Acesso continua aberto | O claim só liga o modo; **entrar no jogo** continua aberto a qualquer conta Marizverso (decisão de acesso de 2026-11-30 mantida) |
| Quando atualiza | No login (`bind`) e, ao usar `/api/playtest/*`, por nova introspecção com cache de 5 min. Claim ausente, falso ou central fora do ar → **não é playtester** (falha fechada). Perder a permissão desliga o modo na próxima checagem; o histórico casual fica |
| Contas de desenvolvimento | Login de dev (só com `DEBUG`) pode marcar playtester no admin, para testes locais; em produção esse caminho não existe |
| Quem confere | Sempre o servidor. Endpoints `/api/playtest/*` devolvem 403 sem a permissão; o front só esconde os botões |
| Partidas | `Match.casual = True` em **toda** partida da conta playtester, sandbox ou não (pedido do dono). Casual = sem ranking, sem desgaste, sem `full_reward_matches`, sem recompensa, sem XP de pro, sem avançar `pve_cleared`, sem cortesia de VIP |
| "Teria ganho" | O resultado mostra, só como informação, a recompensa que a partida pagaria numa conta normal (no console, evento `resultado`). Ajuda a testar a economia sem creditar nada |
| PvP (M2) | Os retratos de defesa de playtester **não entram** na busca de oponentes de jogadores normais; o playtester pode desafiar defesas reais, mas o defensor não ganha nem perde ranking nem Pontos de defesa |
| Mercado (M3) | Conta playtester bloqueada para troca e venda (evita vazar coleção de teste para a economia) |
| Guia (PLAN-010) | Partidas casuais **não concluem** tarefas do guia (a detecção pelo estado real ignora `casual`) |
| Histórico | Partidas casuais aparecem em Partidas com selo **Teste** e um filtro; não entram em estatísticas, Início nem "Tarefas do dia" |
| Marizetes e VIP | Intocados. Nenhuma ferramenta do playtester mexe na carteira do central nem em `subscriber_until` |
| Faixa visível | Com o modo ativo, uma faixa fixa no topo: **MODO PLAYTESTER · partidas não contam**, para não confundir prints com o jogo real |

## 2. Sandbox de decks

- **Modelo novo `SandboxDeck`** (não reaproveitar `Deck`): `owner`, `name`, `tactic`, `team` (`{id, rarity}` ou nulo) e
  `slots` com ids **do catálogo**, não de `Card`:
  `{"position": 1, "pro": {"id", "rarity", "level"}, "hero": {"id", "rarity"}, "starting": [{"id", "rarity"}],
  "items": [{"id", "rarity", "durability"}]}`. Vira `Lineup` direto, sem passar por `_draft` (que confere dono).
- **Mesma validação do motor** (`catalog.validate_lineup`): tier certo, máximo de itens, sem herói repetido. O sandbox
  dá qualquer carta, mas **não** quebra as regras do jogo (senão o teste não vale).
- **Editor**: reaproveita a tela de Decks e a prévia ao vivo (`deck_draft_preview` ganha uma variante sobre o
  `Lineup` montado). Seletor de raridade e de nível em cada carta; botões **Tudo Comum / Tudo Lendário**.
- **Atalhos**: **Copiar deck real** (o deck vira sandbox com as raridades atuais), **Copiar bot da etapa N** (o bot do
  circuito vira um deck editável), **Preencher pelo motor** (o `autofill` com o catálogo inteiro na raridade
  escolhida), **Exportar/Importar JSON** (para colar em relatório ou passar a outro playtester).
- Limite: 30 decks de sandbox por conta.

## 3. Partidas de teste

| Função | Recomendação |
|---|---|
| Lado A | Qualquer deck do sandbox ou deck real (sempre casual) |
| Lado B | Bot de **qualquer** etapa (sem trava de progresso), outro deck do sandbox (espelho, A × B), e no M2 uma defesa real |
| Seed | Aleatória por padrão; campo para fixar a seed. Botão **Rejogar com a mesma seed** depois de trocar uma carta: mostra o efeito de uma mudança isolada |
| Sem variação | Opção de desligar a rolagem ±10% (`seed=None` no motor), para ver o resultado "puro" |
| Lote | **Simular N partidas** (N = 50, 200 ou 1000, seeds sequenciais): taxa de vitória, motivo (trono, barra, poder), fase final, barra média por fase. É o `pve_sim` dentro do site. Limite: 1 lote rodando por conta, 5.000 partidas/dia |
| Pacote de reprodução | Botão **Copiar para relatório**: JSON com deck A, deck B, seed, versão do catálogo e do motor e o evento selecionado. Vira evidência em `.atena/evidence/` sem reescrever nada |

## 4. Console de eventos

### 4.1 O que mostra

```
┌ Console · Partida #812 (teste) · seed 1938274 ───────── [filtros ▾] ┐
│ 001 LOJA     Inicial · A comprou 9 itens, B comprou 8              │
│ 002 DUELO    Early · Safe lane: A 41,2 × 37,9 B → A empurra 3,1     │
│ 003 DUELO    Early · Mid: A 28,0 × 33,5 B → B empurra 4,4  ◀ aberto │
│ 004 OURO     Fim do early · A +1.840, B +2.210 (B atrás: +15%)      │
│ ...                                                                 │
│ 019 RESULT.  B venceu pela barra no late (−6,2) · teria ganho 12 P  │
├─────────────────────────────────────────────────────────────────────┤
│ Detalhe 003 · Mid (Early)                                           │
│  A · Invoker (Miracle-, Lendário, nv 7)                              │
│    base 18,0 × passivo 1,10 × nível 1,07 × sinergia 1,15 ×          │
│    tática 1,00 × time 1,04 = 25,4 → rolagem ×1,10 = 28,0            │
│    itens ativos: Bottle (C), Null Talisman (R)                      │
│  B · Storm Spirit ... = 33,5                                        │
│  Margem 0,089 · peso 1,0 × push 1,2 → empurrão 4,4                  │
│  Barra +3,1 → −1,3   ·   high ground: não                           │
└─────────────────────────────────────────────────────────────────────┘
```

- Tipos de evento: `loja`, `duelo`, `ouro` (farm e comeback no fim de cada fase), `fase` (barra ao fim), `trono`,
  `resultado`. Filtro por tipo, por lane e por lado; busca por herói.
- Clicar no evento abre o detalhe; clicar no herói dentro do detalhe abre a carta. Em `duelo` com destaque no **replay**
  (`ReplayBoard`): o console e o replay ficam sincronizados (selecionar um rola o outro).
- O console aparece em toda partida da conta playtester (sandbox ou não) e no lote mostra o agregado, com link para
  abrir qualquer partida do lote.

### 4.2 De onde vêm os dados (motor)

Hoje o motor guarda `events` como **texto** e `replay()` como resumo; a conta do poder (`raw × passivo × nível ×
sinergia × tática × time`) é feita em `power.slot_power` e jogada fora. Proposta:

- `play_match(..., trace=False)`: com `trace=True`, o motor grava `MatchResult.trace`, lista de eventos estruturados
  `{"seq", "type", "phase", "summary", "detail"}`. `slot_power` ganha um retorno opcional com os fatores.
- **Critério T1**: `trace=True` não muda nada do resultado (mesma seed → mesmo vencedor, barra, compras, log),
  verificado em teste sobre o pool do `M0-balance`.
- **Critério T2**: o detalhe de cada duelo **fecha a conta**: o produto dos fatores bate com o poder do log (±0,05).
- Partidas normais continuam sem trace (custo e tamanho no banco iguais aos de hoje). Partidas casuais guardam o trace
  em `Match.trace` (JSON); lotes guardam só o agregado e as seeds (reabrir uma partida do lote a recalcula, já que o
  motor é determinístico pela seed).

## 5. Ferramentas da própria conta (opcional, recomendo só as duas primeiras)

1. **Zerar limites do dia** (baús, avulsas, forja, treino) para testar lojas várias vezes.
2. **Definir etapa do circuito** (`pve_cleared`), para testar o fluxo de uma etapa sem rejogar as anteriores.
3. *(não recomendado agora)* Creditar Pontos/Fragmentos à própria conta: com o bloqueio do mercado seria seguro, mas
   embaralha o teste de economia; o "teria ganho" e o lote cobrem a necessidade.

Toda ação dessas vai para o `Ledger` com `action="playtest_*"` (auditoria), mesmo quando não move moeda.

## 6. Etapas

| Etapa | Conteúdo | Depende |
|---|---|---|
| **PT0 Regras** | `Player.playtester` (espelho do claim, leitura no `bind` e reintrospecção), `Match.casual`, `battle_pve` respeitando casual (sem recompensa/desgaste/progresso, com "teria ganho"); admin; testes de que nada da economia se move | — |
| **PT1 Motor** | `trace=True`, fatores do `slot_power`, eventos de ouro e fase; critérios T1 e T2 | — (paralelo ao PT0) |
| **PT2 Sandbox API** | `SandboxDeck`, `/api/playtest/decks`, `/preview`, `/battle` (qualquer etapa, espelho, seed, sem variação), copiar real/bot, exportar/importar | PT0, PT1 |
| **PT3 Front** | faixa do modo, editor do sandbox, console com detalhe sincronizado ao replay, selo Teste em Partidas | PT2 |
| **PT4 Lote e ferramentas** | simular N (em segundo plano, com limite), pacote de reprodução, zerar limites, definir etapa | PT3 |
| **PT5 PvP** | exclusão das defesas de playtester da busca; desafio casual a defesas reais | M2.2 |

Ordem sugerida: PT0 e PT1 juntos (são pequenos e independentes), depois PT2 → PT3. O PT4 pode esperar o primeiro uso real.
Cuidado de calendário: o M2.2 também mexe em `api/game/` e migrações; PT0/PT2 devem entrar numa janela em que a API
esteja livre (mesma regra registrada no HANDOFF).

## 7. Riscos

- **Vazamento para a economia**: um caminho de código esquecido que credita algo numa partida casual. Mitigação: o
  `casual` é decidido num único ponto (`_is_casual(p)`) e há teste para cada efeito (moeda, ledger de recompensa, XP,
  desgaste, contadores, `pve_cleared`, VIP).
- **Custo de CPU do lote**: 1.000 partidas por clique. Mitigação: limites do §3, execução em segundo plano.
- **Trace mudar o motor**: mitigado pelo T1.
- **Playtester confundir jogo real com teste**: faixa fixa e selo Teste.
- **Permissão dada por engano ou revogada no site**: a fonte é o central; o Dota86 reconfere a cada 5 min no uso do modo e falha fechado.
- **Dependência do site**: até o central publicar o claim, só contas de dev (com `DEBUG`) testam o modo. Pedido registrado na passagem `SPEC-DOTA86-006/handoff-para-conversa-do-site.md` §6.

## 8. Perguntas (respondidas em 2026-11-30)

- **Q1**: ~~Flag local no admin~~ → **Decidido (dono, 2026-11-30): a permissão vem da conta playtester do Marizverso** (claim do central; ver §1).
- **Q2**: **Toda** partida da conta playtester é casual (inclusive com deck real), como você pediu, em vez de só as
  do sandbox? **Recomendado: sim, toda.** Para testar a progressão real, usa-se uma conta normal.
- **Q3**: Casual também **não paga recompensa nem XP e não avança o circuito** (além de não gastar recursos), mostrando
  só o "teria ganho"? **Recomendado: sim.**
- **Q4**: Sandbox com **modelo próprio** (`SandboxDeck`, ids do catálogo) em vez de criar cartas reais numa conta-sombra?
  **Recomendado: modelo próprio.**
- **Q5**: O sandbox respeita as regras de montagem do motor (tier, máximo de itens, sem repetir)? **Recomendado: sim.**
- **Q6**: Console com trace estruturado no motor (PT1), em vez de interpretar o texto do log no front?
  **Recomendado: trace no motor.**
- **Q7**: Incluir o **lote de N partidas** no site (PT4)? **Recomendado: sim, depois do PT3.**
- **Q8**: Ferramentas de conta: só **zerar limites** e **definir etapa**, sem creditar moeda? **Recomendado: sim.**
- **Q9**: Bloquear playtesters no PvP ranqueado como defensores e no mercado (M3)? **Recomendado: sim.**
