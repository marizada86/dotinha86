# PLAN-DOTA86-065, B-001 — relógio do jogo no servidor (2026-12-07)

Aprovação: "Aprovo, por lote". Papéis: Atena e Indiano, no mesmo assistente; sem revisão independente.

## Entregue

- `api/game/clock.py` (novo): só leitura, sem migração.
- `api/game/views.py`: import e o campo `clock` no `me` (duas linhas; o arquivo tem outras mudanças de outro trabalho).
- `api/game/test_clock.py` (novo): 11 testes.

## Contrato de `me.clock`

- `now`, `day_start`, `day_end`: instantes ISO em hora de Brasília.
- `marks`: `[{at, items}]` em ordem, de hoje 00h até a meia-noite seguinte. `items`: `daily`, `singles`, `wheel`, `sponsorship`.
- `later`: `[{at, items}]` em ordem. `items`: `wheel_pool`, `mission_week`, `mission_cycle`, `mission_month`.
- Fora: Roleta desligada (giros e pool); giros com o pacote inicial fechado; Patrocínio desligado ou playtester; missões antes da
  data de início; prêmio mensal que não fecha antes do ciclo.

## Verificação (PostgreSQL, `DOTA86_FOUNDER_ON=` vazio, `POSTGRES_DB=dota86_clock`)

- `game.test_clock game.test_sponsorship game.test_wheel`: 60 testes OK.
- `game` inteiro: 630 testes OK, 1 pulado. A árvore incluía o trabalho não commitado de outras sessões.
- Os próximos horários foram comparados com as regras reais (pacotes avulsos, Roleta, Patrocínio, meia-noite).
- Banco de teste separado porque havia outra execução usando `test_dota86`.

## Falta

B-002 (barra no Início, releitura na virada, Manual, nota de patch, navegador). Sem commit e sem publicação.
