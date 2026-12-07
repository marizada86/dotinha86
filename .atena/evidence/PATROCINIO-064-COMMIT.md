# PATROCINIO-064 — Lista de arquivos para o commit

Levantada em 2026-12-07 por `git status` e `git diff`. **Nada foi commitado nem staged.** Commit exige autorização explícita (`add.yaml`).

## A. Arquivos novos, só do Patrocínio (podem entrar inteiros)

| Arquivo | O que é |
|---|---|
| `engine/dota86/sponsorship.py` | motor puro (B-001) |
| `tests/test_sponsorship.py` | 28 testes do motor |
| `api/game/sponsorship.py` | regras e resgate (B-002) |
| `api/game/sponsorship_views.py` | rotas `GET /api/sponsorship` e `POST /api/sponsorship/claim` |
| `api/game/test_sponsorship.py` | 28 testes da API (inclui Guia e nota de patch do B-005) |
| `api/game/migrations/0054_sponsorship.py` | tabela `SponsorshipState` (ver §D) |
| `web/src/SponsorshipPanel.jsx`, `web/src/sponsorship.js`, `web/src/sponsorship.css` | painel do Início, formatação e estilo (inclui a pílula da barra superior) |
| `.atena/vault/drafts/PLAN-DOTA86-064-patrocinio-r1.md` | plano (rascunho r2; B-001 a B-005) |
| `.atena/evidence/PATROCINIO-064-B001.md` … `-B005.md`, `-COMMIT.md` | evidências |

## B. Arquivos compartilhados com outras frentes (só algumas linhas são do Patrocínio)

Estes já tinham alterações de outras frentes na árvore. Para commitar só o Patrocínio é preciso escolher os trechos (`git add -p`); senão a alteração inteira vai junto.

| Arquivo | Linhas alteradas na árvore (+/-) | O que é do Patrocínio |
|---|---|---|
| `api/game/models.py` | +119 | modelo `SponsorshipState` (antes de `WheelPool`) |
| `api/game/views.py` | +69/-14 | `import sponsorship as SPN` e `"sponsorship": SPN.summary(p)` em `/api/me` |
| `api/game/urls.py` | +14 | import `sponsorship_views as spv` e 2 rotas |
| `api/dota86_api/settings.py` | +12/-1 | `DOTA86_SPONSORSHIP_ON` |
| `docker-compose.yml`, `docker-compose.prod.yml` | +1 cada | `DOTA86_SPONSORSHIP_ON` (dev `:-`, prod `:-0`) |
| `api/game/manual_views.py` | +3 | `sponsorship_on` nos números do Manual |
| `api/game/guide.py` | +20/-6 | tudo é do Patrocínio (B-005: `FEATURE_TASKS`, `CORE_TASK_IDS`, `active_ids`, `hidden`) |
| `api/game/patch_notes.py` | +16/-2 | tudo é do Patrocínio (campo `feature`) |
| `data/patch_notes.json` | +9 | tudo é do Patrocínio (versão `2026-12-07.1`) |
| `api/game/tests.py` | +112/-34 | só 2 linhas: `len(G.CORE_TASK_IDS)` e `len(G.active_ids(p))` |
| `api/game/test_metrics_values.py` | +6/-5 | tudo é do Patrocínio (`CORE_TASK_IDS`) |
| `engine/dota86/manual.py` | +11/-1 | `import sponsorship as SP` e o bloco `"sponsorship"` |
| `tests/fixtures/manual_numbers.json` | +45/-26 | gerada por `tools/manual_fixture.py`; mistura números de outras frentes (regenerar depois de juntar as frentes) |
| `web/src/guide/manual.js` | +47/-16 | filtro `pts`, `SPONSORSHIP_SECTION`, `sectionsFor`, `TASK_SECTION.sponsorship` |
| `web/src/guide/tasks.js` | +16/-1 | tarefa `sponsorship` |
| `web/src/guide/anchors.js` | +1 | marca `inicio.sponsorship` |
| `web/src/pages/GuidePage.jsx` | +3/-2 | filtro por `progress.hidden` |
| `web/scripts/check_manual.mjs` | +6/-3 | `sponsorship_on` e conferência do "Saiba mais" |
| `web/src/main.jsx` | +33/-9 | `import pts` e `sponsorship.css`, pílula da barra superior |
| `web/src/pages/Dashboard.jsx` | +6/-2 | `<SponsorshipPanel/>` depois das Diárias |
| `web/src/pages/Collection.jsx` | +81/-58 | selo `+X/dia` (import `cardRate, pts` e a linha do selo) |

## C. Não é do Patrocínio, mesmo aparecendo nas buscas

`.env.local` (ignorado pelo git, senha de teste local), `api/game/__pycache__`, e todos os demais ` M` e `??` da árvore (Diamantes, Mercado, Missões, Roleta, Duelo, Quebrado…).

## D. Dependência de migrações

`0054_sponsorship` depende da `0053_durability_ranges` (outra frente, ainda não commitada) e a `0055_duel_replay` (outra frente) depende da `0054`. Não dá para commitar a `0054` sozinha: ela precisa ir depois da `0047`–`0053` e antes da `0055`. Recomendação: seguir a `PROPOSTA-COMMITS-r1.md` (opção 1, dois commits por camada: `docs(atena)` e `feat(dota86)`). Como os arquivos compartilhados (§B) misturam frentes e não há `git add -p` neste ambiente, o Patrocínio entra dentro do commit `feat(dota86)`, junto com as migrações `0047`–`0055`; a mensagem deve citar o PLAN-064 e que o interruptor nasce desligado. A proposta ainda trata o Patrocínio como "não é desta conversa": ela precisa ser atualizada para dizer que é aceito (B-001 a B-005).

## E. Conferência antes do commit

- API: `docker compose run --rm -T -e POSTGRES_DB=dota86_sponsor api python manage.py test game.test_sponsorship game.test_patch_notes game.test_manual game.test_metrics_contract game.test_metrics_values game.tests.GuideTests`
- Motor: `PYTHONPATH=engine python -B -m pytest tests/test_sponsorship.py tests/test_manual.py`
- Front: `npm run test:manual`, `test:guide`, `test:collection`, `build` em `web/`.
- Falhas herdadas, não do Patrocínio: PveGateTests, test_repair, ForgeTests burn (HANDOFF).
