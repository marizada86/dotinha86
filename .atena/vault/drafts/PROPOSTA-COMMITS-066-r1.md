# Proposta de commits — Elenco (PLAN-DOTA86-066)

2026-12-07. **EXECUTADA** com aprovação do dono ("Sim, aprovo os dois" e, após a base mudar, "Sim, commitar"). Commit de código: `7d5ab11`; os documentos vão no commit seguinte. Sem push nem publicação.

Base: `828d3f7`. A pasta tem, ao mesmo tempo, trabalho não commitado da Defesa reservada (PLAN-067) e agendador do item quebrado, e da Comunidade (PLAN-068). Esses ficam fora.

## Commit 1 — `feat(dota86): aba Elenco, carta clicavel e Comum sem nivel (PLAN-066)`

Arquivos inteiros:

- `engine/dota86/economy.py`
- `api/game/test_roster.py`, `api/game/test_career.py`, `api/game/test_perks.py`
- `web/scripts/check_guide.mjs`, `web/scripts/check_workshop.mjs`
- `web/src/`: `MatchConsole.jsx`, `MatchOutcome.jsx`, `SponsorshipPanel.jsx`, `sponsorship.css`, `achievementsPlan.js`, `guide/Manual.jsx`, `guide/anchors.js`, `guide/tasks.js`
- `web/src/pages/`: `Collection.jsx`, `CombatShop.jsx`, `Dashboard.jsx`, `EvolveDialog.jsx`, `Roster.jsx`, `roster.css`, `roster.js`
- `web/src/pages/workshop/`: `Fusion.jsx`, `Training.jsx`, `plan.js`, `XpLoss.jsx`, `fusionXp.js`, `useRun.js`

Só os trechos do Elenco (o resto fica na pasta):

| Arquivo | Entra | Fica fora |
|---|---|---|
| `api/game/services.py` | XP na fusão, Comum sem treino nem XP (6 trechos) | Defesa reservada (5) |
| `web/src/main.jsx` | rota e menu Elenco, atalho do Patrocínio (3) | Comunidade (8) |
| `web/src/guide/manual.js` | textos de treino, nível e Patrocínio (7) | seção Comunidade (2) |
| `data/patch_notes.json` | nota `2026-12-07.3` | nota `2026-12-07.4` |

## Commit 2 — `docs(atena): plano, evidencias e proposta de commits do Elenco (PLAN-066)`

- `.atena/vault/drafts/PLAN-DOTA86-066-elenco-r1.md`
- `.atena/vault/drafts/PROPOSTA-COMMITS-066-r1.md`
- `.atena/evidence/ELENCO-066-B001.md`, `B002`, `B003`, `B005`, `B006`

## Fica fora dos dois

- `.atena/HANDOFF.md`: as mudanças pendentes são da PLAN-067. O estado do Elenco precisa ser registrado ali depois, sem levar o bloco da outra frente.
- Defesa reservada e item quebrado: `diamond_pvp.py`, `pvp.py`, `views.py`, `tests.py`, `test_abandon_paths.py`, `test_broken_job.py`, `test_defense_reserved.py`, `broken_expire.py`, `QUEBRADO-063-A.md`, `DEFESA-067-A.md`, PLAN-067, `janitor` no `docker-compose.prod.yml`.
- Comunidade: `community*`, `Community*.jsx`, `PollCard.jsx`, `models.py`, `urls.py`, `settings.py`, `account_delete.py`, `manual_views.py`, `patch_notes.py`, migração `0057`, `requirements.txt`, `DEPLOY.md`, compose, `package.json`, `check_manual.mjs`, `check_community.mjs`, `Notices.jsx`, `api.js`, `navMarks.jsx`, PLAN-068, `.atena/state/conversations/…comunidade…`.
- `art/prompts/ITEM-BASE.md`, `PRO-BASE.md`, `PRO-LISTA.md`: não são do Elenco.

## Verificação da árvore "HEAD + só o Elenco"

Montada com índice temporário (o índice real não mudou) e testada numa cópia fora do repositório.

- Motor: 268 testes passam.
- Web: `test:{workshop,guide,manual,collection,achievements,account,cards,battle,report,clock,unseen,weekly}` passam; build compila.
- API: 637 testes, OK (1 pulado). A primeira rodada teve 2 falhas por erro na montagem da cópia (trechos aplicados no lugar errado), corrigido antes desta rodada.

## Cuidados ao commitar

- As outras frentes continuam editando a pasta: remontar o índice e conferir o diff na hora do commit.
- Os dois commits são locais.

## Execução

- Antes do commit, outra sessão commitou a Comunidade (`598b8f5`, `c490ca6`): a base passou de `828d3f7` para `c490ca6`, e a seleção foi remontada (a nota `2026-12-07.4` já estava no `HEAD`).
- Suíte da API sobre a combinação nova: 650 testes, OK (1 pulado). Web: as checagens acima mais `test:community`, e o build, passam. Os testes do motor não foram repetidos (o motor não mudou).
- O índice real já tinha os 31 arquivos preparados quando fui commitar, não por um passo meu registrado; conferi que o conteúdo era idêntico ao testado antes do commit.
- Edições da Defesa reservada (Lote B1) em `manual.js` e `Collection.jsx`, feitas depois do teste, ficaram fora.
