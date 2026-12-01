# DUR-r1 — SPEC-DOTA86-015 DUR1 (API)

Data: 2026-12-01

## Entregue
- `Card.durability_max` + migração `0015_card_durability_max` (backfill pelo valor antigo da raridade, copiado na
  migração para não depender de `rules.py`).
- `services._new_card`: item sorteia o máximo (baú, pacote inicial, avulsa); Forja fica no meio da faixa (Q4).
  O kit inicial só dá Pontos/Fragmentos, então não há carta de kit a fixar.
- `fuse`: sorteio na raridade nova com piso = maior máximo das duas; extrato `fuse` grava `durability_floor` e
  `durability_max`.
- `burn`, `_repair_cost`, `repair`, `auto_repair_quote`, `auto_repair`: teto = máximo da carta.
- `_lineup`, `autofill_deck`, `guide`, `dev_worn_account`: passam o máximo ao motor (`pve.autofill` aceita o 5º campo).
- `card_json`: `durability_max` da carta e `durability_range` da raridade (para a DUR2). Admin mostra o máximo.

## Critérios
| Critério | Resultado | Onde |
|---|---|---|
| DR5 cartas antigas = valor antigo | ok no banco de dev: 1 493 comuns = 3, 303 raras = 4, 92 épicas = 5, 14 lendárias = 6; 0 itens sem máximo | `migrate` + consulta |
| DR6 baú sorteia na faixa; Forja no meio; fusão ≥ piso | ok | `DurabilityRollTests`, `test_forge…` |
| DR7 reparo/queima pelo máximo da carta | ok | `test_dr7_…`, `test_repair`, `test_burn…` |

## Suítes
- Motor: 136 passed. API: 146 OK (`manage.py test game --noinput`). Front: `test:sandbox`, `test:cards` ok.
- `makemigrations --check`: sem mudanças pendentes.
