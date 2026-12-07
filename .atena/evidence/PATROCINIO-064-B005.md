# PATROCINIO-064-B005 — Tarefa do Guia, nota de patch e interruptor

PLAN-DOTA86-064 r2, lote B-005, liberado pelo dono em 2026-12-07. **Local, sem commit, sem publicação; o interruptor segue desligado por padrão.**

## Entrega

- **Guia, filtro por recurso** (`api/game/guide.py`): `FEATURE_TASKS` (hoje só `sponsorship`: recurso ligado e conta que não é playtester). `/api/guide` ganhou `hidden`;
  contagem (`count`), capítulos e "próxima tarefa" só consideram as tarefas ativas. `TASK_IDS` segue com todas (validação do `seen`, paridade com o front).
- **Tarefa "Resgatar o Patrocínio"** (capítulo Rotina, 3 passos, feita quando existe um resgate no `Ledger`): `web/src/guide/tasks.js`, marca `inicio.sponsorship` no catálogo
  (`anchors.js`), "Saiba mais" → Manual `patrocinio` (`TASK_SECTION`). `GuidePage.jsx` esconde as tarefas de `hidden`.
- **Métricas**: `guide_done` continua com as 17 tarefas (`CORE_TASK_IDS`); o contrato `metrics/v1` não mudou. As linhas do Patrocínio seguem DEFERRED (plano §6).
- **Nota de patch** (`data/patch_notes.json`, versão `2026-12-07.1`, campo opcional `feature: "sponsorship"`): `api/game/patch_notes.py` só entrega o patch com o recurso ligado.
  Com ele desligado a nota não aparece e o "último patch" continua o anterior.
- `check_manual.mjs`: o "Saiba mais" confere também as seções de recurso ligado.

## Verificação

- API (`POSTGRES_DB=dota86_sponsor`): `game.test_sponsorship game.test_patch_notes game.test_metrics_contract game.test_metrics_values game.tests.GuideTests game.tests.PlaytesterCasualTests` = 78 OK (1 ignorado já existente).
  Testes novos (6): desligado esconde tarefa e mantém a contagem, ligado mostra e conclui ao resgatar, playtester não vê, métricas sem a tarefa nova, nota de patch oculta/visível.
  Ajustados: três testes que comparavam com `TASK_IDS` (agora `CORE_TASK_IDS` ou `active_ids`).
- Front: `test:guide` (88 marcas, 18 tarefas, 79 passos), `test:manual` (18 "Saiba mais"), `vite build` OK.
- Navegador, interruptor ligado, `atena_patro`: Guia mostra "2/18 feitas" e a tarefa no capítulo Rotina; "Mostrar como" abre o balão no painel do Início; o Início mostra a nota "Patrocínio".
  Desligado: só pelos testes da API (não reiniciei o ambiente com o interruptor off).

## Fica para a publicação (autorização própria)

- Ligar `DOTA86_SPONSORSHIP_ON` no dev, commit (migração `0054` junto com a `0055_duel_replay` da outra frente) e publicação.
- A nota de patch pode ser editada pelo dono antes de ligar (texto em `data/patch_notes.json`).
