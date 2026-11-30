# M0 — Relatório de balanceamento r3

Data: 2026-11-30 · partidas: 20000 · seed: 86
Gerado por `python -B tools/simulate.py`. Times aleatórios, salvo onde indicado.

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| A1 | max win rate por tática | 0.5555 | <= 0.60 | PASS |
| A2 | max win rate por herói / time | [0.5791, 0.519] | <= 0.60 | PASS |
| A3 | trono antes do late | 0.2155 | 0.20–0.35 | PASS |
| A4 | carry late vence a luta late (pos1 late × early) | 0.8 | > 0.65 | PASS |
| A5 | violações item fora do atributo (por ouro) | 0 | 0 | PASS |
| A6 | partidas até 1º item zerar (times com critério, cartas comuns) | [3, 5] | 3–5 | PASS |
| A7 | critério × aleatório | 0.9996 | >= 0.75 | PASS |
| A8 | partidas com log completo | 1.0 | 1.0 | PASS |
| F1 | itens comprados até o late, por posição | {1: 5.03, 2: 3.63, 3: 3.38, 4: 2.11, 5: 1.07} | 1: 3–5 · 2: 3–4 · 3: 2–3 · 4: 2 · 5: 1–2 | PASS |
| F2 | melhor − pior ordem da mesma build (pontos) | 30.6 | 5–20 | FALHA |
| F3 | quem lidera a barra no fim do early vence | 0.5856 | 0.55–0.70 | PASS |
| F6 | linhas de loja / esperadas | 1.0 | 1.0 | PASS |
| I1 | times com critério, tática aleatória: max / min | [0.648, 0.4253] | 0.40–0.60 | ATENÇÃO |
| I2 | times com critério, tática assinatura: max / min | [0.6719, 0.2266] | 0.40–0.60 | ATENÇÃO |

## Ordem de build (F2)

| Ordem | Win rate contra time com critério |
|---|---|
| asc | 49.6% |
| desc | 19.0% |
| shuffle | 32.9% |

## Times com critério entre si (informativo)

| Time | Tática aleatória (I1) | Tática assinatura (I2) |
|---|---|---|
| liquid_ti13 | 51.8% | 67.2% |
| liquid_ti7 | 47.4% | 22.7% |
| navi_ti1 | 45.9% | 60.2% |
| og_ti8 | 48.4% | 66.2% |
| spirit_ti10 | 42.5% | 28.8% |
| tundra_ti11 | 64.8% | 54.5% |

## Táticas

| Tática | Win rate |
|---|---|
| balanced | 55.5% |
| early_push | 53.7% |
| farm_late | 39.1% |
| gank_mid | 51.8% |

## Times

| Time | Win rate |
|---|---|
| liquid_ti13 | 49.0% |
| liquid_ti7 | 48.6% |
| navi_ti1 | 51.9% |
| og_ti8 | 51.6% |
| spirit_ti10 | 48.3% |
| tundra_ti11 | 50.7% |

## Heróis (5 maiores e 5 menores)

| Herói | Win rate |
|---|---|
| luna | 57.9% |
| puck | 54.9% |
| dark_seer | 54.9% |
| spectre | 54.7% |
| drow_ranger | 53.8% |
| lion | 46.5% |
| clockwerk | 45.9% |
| medusa | 45.8% |
| timbersaw | 44.9% |
| earth_spirit | 44.1% |

## Como terminam as partidas

- Motivo: {'bar': 14972, 'throne': 5028}
- Fase final: {'late': 15691, 'mid': 3392, 'early': 917}
