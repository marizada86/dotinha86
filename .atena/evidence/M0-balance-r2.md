# M0 — Relatório de balanceamento r2

Data: 2026-11-30 · partidas: 20000 · seed: 86
Gerado por `python -B tools/simulate.py`. Times aleatórios, salvo onde indicado.

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| A1 | max win rate por tática | 0.5289 | <= 0.60 | PASS |
| A2 | max win rate por herói / time | [0.5769, 0.5138] | <= 0.60 | PASS |
| A3 | trono antes do late | 0.2972 | 0.20–0.35 | PASS |
| A4 | carry late vence a luta late (pos1 late × early) | 0.7813 | > 0.65 | PASS |
| A5 | violações item fora do atributo | 0 | 0 | PASS |
| A6 | partidas até 1º item zerar (com critério / aleatório) | [4, 4, 3] | 3–5 | PASS |
| A7 | critério × aleatório | 1.0 | >= 0.75 | PASS |
| A8 | partidas com log completo | 1.0 | 1.0 | PASS |
| I1 | times com critério, tática aleatória: max / min | [0.593, 0.4128] | 0.40–0.60 | ok |
| I2 | times com critério, tática assinatura: max / min | [0.7609, 0.2447] | 0.40–0.60 | ATENÇÃO |

## Times com critério entre si (informativo)

| Time | Tática aleatória (I1) | Tática assinatura (I2) |
|---|---|---|
| liquid_ti13 | 53.2% | 76.1% |
| liquid_ti7 | 47.3% | 46.5% |
| navi_ti1 | 41.3% | 62.3% |
| og_ti8 | 50.4% | 53.5% |
| spirit_ti10 | 48.8% | 24.5% |
| tundra_ti11 | 59.3% | 35.2% |

## Táticas

| Tática | Win rate |
|---|---|
| balanced | 52.0% |
| early_push | 48.3% |
| farm_late | 46.9% |
| gank_mid | 52.9% |

## Times

| Time | Win rate |
|---|---|
| liquid_ti13 | 50.7% |
| liquid_ti7 | 48.6% |
| navi_ti1 | 51.4% |
| og_ti8 | 49.4% |
| spirit_ti10 | 51.2% |
| tundra_ti11 | 48.6% |

## Heróis (5 maiores e 5 menores)

| Herói | Win rate |
|---|---|
| storm_spirit | 57.7% |
| mirana | 56.6% |
| dazzle | 56.6% |
| dark_seer | 55.9% |
| clockwerk | 55.0% |
| lion | 46.9% |
| earth_spirit | 46.9% |
| lich | 46.8% |
| witch_doctor | 46.1% |
| jakiro | 45.5% |

## Como terminam as partidas

- Motivo: {'bar': 12187, 'throne': 7813}
- Fase final: {'late': 14056, 'early': 1216, 'mid': 4728}
