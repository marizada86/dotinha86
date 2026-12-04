# PLAN-MZ-ADMIN-PAINEL-20261203 · B-002 (dois números no painel), 2026-12-03

Aprovação do dono no chat: "Autorizo os dois" (commit local do B-001 e liberação do B-002 com migração).
Commit do B-002, push, pacote e janela **não** aprovados.

## B-001: commit local
`490db1d6` na branch nova `release/rc6i` (sobre `eee55b48`); a `rc6h` fica igual à produção. Sem push.

## B-002 feito (sem commit)
- Jogo: `DailyActivity.last_action_at` (migração `0036`), `players_24h` no `metrics/v1`, `test_players_24h.py`,
  chave nova em `test_metrics_contract.py`.
- Central (`rc6i`): dois cartões em `/conta/metricas` (`metrics-view.mjs`, `metrics-lab.mjs`, `site.mjs`).
- Catálogo do contrato: linha `players_24h` (no repositório do site, árvore `main` já sem commit).

## Verificação
- Jogo: 76 testes de métricas e atividade OK (1 pulado); `makemigrations --check` sem diferença. Suíte inteira não rodada.
- Central: `verify-metrics` OK; 16 verificadores passam; `verify-entrypoint` e `verify-oidc-web` falham como antes; build OK.
- Não conferido: tela no navegador; consulta contra o dota86-dev.

## Limites
O número sai incompleto nas primeiras 24 h depois de publicar o jogo. Antes disso o cartão mostra "sem medição".
