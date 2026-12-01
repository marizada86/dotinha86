# DUR-r0 — SPEC-DOTA86-015 DUR0 (motor)

Data: 2026-12-01

## Entregue
- `rules.py`: `RARITY_DURABILITY_RANGE` (Comum 2–4, Rara 3–5, Épica 4–6, Lendária 5–7), `DURABILITY_ROLL_WEIGHTS` (1, 2, 1);
  `RARITY_DURABILITY` agora é o meio da faixa (3/4/5/6, igual ao valor antigo).
- `durability.py`: `roll_max(rarity, rng, floor=None)`, `mid_max(rarity)`; `max_durability` lê a carta.
- `model.py`: `ItemInstance.max_durability` (None → meio da faixa; construtores antigos seguem valendo).
- `catalog.py`: valida máximo dentro da faixa e atual em 0..máximo.
- `snapshot.py`: retrato v2 (`[id, raridade, atual, máximo]`), lê v1.
- `builders.as_common`: limita o máximo ao topo da faixa Comum.
- `export.py` / `manual.py`: publicam `rarity_durability_range`; fixtures `card_stats.json` e `manual_numbers.json` regenerados.

## Critérios
| Critério | Resultado | Teste |
|---|---|---|
| DR1 faixa, pesos 25/50/25 (±2 p.p.), média (±0,05) | ok | `tests/test_durability_roll.py::RollTests` |
| DR2 piso da fusão | ok | `test_dr2_piso_da_fusao` |
| DR3 queima/validação/desgaste pelo máximo da carta | ok | `RulesTests` |
| DR4 retrato v2 ida e volta; v1 lido, mesma partida pela seed | ok | `SnapshotV2Tests` |

## Suítes
- Motor: 136 passed (`pytest tests`).
- API: 142 OK (`docker compose run --rm api python manage.py test game`) — API ainda usa o meio da faixa (DUR1).
- Front: `test:manual`, `test:cards`, `test:sandbox` ok (sandbox ignora o 4º campo do retrato até a DUR2).
