# M0 — Relatório de balanceamento r1

Data: 2026-11-30 · partidas: 20000 · seed: 86
Gerado por `python -B tools/simulate.py`. Times aleatórios, salvo onde indicado.

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| A1 | max win rate por tática | 0.5101 | <= 0.60 | PASS |
| A2 | max win rate por herói / time | [0.5723, 0.5092] | <= 0.60 | PASS |
| A3 | trono antes do late | 0.3244 | 0.20–0.35 | PASS |
| A4 | carry late vence a luta late (pos1 late × early) | 0.7715 | > 0.65 | PASS |
| A5 | violações item fora do atributo | 0 | 0 | PASS |
| A6 | partidas até 1º item zerar (com critério / aleatório) | [4, 4, 3] | 3–5 | PASS |
| A7 | critério × aleatório | 1.0 | >= 0.75 | PASS |
| A8 | partidas com log completo | 1.0 | 1.0 | PASS |
| I1 | max win rate entre times com critério (informativo) | 0.6677 | <= 0.60 | ATENÇÃO |

## Times com critério entre si (informativo)

| Time | Win rate |
|---|---|
| liquid_ti13 | 43.3% |
| liquid_ti7 | 39.7% |
| navi_ti1 | 52.3% |
| og_ti8 | 66.8% |
| spirit_ti10 | 40.9% |
| tundra_ti11 | 57.5% |

## Táticas

| Tática | Win rate |
|---|---|
| balanced | 50.7% |
| early_push | 51.0% |
| farm_late | 48.0% |
| gank_mid | 50.3% |

## Times

| Time | Win rate |
|---|---|
| liquid_ti13 | 49.7% |
| liquid_ti7 | 48.4% |
| navi_ti1 | 50.7% |
| og_ti8 | 50.9% |
| spirit_ti10 | 50.5% |
| tundra_ti11 | 49.8% |

## Heróis (5 maiores e 5 menores)

| Herói | Win rate |
|---|---|
| templar_assassin | 57.2% |
| mars | 57.1% |
| puck | 56.7% |
| juggernaut | 56.5% |
| faceless_void | 56.5% |
| invoker | 45.4% |
| ancient_apparition | 44.9% |
| lich | 43.8% |
| medusa | 43.6% |
| ember_spirit | 42.2% |

## Como terminam as partidas

- Motivo: {'throne': 8172, 'bar': 11828}
- Fase final: {'late': 13512, 'early': 1546, 'mid': 4942}
