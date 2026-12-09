Atena, vamos continuar o Dotinha86. Leia este contexto antes de qualquer ação.

## Estado em 2026-12-09: Subir tudo (PLAN-DOTA86-081)

- **PUBLICADO em 2026-12-09 21:36 UTC (`6736bb4076a2 -> b986327e93ba`, sem migração, sem rollback; troca de api e web levou ~8 min com o `start_period` novo de 900 s).** Kit da VPS com `start_period` 900 s e rollback que só restaura o banco com migração (feito pela conversa do site, sobre os arquivos da VPS). Combate novo ligado; Feed desligado. Antes disto: pacote `Dota86-b986327e93ba.tar` (sha256 `5458de20e73949df39f87e1b639bfc1c71dcefccbb5cfe42dd446cb0d7f573f7`, em `.atena/generated/pacotes/`) = `b986327`: nota `2026-12-09.3` do Feed + `start_period` 900 s no repositório; sem migração nova. Substitui o `376a1158a600` (descartado). Arte: reaproveitar a da VPS (`Dota86-art-20261209.tar`, sha `36f3f826…`). (pedido: `vault/drafts/PEDIDO-para-conversa-do-site-healthcheck-dota86-r1.md`, atendido). **Ondas 1 e 3 ACEITAS pelo dono em 2026-12-09 ("tudo certo" na conferência em tela do dota86-dev, com o `b986327e93ba` no ar). Falta:** playtest do dono do Feed e ligar `DOTA86_MARKET_ENABLED=1` e `DOTA86_MARKET_FEED_ON=1` (Onda 4); conferir telas.
- **PUBLICADO em 2026-12-09 22:54 UTC (`b986327e93ba -> 32c4db817065`, sem migração, sem rollback, ~7 min de aquecimento) com o Mercado e o Feed LIGADOS PARA TODAS AS CONTAS LOGADAS** (`DOTA86_MARKET_ENABLED=1`, `DOTA86_MARKET_PILOT_IDS=*`, `DOTA86_MARKET_FEED_ON=1` em `secrets/api.env`, conferidas na API; decisão do dono: "deve ser liberado para todos com conta logada"; cópia `api.env.pre-feed-<data>`). Playtesters vão testar o Feed no dota86-dev; falta o retorno deles. Reversão das três chaves: `0` e recriar a API. O ajuste abaixo já foi publicado neste pacote.
- **(Já publicado no `32c4db817065`) commit `181b241`:** área do time na preparação do desafio menor e sem contorno amarelo (pedido do dono); nota `2026-12-09.2` sem a palavra "Diamante". Juntar com o que vier do playtest do Feed; cada publicação deixa o site fora do ar ~8 a 12 min (aquecimento).
- **INCIDENTE 2026-12-09 20:28 UTC (RESOLVIDO, ver acima):** publicar `376a1158a600` (nota do Feed) falhou e fez rollback: com `DOTA86_COMBAT_V2=1` o `warm_index` leva ~10 a 12 min na VPS e o `start_period` do healthcheck é 60 s. Site fora ~13 min; banco restaurado do backup das 20:29. **No ar: `6736bb4076a2`, combate novo ligado.** `376a1158a600` NAO publicado. Ver `evidence/INCIDENTE-081-publicacao-com-combate-novo.md`. **Antes de qualquer nova publicacao:** corrigir o prazo do healthcheck (kit do site) ou desligar a chave durante a publicacao.

- Plano: `vault/drafts/PLAN-DOTA86-081-subir-tudo-pendente-r1.md`. **Onda 1 PUBLICADA no dota86-dev em 2026-12-09 19:43 UTC (`e67083ae97d3 -> 6736bb4076a2`, migração `0060`, backup ok; falta conferir as telas):** `Dota86-6736bb4076a2.tar` + `Dota86-art-20261209.tar`
  (`.atena/generated/pacotes/`; registro em `evidence/PUBLICACAO-081-onda1.md`). Pacote da `main` com combate novo e Feed **desligados**; visíveis: Loja (074 C), Gema (078), visual (079), nota `2026-12-09.2`.
- `origin/main` em `faadca5` (push feito); `6736bb4` (nota de patch) ainda sem push.
- **Onda 3 feita em 2026-12-09 ~19:58 UTC: `DOTA86_COMBAT_V2=1` ligada no dota86-dev** (`evidence/PUBLICACAO-081-onda3.md`; healthcheck da VPS tem `start_period` 60 s, usada a opção B). Falta o dono conferir as telas; Onda 4 (Feed) depois.
- **Antes (ja cumprido):** aviso da Gema, depois Onda 3 (ligar `DOTA86_COMBAT_V2=1` em janela marcada, com `warm_index --reindex`) e Onda 4 (Feed).
- No ar antes disso: `e67083ae97d3` (lote B do 074), confirmar no log da VPS se o `8acd868a8606` (B-006) foi publicado.

## Estado em 2026-12-09: Feed de drops no Mercado (PLAN-DOTA86-080)

- Plano: `vault/drafts/PLAN-DOTA86-080-feed-de-drops-no-mercado-r1.md`. **Aprovado por plano pelo dono**, com D1 alterada: entram **Rara, Épica e Lendária**.
  Lotes A a C **implementados local, sem commit, push nem publicação** ([FEED-080](evidence/FEED-080.md); estado em `state/conversations/local-dotinha86-feed-20261209/plan.yaml`).
- Interruptor `DOTA86_MARKET_FEED_ON` (desligado; pede `DOTA86_MARKET_ENABLED=1`). Migração `0060_drop_feed`. Só `shop` e `career`, só perfil público, 7 dias.
  Aba "Feed de drops" em Mercado; "Propor troca" reaproveita `trades.create` sem mudar regra. Opção `feed_autolist` (desligada) anuncia os drops na vitrine.
- **Falta:** playtest do dono; nota de patch (não criada); revisão do texto de privacidade do Manual; medição de frequência e custo por baú; commit, push e publicação, cada um com autorização.
- Árvore ainda com trabalho alheio sem commit (`winchance*`, `package-lock.json`, planos): ao commitar o Feed, pegar só os arquivos do Feed (lista em FEED-080 e `git status`).

## Estado em 2026-12-09: Combate novo (PLAN-DOTA86-075)

- Lotes 0 a J implementados e **commitados localmente** (`3fb71ae` a `167e889`, `ba745fb`, `d9791ae`), atras da chave `DOTA86_COMBAT_V2`
  (**desligada**; com ela desligada o hash do motor nao muda). **Playtest unico aceito pelo dono (2026-12-09).**
  Evidencias: `evidence/LOTE-*-075.md` e `evidence/LOTES-E2B-J-075.md`; estado: `state/conversations/local-dotinha86-combate-20261208/plan.yaml`.
- Mediana de ~52 min por partida (p95 58,6; max 65,2); 1.500/1.500 partidas terminam. Nada calibrado.
- **Counters (2026-12-09):** lista aprovada pelo dono e commitada (`a02084c`): 50 relacoes do Dotabuff (ranked, cruzando as duas paginas
  de cada par; limiar 2,5 pontos e 15 mil partidas; `strong` a partir de 3,5). Motivos escritos por mecanica, de memoria: revisao fina e do dono.
  Montador e previa do adversario ainda nao mostram a vantagem (so a batalha mostra).
- **Duracao (2026-12-09): mantida como esta.** Medida em 1.500 partidas por variante (`generated/duracao_075.py`): mediana 52 min, p95 60,8, max 67,4,
  1% acima de 65 min; tiro das torres -40%, high-ground das torres 0,75 e da barraca 0,90 tiram no maximo ~2 min da mediana. Decisao do dono: nao mexer.
- **Chance de vitoria:** `MODEL_V2` calibrado para o combate novo (so vale com a chave ligada; `python -B tools/win_chance_fit.py --v2 --write`); erro de
  calibracao 2,4% em 2.000 partidas. Indice de forca ainda nao medido.
- **Taticas (2026-12-09, adiado pelo dono: "depois a gente equilibra"):** Farmar para o late vence 92% no motor atual e 81% no combate novo;
  Push cedo 22% e 30%; Gank mid 34% e 35%; Equilibrada 53% e 55% (times de bot, `generated/taticas_075.py`). Nao mexer ate o dono pedir.
- **Log da luta:** feed de abates e anuncios de streak dentro do cartao de cada luta; a faixa do mapa saiu. Falta ver na tela (ambiente 5195 instavel quando outra conversa mexe em `api/`).
- **Counters nas telas e Manual (2026-12-09):** vantagens entre herois na preparacao do desafio (marcas e painel; `web/src/counters.js`, `catalog_json` traz `counters`);
  secao "Barracas, ancient e vantagens" no Manual e patch `2026-12-09.1` em `data/patch_notes.json`, os dois so com `COMBAT_V2` ligada
  (`combat_v2_on` no `/api/manual`, recurso `combat_v2` nas notas). O rascunho `NOTA-DOTA86-006` esta obsoleto.
- **Itens revisados (2026-12-09):** Halberd mira o inimigo com mais LETAL (`TRAVA_LETAL`), Vanguard 15% no early/mid e 10% no late
  (`TANQUE_FASE`), Pipe so imuniza contra EXPLODE e AREA (`IMUNE_SPLASH`); os outros 10 ficaram como estavam
  (`vault/drafts/REVISAO-ITENS-CHUTADOS-075-r1.md`).
- **Indice de forca com a chave ligada (medido 2026-12-09, `tools/index_sim.py`, seed 86, 500 pares):** erro 0,0116 com a escala 2,2
  (desligada: 0,0073; limite 0,01); melhor escala 2,74 ainda da 0,0108. Segue prevendo (maior indice vence 82% com diferenca 3-6, 95% em 6-12),
  mas mais ruidoso. Nao mexi na escala (calibrar fica para depois). **Custo: ~13 s por deck contra ~2 s** (o indice dos 25 bots e o de cada deck salvo
  ficam ~7x mais lentos). Perfil: sem ponto quente unico (resolve 5 s de 7: luta 2, poder 1,5, economia 1, itemfx 0,5; 32 lutas por partida
  contra 25). Cortei o desperdicio sem mudar resultado (memoria do inventario em `_SideState.active` e do poder por nivel em `_Game.power`):
  13,1 s → 10,4 s por deck (-20%), indices identicos nos 18 decks de referencia, 401 testes passam. Ainda ~5x mais lento que desligada.
- **Escala do indice, 2a medicao (2026-12-09, seed 87, 300 decks, 2000 pares de 20 partidas, chave ligada):** erro 0,0114 com 2,2;
  0,0108 com 2,5; melhor 2,7 com 0,0107. Concorda com a 1a medicao (melhor 2,74). Ganho de ~6%, ainda acima do limite 0,01 de
  `tools/index_sim.py`, que foi pensado para o combate antigo (parte do erro e ruido de 20 partidas por par). `LOGISTIC_SCALE` e uma
  constante so (chance mostrada e Elo), entao mudar o valor mexeria tambem com a chave desligada (melhor 2,26). **Decisao: nao mudar agora;**
  se for mudar, valor proprio para a chave ligada, junto da calibracao geral. Indice fechado como medido.
- **Cache do indice do deck e `warm_index` (2026-12-09):** `pvp.deck_index(cat, lu)` guarda o indice por (motor+catalogo, retrato) em memoria e em
  `/tmp`; usado em salvar defesa, lista de oponentes, batalha, diamond_pvp e `reindex_defenses`. Comando `manage.py warm_index [--reindex]`
  para rodar no deploy antes de subir (documentado em `DEPLOY.md`). **Falta, com sua autorizacao:** chamar o comando no `CMD`/entrada do
  `Dockerfile.api` (hoje so documentado).
- **Guia do combate novo (2026-12-09):** tarefa `combat-v2` "Entender o combate novo" (8 passos, fim de "Manter e evoluir"), so com `COMBAT_V2`
  (`FEATURE_TASKS` e `SEEN_TASKS` em `api/game/guide.py`), fora das metricas; ancoras `challenge.counters`, `challenge.marks`, `replay.log`.
  Desenho em `vault/drafts/GUIA-DOTA86-075-tarefa-combate-novo-r1.md`.
- **Pendencias:** escala do indice so na calibracao geral (valor proprio com a chave ligada); regra de item quebrado (D26) nao existe no meio da partida.
- **Falta, com autorizacao propria:** ligar a chave, push, pacote e publicacao. Ambiente do playtest: `.atena/generated/combate-075.yml` (porta 5195).

## Estado em 2026-12-09: Entrega visual do zip de 09/12 (PLAN-DOTA86-079; era 077, renumerado por choque com o PLAN-077 de farm por herói)

- Plano: `vault/drafts/PLAN-DOTA86-079-entrega-visual-2026-12-09-r1.md` (D1 a D6 na opção A; Lotes A a D aprovados e
  playtest aceito pelo dono). **Mergeada na `main`** em 2026-12-09 (merge autorizado); sem push e sem publicação.
  Evidências: `evidence/VISUAL-079-A.md` a `-D.md`.
- Entrou: 47 WebP, 7 prompts, manifesto; lote 02 (Roleta, baús temáticos, mapa da Carreira, insígnias) e lote 01 (arena,
  emblemas, estados vazios, verso de pedra, retorno de foco) por merge de 3 vias. Conflito com a `main` (PLAN-077/078):
  só `MatchOutcome.jsx`, resolvido mantendo a arte e o texto "Gemas". Build e 23 testes passam.
- **Ficou de fora:** batalha do lote 01 (`MatchStats.jsx`, `battle.css`, resto de `BattlePlayer.jsx`) e os leiautes
  antigos já substituídos (lista em `VISUAL-079-C.md`).
- Nota de patch proposta: `vault/drafts/NOTA-PATCH-079-visual-r1.md` (fora de `data/patch_notes.json`).
- **Falta, com autorização própria:** publicação (com a nota de patch). A pasta não rastreada `art/Dotinha86-entrega-visual/`
  guarda `HISTORICO.md` e `METODOLOGIA.md` da entrega; PNG mestres em `art/raw/` (ignorado).
- Ambiente de QA: API `visual077` (Docker, porta 8077) e front em `localhost:5299` (`.claude/launch.json` → `web-visual-077`).
  Contas descartáveis `atena_visual077` e `atena_visual077b`. Derrubar quando não precisar mais.

## Estado em 2026-12-07: Mural da comunidade (PLAN-DOTA86-071)

- Posts de jogadores com curtidas. M1 a M11 aprovadas, por lote, o dono modera. **Lotes A a D feitos e commitados localmente**
  (`evidence/MURAL-071-A.md` a `-D.md`); `DOTA86_POSTS_ON` desligado; migrações `0058` e `0059`.
- Playtest e nota de patch **aceitos pelo dono** (2026-12-07, "tudo certo"). **Falta, com autorização:** push,
  publicação e ligar o interruptor. Antes de abrir ao público: análise jurídica das imagens.

## Estado em 2026-12-07: Comunidade (PLAN-DOTA86-068)

- Aprovado por plano; **commitado localmente** (`598b8f5`), sem push nem publicação. Playtest do dono **aceito** (2026-12-07).
  Evidência: `evidence/COMUNIDADE-068.md`. Interruptor `DOTA86_COMMUNITY_ON` desligado; migração `0057`; Pillow novo.

## Estado em 2026-12-07: Relógio do jogo (PLAN-DOTA86-065)

- **Aceito pelo dono** ("Aceito"), commitado localmente (`ca1797d`), **sem push nem publicação**. Botão no topo que desce a barra com os horários de reset;
  `me.clock` vem de `api/game/clock.py`. Plano: `vault/drafts/PLAN-DOTA86-065-relogio-de-resets-r1.md` (§9 troca o painel do Início
  pelo botão); evidências: `evidence/RELOGIO-065-B001.md` e `-B002.md`.
- Não observado em tela: a releitura pelo temporizador com a aba parada numa virada (só a simulação ao voltar para a aba).

## Estado em 2026-12-07: Patrocínio (PLAN-DOTA86-064)

- **Aceito e commitado localmente** (`73449e3` feat(dota86), `f8fc527` docs(atena)), **sem push e sem publicação**. B-001 a B-005 feitos; playtest do B-004 aceito pelo dono.
  Evidências: `evidence/PATROCINIO-064-B001.md` a `-B005.md`; arquivos: `evidence/PATROCINIO-064-COMMIT.md`; plano: `vault/drafts/PLAN-DOTA86-064-patrocinio-r1.md` (rascunho r2).
- O interruptor `DOTA86_SPONSORSHIP_ON` nasce **desligado** (dev `:-` vazio, prod `:-0`). Com ele desligado não há rota, painel, pílula, seção do Manual, tarefa do Guia nem nota de patch.
- **Falta, com autorização própria do dono:** ligar no dev, push e publicação. A migração `0054_sponsorship` vai junto das demais (0047 a 0055).
- Fora do escopo por decisão do dono: calibrar a renda (16,6 Pontos/dia com 16 cartas, sem ajuste), orçamento conjunto de Pontos, bônus de elenco, linhas no `metrics/v1`.
- Contas de teste locais descartáveis: `atena_patro` e `atena_patro2` (login de desenvolvimento só pelo nome; a senha está em `.env.local`, ignorado pelo git).
- Rodar a API com `DOTA86_FOUNDER_ON=` vazio: com o Fundador ligado, 5 testes alheios falham.

## Estado em 2026-12-06 (LEIA PRIMEIRO, para o restante; o bloco de 2026-12-03 abaixo é histórico)

**Plano ativo: PLAN-DOTA86-060** ([plan.md](specs/SPEC-DOTA86-060/plan.md), r6, aprovado por lote). Estado em
`.atena/state/conversations/local-dotinha86-diamantes-mercado-20261206/plan.yaml`.
- Aceitos: B-001 a B-014, B-016 e B-017. B-006 a B-009 estão no dev (`1910dd2eb8d7`). B-010 a B-014 (Mercado, Carteira de Diamantes, Loja
  VIP, Missões e PvP de teste com Diamantes) estão **só locais, sem commit e sem publicação**. A conversão real de
  Diamantes segue desligada e o PvP com Diamantes exige análise jurídica antes de qualquer publicação.
- **B-016 (Melhoria do Baú e Virar todas)**: aceito ([BAU-060-B016](evidence/BAU-060-B016.md)). Um Diamante libera Mãos
  extras, Pular abertura, Quick abrir e a nova Virar todas (pacote `chest_kit`, perk novo `flip_all`).
- **B-017 (chance de vitória e inventário inimigo)**: aceito ([COMBATE-060-B017](evidence/COMBATE-060-B017.md)). Motor: `engine/dota86/winchance.py` + `winchance_data.py`
  (gerado); recalibrar com `python -B tools/win_chance_fit.py --write` se o motor de lutas mudar (o teste
  `tests/test_winchance.py` avisa). A suíte da API tem 1 erro anterior: `test_achievements.PveGateTests`.
- **B-018 (Loja por fase em Preparar desafio)**: **aceito pelo dono em 2026-12-06** (item quebrado: a loja não deixa escolher, ver PLAN-063)
  ([LOJA-FASE-060-B018](evidence/LOJA-FASE-060-B018.md)). Regra única `sellsIn` (web/src/deck.js); fixture do front
  `tests/fixtures/shop_catalog.json` (`python -B tools/shop_fixture.py` se o catálogo mudar; `tests/test_shop_rules.py`
  avisa). `GET /api/collection` agora traz `reserved`.
- **Trava ao fechar a batalha** (pedido do dono, depois do rascunho [PLAN-062](vault/drafts/PLAN-DOTA86-062-partida-iniciada-e-partida-contada-r1.md)): implementada local e **aceita pelo dono no playtest (2026-12-06: "Tudo passou")** ([TRAVA-062-batalha](evidence/TRAVA-062-batalha.md)). É do cliente (`localStorage`); o furo do duelo com Diamantes (Lote B do PLAN-062) segue aberto.
- **Item quebrado** (regra do dono, 2026-12-06): não equipa, sai do deck ao quebrar, some em 24 h sem conserto. Rascunho [PLAN-063](vault/drafts/PLAN-DOTA86-063-item-quebrado-r1.md) com D1 a D7 e lotes A a C, **aprovado (2026-12-06, D1 a D7 e Lote A)**. **Lote A (servidor) implementado local** ([QUEBRADO-063-A](evidence/QUEBRADO-063-A.md)): 13 testes novos; **Lote B (telas e Manual) aprovado e implementado local** ([QUEBRADO-063-B](evidence/QUEBRADO-063-B.md)); **Lote C (playtest do dono) aceito em 2026-12-06 ("Tudo passou"): PLAN-063 fechado.** Pendências herdadas: `broken_expire` sem agendador (entra na publicação), defesa da Ranked não perde o item quebrado, testes com faixas antigas de durabilidade (`test:sandbox` e 4 do app `game`).
- **PLAN-062 Lote A (prova de abandono)**: aprovado e feito ([ABANDONO-062-A](evidence/ABANDONO-062-A.md)). PvE, Carreira e Ranked contam ao abandonar; só o duelo com Diamantes de teste escapa (teste `expectedFailure`). Lotes B e D e o restante do C aguardam aprovação; Q0 sem resposta.
- **PLAN-062 Lote B (duelo liquidado no `start`)**: aprovado e implementado local ([DUELO-062-B](evidence/DUELO-062-B.md)). 19 testes; playtest do duelo no ambiente do B-014 pendente. Replay do duelo, Lote D e o resto do C seguem sem aprovação.
- **PLAN-062 Lote C (batalha do duelo)**: aprovado (D1 a D4) e implementado local ([DUELO-062-C](evidence/DUELO-062-C.md)). O duelo grava o replay, abre a janela no início, trava a tela se fechar e tem Ver batalha; o convidado vê os lados trocados. Playtest do dono pendente (ambiente 5190).
- Próximos: B-019
  (Pro Net regional) pede piloto antes de expandir; B-012 ainda deve os demais grupos de melhoria (preços a aprovar).
- Fora do PLAN-060: SPEC-061 (arte fã-made Tier 1) está em DRAFT, sem plano ativo.
- O `.env` local liga o Fundador (`DOTA86_FOUNDER_ON=1`): para a suíte da API use `DOTA86_FOUNDER_ON=` (senão 2 testes de
  `test_founder` falham). Docker Desktop costuma estar desligado: `Start-Process "$env:LOCALAPPDATA\Programs\DockerDesktop\Docker Desktop.exe"`.
- Ambientes isolados de QA ficam em `.atena/generated/` (`b014-diamond-pvp-qa.ps1`, `b016-chest-qa.ps1`); rode sem
  redirecionar a saída (`*>` no PowerShell 5.1 faz o stderr do Docker virar erro).

## Estado em 2026-12-03 (LEIA ESTE; tudo abaixo é histórico e pode estar vencido)

**No ar** (`dota86-dev.marizverso.com`): `59c140588f00`, migrações até `0036` ([DEV-r19](evidence/DEV-r19.md)). O dono
publica pela VPS; o log colado é a prova. Antes de voltar uma versão, conferir se houve migração (a `0029` renumera o
avanço na Carreira).

**Marca aprovada:** Dotinha86 é o jogo e Dotinha+ é a assinatura. A troca local segue o B-001 do [plano r3](specs/SPEC-DOTA86-046/plan.md).

**Plano de conclusão:** aprovado uma vez para continuidade local. B-001 e B-002 aceitos localmente. A migração 0033 passou em PostgreSQL isolado. **B-003 aceito localmente:** baú de 6 cartas + 20% da sétima; o dono ampliou a meta do E2 para 30–65 dias e adiou balanceamento. Commit local autorizado em 2026-12-03; `b12c1b9ab9ac` publicado no dev; falta a conferência no uso e o playtest (B-006). Consulte o [estado por lote](evidence/CONCLUSAO-r3.md) antes de empacotar.

**Motor da roleta** (Melhoria, [SPEC-049](specs/SPEC-DOTA86-049/spec.md)): commit `e34d465`, publicada no dev ([MOTOR-r1](evidence/MOTOR-r1.md)), com o conserto do Pular na Roleta. Conferência no uso: o dono relatou tudo certo.

**Pular abertura** (Melhoria, [SPEC-048](specs/SPEC-DOTA86-048/spec.md)): publicada no dev ([PULAR-r1](evidence/PULAR-r1.md)). Conferência no uso de `b12c1b9ab9ac`: o dono relatou tudo funcionando; playtest pendente.

**No jogo:** partida por lutas com janela de batalha; Carreira de 25 etapas calibrada ([PVE-r10](evidence/PVE-r10.md));
Ranked por índice 0–25 (escala 2,2, [RANK-INDICE-r1](evidence/RANK-INDICE-r1.md)); 346 cartas (35 times, 175
pro-players); Avisos, Perfil, Coleção Colecionador × Combate; bloqueio de nicks; Pacote Fundador **ligado até
2027-01-02**, só para contas playtester, que não recebem o pacote. O dono decidiu lançar assim e assumir os riscos
jurídicos (PLAN-033 §10).

**Git:** há `origin` privado (`marizada86/dotinha86`); push feito em 2026-12-03 a pedido. Commit, push, pacote e
publicação continuam só com autorização, a cada vez.

**Em aberto**
- MMR (B-009): [revisão r2](specs/SPEC-DOTA86-019/revisao-r2.md) decidida em 2026-12-03 (faixa 8,0; **bot conta na
  calibração, por enquanto**; construir com 5 defesas ativas ou mais; [MMR-r4](evidence/MMR-r4.md)). Não construído.
  Pedido das faixas ao site não enviado.
- Moderação: `ban_account` e `rename_nick` **no ar** (ver DEPLOY.md). `delete_account` é só
  reserva, para pedido da própria pessoa ([SPEC-044](specs/SPEC-DOTA86-044/spec.md)); o dono prefere banir.
- Bônus do baú (B-011): [SPEC-042](specs/SPEC-DOTA86-042/spec.md) construída e aceita localmente; não publicada. Pacote de 3 cartas não feito.
- Playtest M1.4: nunca feito; adiado pelo dono ([roteiro](specs/SPEC-DOTA86-007/roteiro-playtest-2026-12.md)).
- Roleta, Amigos, Chat: sem spec nova.
- Painel de avisos de pagamento do Fundador e vínculo do Discord: dependem da conversa do site. Discord: ver
  `evidence/DISCORD-r3.md` e o PLAN-034 r2 (trabalho de outra conversa).
- Antes de lançamento aberto: fotos dos pro-players, nomes, logos, medalhas.

**Cuidados**
- Outras conversas às vezes editam a mesma árvore: conferir `git status` e commitar só o próprio trabalho.
- `python -I tools/package_prod.py` exige árvore limpa; com arquivo alheio modificado, gerar numa `git worktree` do HEAD
  (copiando `web/public/art/official/`).
- A API local só migra ao reiniciar. Medições pesadas deixam o site local muito lento.
- Comandos para o dono: `scp` em bloco PowerShell, sem `ssh`; comandos da VPS em bloco separado.

## Projeto
- **Dota86**: jogo colecionável de combate do Marizverso, irmão do CS86 (o CS86 simula, o Dota86 compara: "super trunfo" em 3 fases). Fan game com nomes reais de heróis, itens e pros; arte própria. A revisão de propriedade intelectual fica para depois (decisão do dono).
- Pasta: `d:\dev\marizverso\games\dota86` (branch `main`, `origin` privado no GitHub).
- Metodologia **ADD** em `.atena/`: `vault/canon/` (planos aprovados), `vault/drafts/`, `specs/`, `evidence/`, `generated/` (fora do git). Política em `.atena/add.yaml`: **commits, merge, publicação e dependências novas exigem aprovação explícita minha**; nunca dar push nem publicar sem eu pedir.
- Eu costumo responder "recomendações aprovadas". Sempre feche com recomendações claras, marcando a recomendada.

## Leia primeiro
1. `README.md` (estado e comandos)
2. Planos em `.atena/vault/canon/`:
   - `PLAN-DOTA86-001` (jogo, roadmap M0–M4), `-002-farm` (ouro, lojas, ordem de build), `-003-economia-raridade` (Pontos × Fragmentos, 4 raridades com potencial, XP do pro)
   - `-004-conta-marizetes` (login OIDC e compras no padrão da Ruth; Marizetes vêm de **doações**)
   - `-005-forja` (item descoberto no baú pode ser forjado: cópia Comum, grátis, 1/dia, só requisito até Rara; não funde nem desmonta)
   - `-006-catalogo-beta` (r2 pelos dados do OpenDota, §9–§10)
   - `-007-vip` (VIP 10 Marizetes/mês, **única forma de pay-to-win**, progride 1,5×, só progressão)
3. Specs: `SPEC-DOTA86-004` (M1), `-005` (circuito PvE), `-006` (conta e carteira + `handoff-para-conversa-do-site.md`), `-007` (roteiro do playtest M1.4, DRAFT)
4. Evidências mais recentes: `M0-balance-r7`, `ECON-r4`, `PVE-r4`

## Histórico (2026-12-02); vale o bloco de 2026-12-03 no topo
- **Discord do Dotinha86 ([PLAN-DOTA86-034](vault/canon/PLAN-DOTA86-034-discord-dotinha86.md), aprovado, por lote):** B-001 feito e aprovado, em commit local aqui e no site, sem push ([DISCORD-r1](evidence/DISCORD-r1.md), SPEC-035): `discord/` aqui e `--config` na ferramenta do site (`marizverso.com/services/discord`). Nada criado no Discord. Ícone `D86`. B-002: o dono criou o servidor (`1577995172740988938`) e convidou o bot; estrutura **aplicada** no servidor (43 ações, 2º dry-run limpo, [DISCORD-r2](evidence/DISCORD-r2.md)). **r2 aprovada** ([r2](vault/canon/PLAN-DOTA86-034-r2-discord-estrutura-e-vinculo.md): estrutura do print, `Membro` por conta vinculada): B-A em commit local e **B-B feito**: a estrutura nova está no servidor e a antiga foi apagada ([DISCORD-r3](evidence/DISCORD-r3.md)). Categorias com sufixo `86` (`ajuda86` a `equipe86`). Falta a conferência do dono e o E9 (permissão do bot); B-C (vínculo no site): [passagem escrita](vault/drafts/PEDIDO-para-conversa-do-site-vinculo-discord-dotinha86.md), sem commit; a construção começa quando o dono a entregar à conversa do site.
- **Janela da batalha (2026-12-03), aprovada pelo dono ("Aprovadissimo") e em commit local:** resultados dos combates à esquerda; à direita os dois times com inventário 3×2 e frags; painel de altura fixa ([PLAN-035](vault/canon/PLAN-DOTA86-035-batalha-altura-fixa.md), SPEC-036, [BATALHA-r3](evidence/BATALHA-r3.md)); média de 35 s em 1×.
- **B-008c1 (só medição) feito, em commit local** ([PVE-r8](evidence/PVE-r8.md)): P3 falha com os bots provisórios; 1,4% das contas novas simuladas não montam deck (risco já aceito na ECON-r16; ver o adendo). c2 (calibrar) não liberado.
- **B-008b feito, em commit local** ([LUTAS-r5](evidence/LUTAS-r5.md), SPEC-033): escada de 25 etapas, bots **provisórios**, migração `0029` (depois da `0028` do Fundador). Falta o B-008c; nada de publicar.
- **B-008a feito, em commit local** ([LUTAS-r4](evidence/LUTAS-r4.md), SPEC-032): 10 times sul-americanos (35 times, 175 pro-players), fora dos bots até o B-008b. API: 378 OK, 1 pulado, 1 falha do pacote Fundador (outra sessão). B-008b e c não liberados; a trava de publicação continua.
- **F-001 (Pacote Fundador) construído e desligado, em commit local** ([FUNDADOR-r1](evidence/FUNDADOR-r1.md), SPEC-034, migração `0028`).
- **B-007b feito, em commit local** ([LUTAS-r3](evidence/LUTAS-r3.md), SPEC-031): partida por lutas **ligada** na `main`, migração `0027`. **Não publicar nem gerar pacote antes do B-008.**
- **B-007a feito, em commit local** ([LUTAS-r2](evidence/LUTAS-r2.md), SPEC-030): naquele lote o motor seguia desligado. Índice em duelos não prevê as lutas; Carreira fica mais difícil. 
- **Pacote Fundador:** [PLAN-DOTA86-033](vault/canon/PLAN-DOTA86-033-pacote-fundador.md) aprovado (P1 a P7); F-001 não liberado; sem data de lançamento.
- **Remote:** existe `origin` (GitHub privado `marizada86/dotinha86`), com push até `698a154`; os textos "sem remote" abaixo estão velhos.
- **Pacote atual: `30cc81c6a6df`** ([DEV-r7](evidence/DEV-r7.md), [passagem](vault/drafts/PASSAGEM-DOTA86-para-plano-do-site-pacote-30cc81c.md)), com os lotes B-001 a B-006; substitui o `ed771a973d31`. Publicação no plano do marizverso. Próximo lote: **B-007** (partida por lutas ligada), com aprovação.
- **B-006 (painel e capacidade) feito, em commit local** ([MELHORIAS-r3](evidence/MELHORIAS-r3.md), SPEC-029, migração `0026`): 16 Melhorias; falta `replay_2x` (B-007). Conta nova começa com 1 deck. 
- **B-005 (Quick e "Sim, tenho certeza") feito, em commit local** ([MELHORIAS-r2](evidence/MELHORIAS-r2.md), SPEC-028): 11 de 21. Próximo: B-006 (painel e capacidade), com aprovação.
- **B-004 (Melhorias de Lote) feito, em commit local** ([MELHORIAS-r1](evidence/MELHORIAS-r1.md), SPEC-027): 6 de 21. Fora do pacote `ed771a973d31`. O reparo do deck (Início e Decks) também tranca, por decisão do dono; próximo B-005, com aprovação.
- **Roteiro único: [PLAN-DOTA86-032](vault/canon/PLAN-DOTA86-032-menu-pendencias-e-roteiro.md) (APROVADO, por lote).** Pendências na §2, lotes na §5; o playtest M1.4 ficou para o fim, no `dota86-dev.marizverso.com`. **B-001 (menu novo) feito** ([MENU-r1](evidence/MENU-r1.md)); **B-002 liberado** (nota de patch 2026-12-02.3, commits locais e pacote). **A publicação não é daqui:** vai num plano do marizverso, junto do novo painel admin. Pacote pronto: `ed771a973d31` ([DEV-r6](evidence/DEV-r6.md), [passagem](vault/drafts/PASSAGEM-DOTA86-para-plano-do-site-pacote-ed771a9.md)). Faltam o dono rever as telas e o playtest.
- **No ar no dota86-dev:** `bce42e6b7dc0` (patch 2026-12-02.2), migrações até `0024` ([DEV-r5](evidence/DEV-r5.md)); o dono conferiu e disse "tudo certo". Voltar = trocar só as imagens, sem restaurar o banco.
- **Pacote avulso:** pro-player da Carreira só depois da etapa vencida; limite por janela de 8 h (00h, 08h, 16h de Brasília): 2 gratuito, 3 DOTA86+ ([ECON-r16](evidence/ECON-r16.md)). Medir com dados reais: janelas usadas por dia e etapas vencidas por dia.
- **Testes:** motor `PYTHONPATH=engine python -m pytest tests -q`; API `docker compose run --rm api python manage.py test`; web `npm run test:*` (8).
- **M5 (MMR), [SPEC-DOTA86-019](specs/SPEC-DOTA86-019/spec.md):** M5.1 no motor, **ainda desligada no jogo** (commitada). A lista por força reprovou ([MMR-r1](evidence/MMR-r1.md)); o dono adotou oponente sorteado (força até 8,0 e MMR até 500); sem ninguém, bot (+10/−10) ([MMR-r2](evidence/MMR-r2.md), [MMR-r3](evidence/MMR-r3.md)). Faltam M5.2 (API e migração), M5.3 (telas) e M5.4 (métricas e pacote); pedido ao site em `vault/drafts/PEDIDO-para-conversa-do-site-faixas-de-mmr-dota86.md`.
- **Medalhas das patentes ([PLAN-DOTA86-029](vault/canon/PLAN-DOTA86-029-medalhas-oficiais-das-patentes.md), [RANK-r1](evidence/RANK-r1.md)):** feitas e testadas no local, em commit local, **não publicadas**. Em outra máquina: `python -B tools/rank_art.py` e `python -B tools/art_fetch.py --check`. A M5.3 passa as estrelas ao `RankMedal`.
- **Fila:** R3c (times regionais e abertos), F1b-2 (escada de 25 etapas), cores/logo/tática dos times novos.
- **Fotos dos pros completas no local (2026-12-02):** os 125 pro-players têm foto (8 reaproveitadas de cartas antigas, 57 baixadas da Liquipedia; `data/seed/pros.json`), em commit local (`c53be11`), **não publicado**. Em outra máquina: `python -B tools/art_fetch.py`. Continua só em testes. A do Raven é antiga (camisa da Blacklist).
- **Partida por lutas ([DESIGN-DOTA86-027](vault/canon/DESIGN-DOTA86-027-partida-por-lutas.md), APROVADO):** vence quem derruba o trono; lutas em três trilhas. **Motor pronto e desligado** (`MATCH_ENGINE = "duels"` em `rules.py`; [SPEC-DOTA86-022](specs/SPEC-DOTA86-022/spec.md), [LUTAS-r1](evidence/LUTAS-r1.md), `python -B tools/fight_match.py 86`), em commit local, não publicado. Não ligar sem tratar as pendências da LUTAS-r1 (telas e console no formato antigo, índice de força ~6× mais lento e em outra escala). Sem balancear agora. Mecânica aprovada na página de conferência (`python -B tools/fight_html.py`; gerador ainda sem commit). **Janela com cadência e minimapa construída, em commit local** ([SPEC-DOTA86-023](specs/SPEC-DOTA86-023/spec.md), [BATALHA-r1](evidence/BATALHA-r1.md); ver no local com `DOTA86_MATCH_ENGINE=fights`; W6 "aprovado"; abates com herói e resumo da partida construídos ([PLAN-030](vault/canon/PLAN-DOTA86-030-quem-mata-e-estatisticas.md), [BATALHA-r2](evidence/BATALHA-r2.md)), falta o dono assistir de novo; revisa o [PLAN-DOTA86-026](vault/canon/PLAN-DOTA86-026-batalha-ao-vivo.md); SPEC-020 suspensa). Mexe em `PvpPage.jsx` e `Replay.jsx`, como o M5.3.

## PLAN-DOTA86-025 (R3b + R4, 2026-12-02)
- Catálogo: 25 times e 125 pro-players (16 times do TI 2026; Lendas marcadas `circulation: "lenda"`). Dados de `data/research/circuitos/ti2026.json` via `tools/build_catalog_real.py` (idempotente, só acrescenta). Os blocos abaixo ainda citam o catálogo antigo (60 pros, 12 times).
- PvE recalibrado (`PVE-r7`, P1–P4 passam; semente 89, 240 candidatos). **Etapa 7 é um muro de ~20%** (a carta de time do bot), aceito pelo dono; alvo registrado 0,20.
- Economia `ECON-r14`: E2–E9 passam.
- Pendências: Spirit/Aurora/Yandex do seed diferem do elenco do TI; times novos sem foto, cores, logo e tática própria; falta nota de patch; R3c (regionais/abertas) e F1b-2.
- Plano §13 (menu e MMR) aprovado; M1 (Log) e a pesquisa R5a já commitados por outra conversa.

## Estado (2026-12-02; veja `git log` para o último commit)
- **Motor** (`engine/dota86`, Python puro): fases early/mid/late, barra de push com high ground, farm, três lojas (inicial, fim do early, late), ordem de build estrita, **sem receitas** (compra o item final com o ouro), raridade com potencial, variação ±10% por duelo com seed. Regras só em `rules.py`; economia só em `economy.py` (inclui a tabela `DAILY_LIMITS` gratuito × VIP e o produto `dota86_vip`).
- **Catálogo beta** (`data/seed/`, fonte de verdade): 60 heróis, 60 itens completos + 16 iniciais, 60 pros, 12 times (9 campeões históricos do TI + Team Spirit, Team Yandex e Aurora atuais). Gerado por `tools/catalog_beta.py` a partir de `tools/opendota_import.py` (dados brutos em `data/raw/`, fora do git).
- **Circuito PvE** (`engine/dota86/pve.py`): 4 circuitos × 5 etapas, bot fixo por etapa calibrado por taxa de vitória (`tools/pve_sim.py --calibrate --apply` → `data/seed/pve_bots.json`); Amador sem desgaste; 1ª vitória e fecho de circuito dão recompensa; ponte Amador → Regional calibrada contra o deck do 3º dia.
- **Economia**: baú com **7 cartas**; Forja grátis 1/dia (VIP 2); VIP com recompensa ×1,5 e limites maiores; 3 dias de VIP de cortesia ao fechar o Amador.
- **Site local** (Docker Compose: PostgreSQL 17 + Django `api/` + React/Vite `web/`): coleção, lojas, Forja, decks com "Preencher com a coleção" (pelo motor), circuito PvE com replay, página "VIP e Marizetes". Login com a conta Marizverso (OIDC) e compra do VIP com Marizetes implementados do lado do Dota86, **desligados por padrão** (`.env.central`, ver `.env.central.example`); login de desenvolvimento só com DEBUG.
- **Critérios**: A1–A8, F1–F6, E1 (combate); E2–E5 (economia; E3 = VIP 1,50–1,56×; E5 revisto); P1–P4 (circuito). Todos passam.
- **Início e baús (PLAN-DOTA86-012, 2026-12-01)**: conta nova nasce **sem cartas** e abre na Loja o **pacote inicial de 5 baús** (35 cartas, 19 garantidas). **Baús temáticos** (Pros, Heróis, Itens, Posição): 5 cartas, **80 Pontos**, chances normais, mesmo limite diário. Bots do PvE recalibrados para o novo início (PVE-r5). Migração `0008`.
- **Guia (G2–G3, 2026-12-01)**: `/api/guide` (migração `0009`), página `#/guia`, convite no 1º acesso e "Próximo passo do guia" no Início; 13 tarefas em 3 capítulos (colecionável → Missão 1: primeiro combate → manter e evoluir). Evidência GUIDE-r2. **(Hoje são 17 tarefas: `CHAPTERS` em `guide.py`, desde o PLAN-020; `sets` e `requests` entraram depois.)**
- **UI fase 7**: F1–F9 corrigidas; bíblia visual **r5** (contraste em matriz). Evidência UI-r7.
- **Testes**: 123 do motor (`python -B -m unittest discover -s tests`) e 137 da API (`docker compose run --rm api python manage.py test game`); `npm run test:guide`, `npm run test:cards`, `npm run test:sandbox`, `npm run test:trace`, `npm run test:report` e `npm run test:manual` (em `web/`; o fixture do trace sai de `python tools/trace_fixture.py`).

- **Deck pelo colecionador, Arena como conquista, conquistas e títulos (PLAN-DOTA86-013, APROVADO 2026-12-01)**:
  K0–K3 feitas e commitadas (2026-12-01) ([K-DOTA86-013](evidence/K-DOTA86-013.md), ECON-r6, PVE-r6, GUIDE-r4 em
  `.atena/generated/guide-r4`). Pacote de 5 baús **aleatórios** com piso por posição; kit de 160 Pontos e
  10 Fragmentos; `dota86.collector` (buracos e dicas); `dota86.achievements` (24 conquistas); migração **0013**
  (`Achievement`, `Player.title`); Arena trancada até "Pronto para a Arena"; páginas `#/conquistas` e dicas em
  Decks e no Guia. Calibração do dia 1: `python -B tools/collector_sim.py [--grid]`.

## Pendências
- **Acesso (decisão de 2026-11-30)**: qualquer conta Marizverso pode testar, inclusive num `dota86-dev.marizverso.com`; sem aprovação de playtester, cargo ou Discord (o playtest do site, DEC-001, é fechado por aprovação: o cliente `dota86` não deve herdar isso). Já está na passagem para o site.
- **Conta e carteira no central** (conferido em 2026-11-30: o central ainda não tem nada do Dota86): a passagem `.atena/specs/SPEC-DOTA86-006/handoff-para-conversa-do-site.md` precisa ser levada pelo dono à conversa do site (cliente OIDC `dota86`, escopo `dota86:purchase`, carteira `/api/internal/dota86-wallet/v1`, produto `dota86_vip`). Depois: integração local ponta a ponta.
- **Posições dos 30 pros novos**: aprovadas como estão (2026-11-30): `.atena/vault/canon/CATALOGO-DOTA86-posicoes-beta.md`. Palos no lugar de skiter fica para uma revisão de temporada.
- **Rodada do dono no navegador (2026-11-30)**: [PLAYTEST-M14-2026-11-30](evidence/PLAYTEST-M14-2026-11-30.md); corrigidos login 403 (CSRF), deck incompleto com mensagem enganosa, ordem da coleção (raridade e poder) e saldo de Marizetes com o símbolo oficial no topo. Falta conferir no celular.
- **Playtest M1.4** (`SPEC-DOTA86-007`): meta de o jogador novo montar o deck e vencer o 1º circuito em < 15 min; precisa de pessoas e, pela decisão do dono, da conta Marizverso funcionando.
- Pontos de observação: Push cedo aparece muito nos bots; "Farmar para o late" foi a tática mais fraca no pool antigo.
- Roadmap depois do M1: M2 (PvP assíncrono e ranking; medir antes de confiar no poder efetivo para o matchmaking), M3 (mercado), M4 (temporadas, passe, cosméticos), beta (VPS e domínio, só com aprovação).

- **M2 (PvP assíncrono e ranking)**: `.atena/specs/SPEC-DOTA86-008/spec.md` (APROVADA r1). **M2.0 feito** ([PVP-r1](evidence/PVP-r1.md), [PVP-r2](evidence/PVP-r2.md)). Decisão (§10): buscar oponente pelo **índice de força** (±1,5, abrindo até ±3, depois bots); teste de confronto fica de fora; MM1 revisto (mediana |vitória − 50%| ≤ 20 p.p.; índice dá 18). **M2.1 feito** (motor: `find_opponents`, `rating_update`, `rank_name` em `strength.py`). Retrato congelado do deck pronto (`snapshot.py`) e desenho da API no §12 da spec. Próximo: **M2.2** (API), **M2.2 feito** (2026-12-01, `api/game/pvp.py`, migração `0011`; SPEC-008 §13). M2.3 feito (Arena PvP, `#/pvp`; PVP-r3).

- **Guia e modo tutorial** (`PLAN-DOTA86-010` r2; execução em `SPEC-DOTA86-011`): G0–G4 feitas ([GUIDE-r1](evidence/GUIDE-r1.md), [GUIDE-r2](evidence/GUIDE-r2.md), [GUIDE-r3](evidence/GUIDE-r3.md)). Próximo: G5 (playtest). Conta gasta para testes: `docker compose exec api python manage.py dev_worn_account <nome_novo>`. Checagem: `npm run test:guide`; percurso: `python tools/guide_shots.py --out .atena/generated/<pasta> --user <novo>`.

- **Plano único das frentes** (`.atena/vault/canon/COORD-DOTA86-001-ordem-das-frentes.md`, APROVADO r2 em 2026-12-01): conta começa sem cartas com pacote inicial de 5 baús, baús temáticos, guia com o caminho do colecionável (Forja, Fusão…) antes da Missão 1 (primeiro combate), UI fase 7, ordem das migrações 0008–0012. Siga a §4 dele.

- **Durabilidade sorteada (PLAN-DOTA86-017, SPEC-DOTA86-015 FEITA, 2026-12-01)**: máximo por carta sorteado na faixa
  da raridade (Comum 2–4, Rara 3–5, Épica 4–6, Lendária 5–7; 25/50/25; meio = valor antigo). Forja e tutorial no meio;
  fusão com piso = maior máximo das duas; queima e reparo até o máximo da carta. `Card.durability_max` (migração
  **0015**, cartas antigas mantêm o valor de antes), retrato **v2** (`[id, raridade, atual, máximo]`, lê v1), selo
  "resistente" no topo da faixa, máximo editável no sandbox. Evidências DUR-r0…r3 e **ECON-r7**.
  **E5 agora é a média de 3 seeds pareadas** (decisão do dono; PLAN-005 §5). `economy_sim.py --fixed-durability`
  reproduz o modo antigo.
- **Telas no celular (2026-12-01)**: topo numa linha de 360 a 420 px (TOP-r1); filtros da Coleção atrás do botão
  "Filtros" (COL-r1); Decks com nome/tática atrás de "Ajustes" (DECKS-r1); Arena com Desafiar antes da defesa (PVP-r1);
  DOTA86+ com a comparação numa tabela (VIP-r1). Passada TELAS-r1.
- **`ui_checks` (UI-r8)**: agora espera chamadas `/api/` e esqueleto antes de medir (antes media telas carregando).
  Medições automáticas anteriores a 2026-12-01 14h podem estar subestimadas.

- **Regras do cartinha adaptadas (PLAN-DOTA86-019, APROVADO r2 em 2026-12-01; execução na SPEC-DOTA86-016, nível por lote)**:
  **B-001 feito, sem commit** ([B001-019-colecao](evidence/B001-019-colecao.md)): filtros "Dá para fundir", "Repetidos" e
  "Travadas", **fundir em lote** (`POST /api/combat/fuse-batch`, até `FUSE_BATCH_MAX` = 20 pares, um só lançamento) e
  **trava de segurança** por carta (`Card.locked`, migração **0016**, `POST /api/cards/lock`), mais Manual. Motor 136 e API 159 OK.
  **B-002 feito, sem commit** ([B002-019](evidence/B002-019-sorte-acumulada.md), [ECON-r8](evidence/ECON-r8.md)): **sorte
  acumulada** (garantia de Épica+ após 40 cartas de baú e de Lendária após 150, sempre na 1ª carta do próximo baú; migração
  **0017**; `python -B tools/economy_sim.py --pity off` reproduz o ECON-r7). Motor 144 e API 166 OK; E5 ficou em +0,054
  (piso +0,05).
  **B-003 feito, sem commit** ([B003-019](evidence/B003-019-colecoes-completas.md), [ECON-r9](evidence/ECON-r9.md)): **28
  coleções completas** (12 times, 2 edições, 5 posições, 4 atributos, 5 lojas), aba **Coleções** na Coleção, prêmio único por
  resgate (7/2 a 53/13 Pontos/Fragmentos; o catálogo todo paga 638 e 159), 10 conquistas novas (só título), migração **0018**
  (`SetClaim`), `GET /api/collections` e `POST /api/collections/claim`. Motor 153 e API 178 OK. **Pendências**: E9a falha só no
  casual (5,5% contra 5%) e o **E5 é ruído** perto do piso (+0,045 a +0,056 nas cinco tabelas): vale o dono decidir uma regra
  mais robusta para o E5. Dev: depois de rota nova, `docker compose restart api`.
  **B-004 feito (só simulação, sem commit)** ([ECON-r10](evidence/ECON-r10.md)): **Patrocínio** (a renda da coleção em horários
  fixos) passa em E2–E6 na escala ×0,13 (~9% dos Pontos de partidas, ≈ 18 Pontos/dia, E2 −2,5 dias); **Coringa** ×1 (0,9% e
  0,3%) passa e encurta o E2 em ~2 dias; **Girar não é recomendado agora**. **O E5 mede ruído**: efeito real de **+0,048** em 24
  seeds, antes e depois do plano (3 seeds passam ou falham ao acaso); **o dono decide a regra** (recomendado: média de 12 seeds,
  piso +0,04). Patrocínio e Coringa ficam para planos próprios depois do M1.4. Só `tools/economy_sim.py` mudou.
  **B-007 feito, sem commit** ([B007-019](evidence/B007-019-pedir-personagem.md), [SPEC-DOTA86-017](specs/SPEC-DOTA86-017/spec.md)):
  **Pedir personagem** (`#/pedidos`, menu Cartas): pedido de pro, herói, item ou time que falta, +1 de outros jogadores, só o dono
  decide no Django admin (ações Em análise, Aprovar para a temporada, Adicionado); o aprovado entra na próxima temporada de
  catálogo, não na hora. Limites 3 novos/dia, 10 abertos, 20 apoios/dia (igual para VIP); sem foto, sem moeda; conquista Olheiro
  (só título). Migração **0019**; `python manage.py catalog_requests` lista os aprovados. Motor 159 e API 204 OK.
  **PLAN-DOTA86-019: plano de voo concluído** (B-001 a B-004 e B-007, todos sem commit). Ficam para o dono: **commitar** (um commit
  só, ver as evidências), **B-005/B-006** depois do M1.4, **Patrocínio e Coringa** (planos próprios) e a **regra do E5**. (simula o **Patrocínio**, a renda da
  coleção em horários fixos, e Coringa e Girar, sem código) e B-007 (**Pedir personagem**, começa por uma spec). B-005 e B-006
  só depois do M1.4. Estado da execução em `.atena/state/conversations/local-3f224626-…/plan.yaml`.
- **Atena 0.5.0 instalada (2026-12-01)**: `AGENTS.md`, `CLAUDE.md`, `.atena/methodology/0.5.0/`, `installation.json`;
  ainda sem commit. O `add.yaml` não mudou.
- **Nova versão do dota86-dev com arte oficial (2026-12-01, [DEV-r2](evidence/DEV-r2.md))**: no ar está `69e35fe69d85`
  (migrações 0001–0015, arte procedural, login ainda não confirmado pelo dono). **(Atualização 2026-12-02: o de `cde908a` e a arte oficial já foram publicados; o pacote atual é o `8c27f2dcb285`, com o Guia, ver [DEV-r3](evidence/DEV-r3.md).)** Pacotes, em
  `.atena/generated/pacotes/` (fora do git): `Dota86-cde908a2def4.tar` (sha256 `886912cd…41da`, migrações até 0019, todas
  aditivas, sem variável, segredo ou dependência nova) e `Dota86-art-20261202.tar` (sha256 `a5f22a36…d604`; 60 heróis, 76 itens,
  9 logos, 56 fotos). Motor 159, API 204 (DEBUG=0 na imagem de produção) e `npm run test:*` OK; 201 arquivos de arte servidos
  pelo nginx da imagem web. Decisão do dono: arte oficial no dota86-dev enquanto estiver em testes (emenda à D4 do site e ao §4
  da B-D0); para retirar é preciso reconstruir a web sem o tar de arte (`package_prod.py --no-art`), não basta a variável.
  **Bloqueio**: o `dota86-dev-atualizar.sh` e o `compose.yaml` do kit do site ainda assumem procedural (recusam o MANIFEST
  `official`, extraem um tar só). Patch pronto em `vault/drafts/site-patch-cde908a/` e texto para colar na conversa do site em
  `vault/drafts/PEDIDO-para-conversa-do-site-dota86-dev-cde908a.md` (§0); a conversa do site decide e aplica no kit (o Dota86
  não mexe no repositório dela). Depois: dono leva os tar à VPS e roda o script (comandos na §4 do pedido). Falta: ver no celular
  as telas novas (Coleção, Coleções, Pedidos) e o teste de login no `69e35fe`. O commit congelado do pacote continua `cde908a`;
  commits posteriores só tocam `.atena/` (fora do pacote por `export-ignore`).

- **Guia com o caminho do colecionador (PLAN-DOTA86-020, 2026-12-02)**: commitado (`ab56a91`, `8c27f2d`); Guia passa a ensinar aba Coleções, Filtros,
  Travar carta, Fundir em lote e Sorte acumulada; tarefas novas `sets` e `requests` (15 → 17). Evidência [GUIDE-r6](evidence/GUIDE-r6.md).
  **Publicado no dota86-dev em 2026-12-02 01:58 UTC** (janela do dono; sondas ok; ver DEV-r3): `Dota86-8c27f2dcb285.tar` (sha256 `54f1ef1a…4626`) + `Dota86-art-20261202.tar` (sha256 `a5f22a36…d604`, igual ao anterior),
  em `.atena/generated/pacotes/`; motor 159, API 205 sob `DEBUG=0` na imagem de produção, `test:guide` e `test:manual` OK ([DEV-r3](evidence/DEV-r3.md)).
  Sem migração nova. A janela é do dono (comandos na resposta do chat; script `dota86-dev-atualizar.sh` com os dois tar).

- **Marizetes no dota86-dev (PLAN-DOTA86-021, 2026-12-02)**: a carteira está **desligada de propósito** (`DOTA86_WALLET_ENABLED=0`, rc6a só login); a Central já tem
  a carteira do Dota86 (rc6b) desligada (`/snapshot` → 503). Plano em `vault/drafts/PLANO-DOTA86-021-…`, pedido ao site em `vault/drafts/PEDIDO-para-conversa-do-site-carteira-marizetes-dota86-dev.md`,
  revisão de contrato em [CONTRATO-CARTEIRA-r1](evidence/CONTRATO-CARTEIRA-r1.md) (protocolo bate; achado: token de 15 min).
  **SPEC-DOTA86-018 aprovada, implementada e commitada localmente (sem push)** ([SESSAO-TOKEN-r1](evidence/SESSAO-TOKEN-r1.md)): token vencido não derruba mais a sessão (botão "Renovar conta Marizverso")
  e aviso da renovação semanal. API 232 OK (dev e `DEBUG=0`), motor 159, `test:*` OK. **Não ensaiado contra a Central real (B-D2)** nem visto no navegador.
  Faltam: aceite do login no dota86-dev (dono, PC e celular), kit B-D4 do site (worker e flags), B-D2, pacote e janela (o tree tem mudanças da frente 022 fora deste commit).
  **Preços mudaram (PLAN-DOTA86-023, canon, 2026-12-02):** DOTA86+ a 5 Marizetes/mês; pacotes de 1, 3 e 6 meses (5, 15 e 30) sem desconto; sem pacote de 12 meses. Feito no Dota86; a Central (rc6b) ainda vende 10/27/51/96 e precisa de versão nova antes de ligar a carteira (§4 do pedido ao site).

- **PLANO-DOTA86-022: arte própria, auditoria de UX, nick, excluir deck, reparo e Forja (2026-12-02; commitado local, sem push)**
  Plano `vault/drafts/PLANO-DOTA86-022-arte-completa-e-auditoria-ux.md` (aprovado, Q1–Q10). Commits `4de29f3`, `60ada88`, `99ac23f`, `31bd86c` e o do U4.
  - **Arte** ([ART-r1](evidence/ART-r1.md), [ART-r2](evidence/ART-r2.md)): `Dota86-arte-completa.zip` importado (36 WebP em `web/public/art/own/`, fichas em `art/prompts/`,
    brutos em `art/raw/` fora do git); `tools/art_own_manifest.py` (sha256, dimensões, orçamento; `--check`). Abertura de baú em **sobreposição** sobre o Altar
    (`OpeningOverlay.jsx`, `ChestOpening.jsx`, `ownArt.js`) com **fila baú a baú**, Pular, movimento reduzido; baú na Loja, cristal na Oficina, cenário de Entrada no login.
    Variantes de pacote/moeda/cristal/vinheta lado a lado em `#/biblia`. **Falta**: verso da carta e FX-RUNAS (o dono gera), pacote rasgando (Q3), moeda e vinhetas nas telas, bíblia r10, medir ≤ 3 clarões/s, termos de uso do gerador (Q7).
  - **Fechar ao clicar fora** (U1): Guia, seletor de carta, confirmação e detalhe (`closeOnBackdrop`, `useDismissOutside` em `ui.jsx`). O modal de importar do playtester **não** fecha (tem texto digitado).
  - **Nick** ([N1-nick](evidence/N1-nick.md)): `Player.nick` (migração **0020**), `POST /api/nick`, `GET /api/nick/check`; `/api/me` **não devolve mais o e-mail**; ranking, Arena e "Olá" usam o nick; modal no 1º acesso da conta Marizverso (`NickDialog.jsx`).
    A lista de bloqueio de palavras (`api/game/nick.py`, `BLOCKED_SUBSTRINGS`) está **vazia, para o dono preencher**.
  - **Excluir deck** ([N2](evidence/N2-excluir-deck.md)): `DELETE /api/decks/<id>`; conquistas, tarefa do Guia, histórico e defesa do PvP ficam. **Cartão da conta** no menu com plano DOTA86+ e aviso a 3 dias do vencimento ([N3](evidence/N3-dota86plus-no-menu.md)).
  - **Reparo e Forja** ([U3](evidence/U3-reparo-e-forja.md)): Oficina > Reparo com Reparar tudo / o que couber, **Forja grátis no reparo** (forja e queima em um passo), Queimar sugeridas; API `repair-batch`, `forge-repair`, `burn-batch`; aviso de desgaste no Início e em Decks; PvE com recompensa do dia e circuitos concluídos recolhidos.
  - **Economia** ([ECON-r11](evidence/ECON-r11.md), [ECON-r12](evidence/ECON-r12.md)): o reparo era 87–93% dos Fragmentos gastos; **`REPAIR_FRAGMENTS_PER_POINT` 5 → 4 (aplicado)**. Forja sem banco de cargas nem 2 por dia (ganho ≤ 5% do reparo). `tools/wear_probe.py` (desgaste real do motor: 26,5 pontos por partida em deck cheio) e novas opções do `economy_sim.py`
    (`--forge-repair`, `--forge-bank`, `--forge-limits`, `--skip-days`, `--repair-price`, `--train`, `--forge-discovery`). **Pendente de decisão**: regra do E5 (recomendado: média de 12 seeds, piso +0,04) e um sumidouro de Fragmentos (o VIP junta ~30 mil parados no dia 90, em qualquer preço).
  - **Forja exige a posse** ([FORJA-posse](evidence/FORJA-posse.md)): para forjar é preciso ter uma cópia **que não seja da Forja** na coleção; vender ou queimar a última tira o direito (a descoberta do álbum fica). `real_item_ids` em `services.py`; sem migração.
  - **PLAN-DOTA86-024 (APROVADO 2026-12-02, em `vault/canon`)**: plano único de raridade dos itens e PvE de entrada (F1), catálogo de **Melhorias** (F2: Dashboard, quick sell/fundir/reparar/leilão, "Sim, tenho certeza", lote, deck novo comprável, rounds 2x; pagas em **Fragmentos ou 1 Marizete**), avisos e Perfil (F3), Loja baú × pacote (F4), Roleta (F5), Perfil/Amigos (F6), Chat (F7).
    **F0 feita e PUBLICADA** ([F0-planos-e-patch](evidence/F0-planos-e-patch.md), [DEV-r4](evidence/DEV-r4.md)): três planos do DOTA86+ à vista ("Em breve") e **"O que mudou no último patch"** no Início (`data/patch_notes.json`, migração **0021**). **No ar no dota86-dev desde 2026-12-02 12:54 UTC: `3b43ce13bcee`** (antes `b6ce051c32c9`; migrações 0020 e 0021 aplicadas; backup `dota86_dev-20261202T125254Z.dump`; a **carteira está ligada** no dev e os pacotes de 3 e 6 meses seguem desligados). Falta o dono conferir no navegador (e-mail sumiu, nick, patch, planos, baú).
    **F1a concluída na simulação ([ECON-r13](evidence/ECON-r13.md)), sem commit**: recomendado **I2** (itens 90/8,5/1,3/0,2) + teto Rara no pacote inicial + garantia sem item + **avulsa a 30 Pontos**; E2 51,5 dias, E3 1,471, E5 passa. Aguarda decisão do dono para virar padrão (F1b+). Detalhe técnico: interruptores no motor (`ITEM_RARITY_ODDS`, `STARTER_ITEM_MAX_RARITY`, `PITY_NO_ITEM`, todos desligados por padrão) e opções no `economy_sim.py` (`--item-odds`, `--starter-item-cap`, `--pity-no-item`, `--singles-limit`, `--single-price`, `--fusion-scale`).
  - **U4** ([U4-ajustes-das-telas](evidence/U4-ajustes-das-telas.md)): barra da Sorte acumulada e preço nos baús temáticos (Loja), "Só as que tenho" e "Selecionar cartas" (Coleção), Arena com a defesa primeiro e ranking recolhido, filtro e "Mais perto de desbloquear" (Conquistas), DOTA86+ sem a carteira enquanto desligada, exemplos em Pedir personagem.
  - Testes: API 270+, motor 159, `test:guide`, `test:manual`, `test:account`; `tools/ui_checks.py` sem contraste abaixo da meta.
  - **Falta (resumo)**: A4/A5 de arte, U0 (auditar Partidas, Playtest, Bíblia, replay, Fusão/Treino em uso e o celular), restos da U3 (Forja ordenada por "falta no deck", Treinar os 5, Preencher só os itens), tarefas do Guia para as novidades (nick, excluir deck, Reparar tudo),
    **pacote do dota86-dev (`DEV-r4`)** com arte, migração 0020 e o reparo a 4 (janela do dono). Conta de teste local: `atena_u3` e outras `atena_*` (apagáveis).

- **Métricas agregadas para o painel do site (2026-12-02; pedido da conversa do site, sem commit)**: `GET /api/internal/metrics/v1`
  (contrato `metrics/v1` em `D:/dev/marizverso.com/.atena/specs/SPEC-DASHBOARD-ESTATISTICAS-20261202/`), **desligado por padrão**
  (`DOTA86_METRICS_TOKEN` vazio → 503). Só agregados, nenhum id/nick/e-mail; contas `playtester`, partidas `casual` e `playtest_*`/`marizetes_*` ficam fora.
  Decisões do dono: D1 `DailyActivity` (+ `sessions` e `active_seconds`), D2 `data_epoch` = menor `django_migrations.applied`, D3 `Deck.created`,
  D4 consulta manual pelo site, **D5 estado congelado por dia** (`StateSnapshot`, 36 h). Migrações **0022** e **0023** (aditivas, reversíveis).
  Código: `api/game/{activity,metrics,metrics_views}.py` (+ `guide.done_batch`, só leitura); 349 testes da API OK; as fixtures do site
  estão em `api/game/testdata/metrics-v1/`. O coletor real do site aceitou os 8 dias (D-7…hoje) contra o servidor local.
  Evidência [METRICS-r1](evidence/METRICS-r1.md); pedido ao site em `vault/drafts/PEDIDO-para-conversa-do-site-metricas-dota86-dev.md`.
  **Falta**: o dono commitar; pacote e janela do dota86-dev (migrações 0022–0023 + `DOTA86_METRICS_TOKEN` no `env_file`); o site cadastrar
  URL e token e decidir a supressão dos totais (ver o pedido); pedir ao site as chaves novas no catálogo.

## Para o dono (não trava nada; anotado na noite de 2026-12-01)
- **PLAN-DOTA86-019 B-001**: ver no navegador, com uma conta que tenha pares: Coleção (chips novos e travar no detalhe) e
  Oficina > Fusão (botão "Fundir em lote"); falta o celular. Não há cadeado próprio na bíblia visual (usa o escudo).
- **Arte de pros e times (PLAN-DOTA86-015, [CARD-r4](evidence/CARD-r4.md))**: commitada (2026-12-01). Pro = jogador genérico na camisa do time + herói de assinatura; time = logo original (com a chave) ou brasão nas cores originais; Aurora sem logo (patrocinador de apostas). Logos: `python -B tools/art_fetch.py`.
- **Foto original dos pros (PLAN-DOTA86-015 §8, [CARD-r5](evidence/CARD-r5.md))**: só em testes (decisão do dono 2026-12-01). 56 fotos da Liquipedia via `art_fetch`, fora do git, atrás de `DOTA86_ART=official`; `photo_focus` no seed enquadra o rosto. **Tirar antes de lançamento aberto.** Não commitado.
- **Guia na lateral direita; PvE e Arena trancadas por conquista** ([UI-guia-lateral-e-travas](evidence/UI-guia-lateral-e-travas.md)): commitado (2026-12-01), bíblia r7; conquista nova Primeiro deck destrava o PvE. Falta o dono ver com uma conta nova.
- **PLAN-DOTA86-014** (pacotes do DOTA86+ de 3, 6 e 12 meses): S0–S2 feitas; falta o site cadastrar os três produtos
  (passagem SPEC-DOTA86-006 §7) e então ligar `DOTA86_WALLET_BUNDLES_ENABLED=1`.
- **PLAN-DOTA86-013**: rever no navegador com uma conta nova (pacote → dicas → deck completo → Amador → Arena).
  Já feitos (aprovados em 2026-12-01): commit da K0–K3, bíblia r6 (Título e Cartão de conquista), SPEC-007 r2 com PT1′.
- Rever no navegador, com uma **conta nova** (login de dev com nome novo): convite → pacote inicial → Guia. É também o ok visual da G1.
- Conferir o preço de **80 Pontos** dos baús temáticos (ECON-r5: neutro em relação ao baú comum; 100 Pontos virava armadilha).
- Levar a passagem SPEC-DOTA86-006 (com o §6, `marizverso_playtester`) à conversa do site.
- Recrutar 3 a 5 pessoas para o playtest M1.4.

## Próximo passo recomendado
PT0 do playtester feita (SPEC-DOTA86-012, migração `0010`) e M2.2 do PvP feito (API, SPEC-DOTA86-008 §13, migração `0011`). PT2 do playtester feita (sandbox, migração `0012`). M2.3 feito (Arena PvP no navegador, PVP-r3). PT3a feita (faixa do modo, editor do sandbox em `#/playtest` com o editor de Decks compartilhado em `DeckLanes.jsx`, atalhos, exportar e importar; evidência PT3a). PT3b feita (aba "Partida de teste" com seed, rejogar e sem variação; console de eventos em `MatchConsole.jsx` sincronizado ao replay; evidência PT3b). PT3c feita (selo Teste e filtro Reais/Teste em Partidas, console ao abrir partida casual, `ReplayConsole` compartilhado; comando de dev `dev_playtester USUARIO` e `tools/ui_checks.py --playtest NOVO`; evidência PT3c): **PT3 fechada**. PT4 feita (lote de 50/200/1000 na própria requisição, 1 por vez e 5.000/dia, abrir qualquer seed; "Copiar para relatório" com decks, seed, versões e evento; aba Ferramentas: zerar limites e definir etapa; "teria ganho" no sandbox contra bot; `api/game/playtest_views.py`, migração `0014`; evidência PT4). PT5a feita (Arena diz ao playtester que o desafio é de teste, "Abrir no console", playtester sem posição no ranking; evidência PT5a). PT5b feita (defesa real de não-playtester como lado B da partida de teste e do lote, `GET /api/playtest/defenses`; o defensor não é afetado; evidência PT5b): **modo playtester (PLAN-011) fechado**. Testes: as duas sessões usam o mesmo banco `test_dota86`; antes da suíte inteira, esperar o container `api-run` da outra sair. Manual do jogo no Guia (PLAN-DOTA86-016, SPEC-DOTA86-014): MAN0 feita (números do motor em `engine/dota86/manual.py`, `GET /api/manual`; ao mudar `rules.py`/`economy.py`, rodar `python -B tools/manual_fixture.py`); MAN1 feita (abas Tarefas/Manual na lateral, `#/guia/manual/<seção>`, `ctx.openManual`, `npm run test:manual`); MAN2 feita ("?" ao lado do título de 9 telas via `HelpLink`, "Saiba mais" nas tarefas; tela nova com "?": declarar em `HELP_PLACES`): **PLAN-016 fechado**. Topo no celular e pílula do saldo com 40 px: feitos (TOP-r1). Cache do índice dos bots feito (arquivo por impressão digital do motor e do catálogo + aquecimento na subida, `api/game/apps.py`; em produção, ligar `DOTA86_WARM_CACHES=1`; evidência PVP-r4). Quando o site entregar a carteira: integração ponta a ponta e playtest M1.4 junto com a G5.

## Dicas de ambiente
- Windows; `python` é o 3.14 local; Docker Desktop (`docker compose up -d`; front em http://127.0.0.1:5173, admin em :8000/admin).
- Docker Desktop fora do ar: `Start-Process "$env:LOCALAPPDATA\Programs\DockerDesktop\Docker Desktop.exe"` e depois `docker compose up -d`. Depois de rota nova na API, `docker compose restart api`.
- Python do projeto: sem `-I` quando precisar de pacotes do usuário (ex.: `python -B tools/ui_checks.py`, que usa Playwright); com `-I` nos scripts de arquivos baixados.
- **`docker compose build` falha com "failed to execute bake"**: gere a imagem com `docker build -t dota86-api api`.
- No Bash, heredocs com aspas simples ou crases dentro quebram: grave scripts no scratchpad com a ferramenta Write e rode com `python -I`.
- O console do Windows é cp1252: em scripts que imprimem nomes de pros, use `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`.
- OpenDota limita chamadas (HTTP 429): o importador já espera e tenta de novo.
- Calibrações longas (`pve_sim.py --calibrate`, `economy_sim.py` com 100 jogadores) levam minutos: rode em segundo plano.
- Antes de reescrever dados, copie `data/seed/` para o scratchpad.
- `ui_checks` e scripts Playwright: use `tools/ui_checks.py` `login`/`goto` (o `goto` já espera a tela pronta).
- Build de checagem no container: `MSYS_NO_PATHCONV=1 docker compose exec -T web npx vite build --outDir /tmp/b` (sem a
  variável, o Git Bash troca `/tmp` por um caminho do Windows e cria uma pasta `web/C:` no projeto).

## 2026-12-07 · PLAN-DOTA86-062 Lote D

Implementado local, sem commit: nonce no POST de partida (migracao 0056) e aviso de batalha nao vista. Playtest pendente: `.atena/evidence/NAOVISTA-062-D.md`.
Lote D aceito no playtest (2026-12-07). Sem commit.

## 2026-12-07 · agendador do item quebrado e defesa reservada

- `broken_expire --every` e servico `janitor` (producao): local, sem commit.
- Aprovado: manter a defesa congelada com item quebrado; dispensar o aviso ao fechar no Inicio/Ranked; B-019 e B-012 esperam.
- Regra nova do dono: cartas na defesa nao lutam em outro lugar. Plano PROPOSTO: `.atena/vault/drafts/PLAN-DOTA86-067-defesa-reservada-r1.md`.

## 2026-12-07 · PLAN-DOTA86-067 Lote A

Defesa reservada no servidor e Ranked so com defesa ativa (D8). Local, sem commit: `.atena/evidence/DEFESA-067-A.md`. Falta Lote B (telas, botao Tirar defesa, Manual).

## 2026-12-07 · PLAN-DOTA86-067 Lote B (parte 1)

Ranked (Tirar defesa, aviso) e aviso no desafio: `.atena/evidence/DEFESA-067-B1.md`. Selos e Manual esperam o commit do PLAN-066. Sem commit.

## 2026-12-07 · PLAN-DOTA86-066 Elenco commitado

Commits locais `7d5ab11` (codigo) e `3cd2992` (documentos), com aprovacao do dono. Sem push nem publicacao. API sobre a combinacao commitada: 650 testes OK.

- Playtest do dono aprovado, com o ajuste do Patrocinio em cada carta, commitado em `24cfd01`.
- Pendente: publicar; depois do patch, o reset das contas, so quando ele pedir.
- Nao verificado no navegador: treino do deck, Comum com e sem par, "Mostrar como" do Guia, celular real.
- Para a PLAN-067: o Lote B (selos e Manual) pode seguir sobre este commit.

## 2026-12-07 · PLAN-DOTA86-067 ajustes do playtest

Dica no Desafiar, deck de defesa fora das listas de ataque e contorno nas cartas: `.atena/evidence/DEFESA-067-B3.md`. Reteste do dono pendente. Sem commit (janitor junto).

## 2026-12-07 · PLAN-DOTA86-067 e agendador commitados

Playtest e ajustes feitos; commit local aprovado pelo dono ("aprovado"): `e33c2e5` e `90f72f1`. Sem push nem publicacao.

## 2026-12-07 · tela de Decks

Cartas e mochilas no mesmo campo, aceita e commitada localmente ("Aprovadissimo"): `.atena/evidence/DECKS-TELA-2026-12-07.md`. Sem push nem publicacao.

## 2026-12-07 · PLAN-DOTA86-070 r4 Carreira até o TI

Lotes 1 e 2 implementados e commitados localmente: `.atena/evidence/CARREIRA-070-ESTRUTURA.md`; plano em `.atena/vault/drafts/PLAN-DOTA86-070-progressao-adversarios-r4.md`. API 690 OK.

- Playtest do dono **aprovado** (2026-12-07). Commits locais `59e1153`, `df7a624`, `3191fc4` (sem push). Calibração adiada pelo dono; falta publicar.
- A conta DefesaAna teve o avanço alterado no banco de teste local; o estado anterior está só na evidência abaixo.
- `tools/import_career_phases.py` ficou desatualizado; não rodar.
- Correção ao bloco de 2026-12-06: os lotes B-010 a B-014 estão commitados em `73449e3` (sem push).

## 2026-12-07 · publicado no dev `3191fc42278c`

Publicado pelo dono, com a Carreira até o TI, sem o Mural: `evidence/PUBLICACAO-070-3191fc4.md`. Aceito pelo dono nas telas. Sem push; reset de contas só quando o dono pedir.
