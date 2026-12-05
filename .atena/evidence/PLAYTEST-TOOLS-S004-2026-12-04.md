---
id: PLAYTEST-TOOLS-S004-2026-12-04
spec: SPEC-DOTA86-057 (S-004: verification)
date: 2026-12-04
state: DRAFT evidence for verification
---

# S-004 — verificação e reconciliação

## Checks concluídos

- `python -m compileall`/`compile()` nos módulos alterados: sintaxe válida.
- `docker compose exec api python manage.py test game.test_playtest_tools`: 4 testes passaram; system check sem problemas.
- Suíte combinada com `game.test_playtest_batch`: 8 passaram; 1 falhou na criação de fixture anterior ao teste, porque `Card.card_id` excedeu `varchar(64)`. Catálogo/carreira possuem alterações locais pré-existentes e foram preservados.
- `manage.py check` e `makemigrations --check --dry-run`: passaram; nenhuma migração extra detectada.
- Migração local `0043_playtest_reset_generation` aplicada com sucesso.
- `npm run build`: passou; apenas aviso existente de chunk principal acima de 500 kB.
- `npm run test:sandbox`: passou.
- `git diff --check` nos arquivos rastreados do escopo: passou.

## UI em navegador

- O build e o teste automatizado de sandbox passaram.
- A confirmação autenticada do diálogo de reset e os viewports 360/1440 não puderam ser concluídos: durante as tentativas, o proxy Vite recebeu `ECONNREFUSED` de `api:8000`, e o login mostrou “Algo deu errado do nosso lado”. O contêiner da API apareceu em reinício; após reiniciar apenas o serviço local, o endpoint continuou recusando conexão e o acesso ao Docker tornou-se indisponível. Portanto, não há evidência de falha nos novos controles, mas a verificação visual responsiva continua pendente por indisponibilidade do serviço local.
- As contas temporárias `codexpt057visual` (jogador 416 e, depois, 417) foram conferidas com `delete_account` e apagadas. Nenhum reset foi executado na conta preexistente `e2e159567`.
- O script e as capturas temporárias da tentativa foram removidos.

## Follow-up local browser attempt

- After restarting only the local API container, `/api/auth/mode` returned HTTP 200 and the disposable Playtester login succeeded. The `/#/playtest` route opened, but the page stayed on `Carregando...` and never exposed the Ferramentas tab; no browser JavaScript errors were recorded. The responsive/reset confirmation check remains unverified.
- Disposable account `codexpt057visual` was also created as player 418 for this attempt, previewed with `delete_account`, then deleted. A final preview confirmed no matching account remains. No reset was executed against `e2e159567`.
- Docker services were reported Up after the API restart. No remote environment or deployment was touched.
- At the user's request, a dedicated local dev login `playtester_demo` was created with `dev_playtester` and authenticated successfully; the UI showed the Playtester banner and menu entry. This account is intentionally retained for the user. The playtest route still remains on `Carregando...`, so the reset/balance controls and responsive layout are not yet visually confirmed.
- User preference recorded for this UI refinement: separate Pontos and Fragmentos into six immediate quick actions (`+50`, `+100`, `+500`, `-50`, `-100`, `-500`). The shared reason field is mandatory; balance updates only on a valid click and is refreshed from the API afterward.
- User approved this button design on 2026-12-04. The per-plan implementation authorization remains in force; this approval records the specific UI decision.
- After this refinement, `npm run build` passed (with the existing large-chunk warning), `npm run test:sandbox` passed, and `git diff --check` passed. The daily-limits button was also corrected to call `reset_day`, keeping it separate from the account reset action.

## Estado

S-004 permanece aberto até uma execução autenticada da checagem visual em serviço estável. Implementação, testes de API, build, migração e verificações locais acima estão concluídos. Nenhuma alteração remota ou implantação foi feita.
