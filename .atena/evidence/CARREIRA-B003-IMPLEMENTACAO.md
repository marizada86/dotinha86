# Carreira — implementação B-003

Data: 2026-12-04. Estado: **DRAFT de evidência operacional**. Escopo autorizado pelo usuário: Pro Net com quatro fases, dez desafios por fase; Circuito Amador com cartas de time; trilhas regionais alternáveis; progresso/migração; recompensas de primeira conclusão. Calibração não autorizada neste lote.

## Implementado

- `engine/dota86/pve.py`: geradores determinísticos do Pro Net (40 desafios), com cinco jogadores de cinco times diferentes; fases sem itens, com itens, heróis em função e pros em posição. Bot regional monta jogador/herói com roster posicional do snapshot e carta de time.
- `data/seed/career_manifest.json`: conteúdo das quatro fases e seis trilhas. As trilhas têm 22 equipes com roster válido: WEU 3, EEU 3, CN 3, SEA 1, SA 11 e NA 1. O snapshot de LGD na trilha SA usa o roster da qualificatória, sem trocar o snapshot main event usado pelos bots legados.
- Circuito Amador legado: os cinco bots agora incluem carta de time; os cinco valores de seed foram mantidos. `pve_bots.json` atualiza somente a chave de especificação e identifica poder/taxa armazenados como históricos, sem recalibração.
- `Player.career_progress` e migração 0042: estado JSON aditivo. A migration marca contas existentes como legadas uma vez, dispensa o prólogo, mantém `pve_cleared` intacto e abre trilhas com cursor regional zero; `ensure_player` inicia contas novas no Pro Net e tem fallback idempotente para dados importados sem estado.
- API/serviços: resposta da carreira, seleção/troca, cursores independentes, repetição, clear único, recompensa de carta de roster elegível por competição e bloqueio de compra até vencer o primeiro adversário que usa o pro. Partidas ficam registradas como modo `career`; histórico PvE aceita os modos `pve` e `career`.
- Interface atual de Carreira e painel inicial: exibem as fases, trilhas, progresso local, carta de time e carta de competição. Conquistas de primeira vitória/Arena, guia e Roleta reconhecem a carreira; o cursor legado permanece separado.

## Verificações realizadas

- `tools/validate_career_manifest.py`: passou; validou 40 lineups Pro Net, 22 lineups regionais, cinco bots Amadores com carta de time, posições/IDs, itens e distribuição por fase (67 bots no total).
- `python -m py_compile`: passou nos módulos Python e na migração alterados.
- Ambiente local preparado sem instalar ferramentas globalmente: `api/.venv` com as versões de `api/requirements.txt` e `web/node_modules` reconciliado a partir de `web/package.json`/`web/package-lock.json`. O npm alertou que o script opcional do esbuild não foi aprovado/rodado, mas o build funcionou. `web/package-lock.json` não teve diff.
- `node --check web/src/guide/manual.js`, leitura do manifesto JSON, `git diff --check` e `npm run build`: passaram. O build emitiu apenas o aviso de chunk JavaScript acima de 500 kB.
- `manage.py check`: passou no ambiente local com variáveis temporárias e novamente dentro da API no Compose. `makemigrations --check --dry-run`: sem mudanças de modelo pendentes; fora do Compose, a checagem de histórico avisou que o host padrão `db` não resolve.
- Compose local: `db`, `api` e `web` estão ativos; PostgreSQL está healthy. A reinicialização da API aplicou as migrations pendentes 0039–0042; `showmigrations` confirmou todas marcadas como aplicadas. As migrations 0039–0041 pertencem às mudanças aprovadas de troca/leilão/chat no plano local PLAN-DOTA86-054; 0042 é a migração aprovada deste lote.
- A interface serviu o HTML do Vite dentro da rede Docker e a rota de login da API respondeu. O teste autenticado de `/api/pve/circuits` retorna 200 e lista Pro Net → Amador → seis trilhas; sem sessão, a rota retorna 401. Ainda falta exercitar partidas e rewards pela API. A publicação local é `http://localhost:5173` (interface), `http://localhost:8000` (API) e `localhost:5433` (PostgreSQL).
- `game.test_career`: quatro testes passaram em banco temporário isolado. Cobrem ordem Pro Net → Amador → trilhas pela API autenticada; cartas de time nos cinco bots amadores; bloqueio antes do Pro Net; cursor separado; troca WEU/EEU sem perda; migração idempotente para cursores antigos 0/parcial/total.
- `manage.py check`, `makemigrations --check --dry-run`, manifesto e sintaxe Python passaram após a integração do Amador. A interface e a API seguem ativas no Compose; não foi removido/recriado o volume `dbdata`.
- Suíte geral: 467 testes, **33 erros, 2 falhas e 1 ignorado**. Entre os erros reproduzidos, cartas com `card_id` maior que o limite de 64 caracteres do campo PostgreSQL falharam ao abrir baús. A auditoria de `pros.json` encontrou 35 IDs acima de 64, com máximo de 93 caracteres; 35/355 IDs não cabem no campo atual. As duas falhas foram em expectativas do pacote Fundador com a flag de desenvolvimento ativa no ambiente.
- Resolver o limite dos IDs exige ampliar `Card.card_id` e criar migration aditiva; isso ainda aguarda aprovação explícita. Também faltam validação autenticada da API/UI e a repetição de clears/recompensas com IDs de tamanho suportado. Não foi feita calibração.
- Não houve calibração de poder, win rate, economia, raridades ou seeds.

## Limites ainda visíveis após a validação

- B-003 só usa os 35 times recomendados; 22 têm associação verificada e entram nas trilhas. SEA e NA têm um time cada; a trilha europeia usa seis convites regionais classificados pela cobertura de 2026. Times do qualifier europeu unificado sem sub-região sustentada, convites `WORLD` e demais equipes do catálogo não foram atribuídos artificialmente.
- As migrations 0042 (progresso da carreira) e 0044 (`Card.card_id` até 128 caracteres) estão aplicadas. Cobertura de sessão/API, clears/recompensas, IDs longos e cursores legados consta dos testes focados descritos acima.
- WEU/EEU continuam sem calibração comparativa; o estado de progressão é funcional, mas a dificuldade efetiva e o gap entre regiões não foram medidos.
- As conquistas legadas de Regional/Tier 1/TI continuam refletindo o cursor antigo para preservar o histórico; primeira vitória, liberação do Amador/Ranked e funcionalidades diárias já reconhecem a carreira nova. O mapeamento futuro dessas três conquistas exige decisão quando a população anual completa estiver pronta.
- `career_manifest.json` cobre o conjunto inicial aprovado, não todas as competições de 2026. Pesquisa para ampliar equipes/eventos e cobrir a duração desejada em SEA/NA continua fora do B-003.

## Adendo de validação — 2026-12-04

- O usuário aprovou a ampliação do campo `Card.card_id` para 128 caracteres e sua migration local. A migration **0044** foi criada após a migration 0043 concorrente (Playtester reset-generation), preservada sem alteração; `showmigrations` confirmou 0042, 0043 e 0044 aplicadas. IDs de roster de até 93 caracteres agora cabem no campo.
- A API foi reiniciada; `manage.py check` passou; `makemigrations --check --dry-run` retornou `No changes detected`. Compose reportou API e Web ativos e PostgreSQL healthy.
- `game.test_career`: **8 testes passaram**, incluindo persistência de ID longo, primeiro clear com carta no Pro Net e no Amador, repetição sem duplicar carta, roteamento de novos usuários, cursor legado e troca de trilha.
- Após corrigir o roteamento, os 16 casos que haviam falhado por desvio indevido do PVE legado passaram junto dos testes de carreira em execução focada anterior (**25 testes OK**). A primeira tentativa da suíte geral em um único processo terminou com código 137, sem relatório. A execução posterior segmentada cobriu os 42 módulos: **479 testes aprovados, 1 ignorado, nenhum erro ou falha**.
- `tools/validate_career_manifest.py`, `py_compile` dos módulos/migration tocados e `git diff --check` passaram. O validador reportou 40 desafios Pro Net, 4 fases, 6 trilhas, 22 rosters regionais e 67 bots; calibração não executada.
- Uma execução geral anterior à correção de roteamento havia registrado 476 testes, 16 erros relacionados à rota legada e 1 teste ignorado; os 16 casos foram cobertos pela execução focada posterior. Esse resultado histórico não substitui a suíte completa após correção.
- Não há nova execução geral pendente para S-005d. Não executar reset de contas nem calibração neste lote.
- Continuação em lotes isolados por módulos: **479 testes executados, todos aprovados, 1 ignorado**. Grupos: 147/147, 159/159 (1 ignorado) e 173/173. Os 42 módulos de teste em `api/game` foram cobertos, incluindo `game.tests`; nenhum erro ou falha.
- Resultado operacional: S-005d validado e B-003 concluído tecnicamente dentro do escopo aprovado. Nenhuma calibração foi feita; playtest subjetivo permanece fora deste lote. O reset futuro das contas não foi executado.
