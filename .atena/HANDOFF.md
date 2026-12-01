Atena, vamos continuar o Dota86. Leia este contexto antes de qualquer ação.

## Projeto
- **Dota86**: jogo colecionável de combate do Marizverso, irmão do CS86 (o CS86 simula, o Dota86 compara: "super trunfo" em 3 fases). Fan game com nomes reais de heróis, itens e pros; arte própria. A revisão de propriedade intelectual fica para depois (decisão do dono).
- Pasta: `d:\dev\marizverso\games\dota86` (git local, branch `main`, **sem remote**).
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

## Estado (2026-12-01; veja `git log` para o último commit)
- **Motor** (`engine/dota86`, Python puro): fases early/mid/late, barra de push com high ground, farm, três lojas (inicial, fim do early, late), ordem de build estrita, **sem receitas** (compra o item final com o ouro), raridade com potencial, variação ±10% por duelo com seed. Regras só em `rules.py`; economia só em `economy.py` (inclui a tabela `DAILY_LIMITS` gratuito × VIP e o produto `dota86_vip`).
- **Catálogo beta** (`data/seed/`, fonte de verdade): 60 heróis, 60 itens completos + 16 iniciais, 60 pros, 12 times (9 campeões históricos do TI + Team Spirit, Team Yandex e Aurora atuais). Gerado por `tools/catalog_beta.py` a partir de `tools/opendota_import.py` (dados brutos em `data/raw/`, fora do git).
- **Circuito PvE** (`engine/dota86/pve.py`): 4 circuitos × 5 etapas, bot fixo por etapa calibrado por taxa de vitória (`tools/pve_sim.py --calibrate --apply` → `data/seed/pve_bots.json`); Amador sem desgaste; 1ª vitória e fecho de circuito dão recompensa; ponte Amador → Regional calibrada contra o deck do 3º dia.
- **Economia**: baú com **7 cartas**; Forja grátis 1/dia (VIP 2); VIP com recompensa ×1,5 e limites maiores; 3 dias de VIP de cortesia ao fechar o Amador.
- **Site local** (Docker Compose: PostgreSQL 17 + Django `api/` + React/Vite `web/`): coleção, lojas, Forja, decks com "Preencher com a coleção" (pelo motor), circuito PvE com replay, página "VIP e Marizetes". Login com a conta Marizverso (OIDC) e compra do VIP com Marizetes implementados do lado do Dota86, **desligados por padrão** (`.env.central`, ver `.env.central.example`); login de desenvolvimento só com DEBUG.
- **Critérios**: A1–A8, F1–F6, E1 (combate); E2–E5 (economia; E3 = VIP 1,50–1,56×; E5 revisto); P1–P4 (circuito). Todos passam.
- **Início e baús (PLAN-DOTA86-012, 2026-12-01)**: conta nova nasce **sem cartas** e abre na Loja o **pacote inicial de 5 baús** (35 cartas, 19 garantidas). **Baús temáticos** (Pros, Heróis, Itens, Posição): 5 cartas, **80 Pontos**, chances normais, mesmo limite diário. Bots do PvE recalibrados para o novo início (PVE-r5). Migração `0008`.
- **Guia (G2–G3, 2026-12-01)**: `/api/guide` (migração `0009`), página `#/guia`, convite no 1º acesso e "Próximo passo do guia" no Início; 13 tarefas em 3 capítulos (colecionável → Missão 1: primeiro combate → manter e evoluir). Evidência GUIDE-r2.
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

## Para o dono (não trava nada; anotado na noite de 2026-12-01)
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
- **`docker compose build` falha com "failed to execute bake"**: gere a imagem com `docker build -t dota86-api api`.
- No Bash, heredocs com aspas simples ou crases dentro quebram: grave scripts no scratchpad com a ferramenta Write e rode com `python -I`.
- O console do Windows é cp1252: em scripts que imprimem nomes de pros, use `sys.stdout.reconfigure(encoding="utf-8", errors="replace")`.
- OpenDota limita chamadas (HTTP 429): o importador já espera e tenta de novo.
- Calibrações longas (`pve_sim.py --calibrate`, `economy_sim.py` com 100 jogadores) levam minutos: rode em segundo plano.
- Antes de reescrever dados, copie `data/seed/` para o scratchpad.
- `ui_checks` e scripts Playwright: use `tools/ui_checks.py` `login`/`goto` (o `goto` já espera a tela pronta).
- Build de checagem no container: `MSYS_NO_PATHCONV=1 docker compose exec -T web npx vite build --outDir /tmp/b` (sem a
  variável, o Git Bash troca `/tmp` por um caminho do Windows e cria uma pasta `web/C:` no projeto).
