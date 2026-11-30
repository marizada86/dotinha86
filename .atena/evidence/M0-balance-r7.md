# M0 — Relatório de balanceamento r7

Data: 2026-11-30 · partidas: 20000 · seed: 86
Gerado por `python -B tools/simulate.py`. Times aleatórios, salvo onde indicado.

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| A1 | max win rate por tática | 0.5423 | <= 0.60 | PASS |
| A2 | max win rate por herói / time | [0.5648, 0.5207] | <= 0.60 | PASS |
| A3 | trono antes do late | 0.2198 | 0.20–0.35 | PASS |
| A4 | carry late vence a luta late (pos1 late × early) | 0.8097 | > 0.65 | PASS |
| A5 | violações item fora do atributo (por ouro) | 0 | 0 | PASS |
| A6 | partidas até 1º item (inicial ou completo) zerar (times com critério, cartas comuns) | [3, 3] | 3–5 | PASS |
| A7 | critério × aleatório | 1.0 | >= 0.75 | PASS |
| A8 | partidas com log completo | 1.0 | 1.0 | PASS |
| F1 | itens completos comprados até o late, por posição | {1: 4.07, 2: 3.33, 3: 2.23, 4: 1.66, 5: 1.16} | 1: 3–5 · 2: 3–4 · 3: 2–3 · 4: 2 · 5: 1–2 | PASS |
| F2 | melhor − pior ordem da mesma build (pontos) | 7.8 | 5–20 | PASS |
| F3 | quem lidera a barra no fim do early vence | 0.5586 | 0.55–0.70 | PASS |
| E1 | deck todo Comum × decks todos Comuns de outros times (mesma categoria) | 0.4972 | 0.40–0.60 | PASS |
| F6 | linhas de loja / esperadas | 1.0 | 1.0 | PASS |
| I1 | times com critério, tática aleatória: max / min | [0.6058, 0.4091] | 0.40–0.60 | ATENÇÃO |
| I2 | times com critério, tática assinatura: max / min | [0.6781, 0.2737] | 0.40–0.60 | ATENÇÃO |

## Ordem de build (F2)

| Ordem | Win rate contra time com critério |
|---|---|
| asc | 49.7% |
| desc | 42.0% |
| shuffle | 45.2% |

## Times com critério entre si (informativo)

| Time | Tática aleatória (I1) | Tática assinatura (I2) |
|---|---|---|
| alliance_ti3 | 55.1% | 58.5% |
| aurora_2026 | 47.4% | 49.5% |
| eg_ti5 | 46.0% | 48.9% |
| ig_ti2 | 60.6% | 67.8% |
| liquid_ti13 | 52.9% | 59.0% |
| liquid_ti7 | 47.1% | 33.4% |
| navi_ti1 | 47.1% | 48.5% |
| og_ti8 | 43.1% | 48.6% |
| spirit_2026 | 40.9% | 27.4% |
| spirit_ti10 | 52.3% | 48.2% |
| tundra_ti11 | 60.2% | 60.9% |
| yandex_2026 | 48.8% | 49.5% |

## Táticas

| Tática | Win rate |
|---|---|
| balanced | 54.1% |
| early_push | 52.5% |
| farm_late | 39.3% |
| gank_mid | 54.2% |

## Times

| Time | Win rate |
|---|---|
| alliance_ti3 | 50.1% |
| aurora_2026 | 52.1% |
| eg_ti5 | 51.6% |
| ig_ti2 | 51.0% |
| liquid_ti13 | 50.4% |
| liquid_ti7 | 47.1% |
| navi_ti1 | 50.2% |
| og_ti8 | 50.2% |
| spirit_2026 | 47.4% |
| spirit_ti10 | 49.5% |
| tundra_ti11 | 49.3% |
| yandex_2026 | 51.1% |

## Heróis (5 maiores e 5 menores)

| Herói | Win rate |
|---|---|
| puck | 56.5% |
| rubick | 55.9% |
| tinker | 55.5% |
| nature_s_prophet | 55.0% |
| storm_spirit | 54.9% |
| crystal_maiden | 46.3% |
| clockwerk | 46.1% |
| primal_beast | 45.6% |
| lina | 45.2% |
| earth_spirit | 43.7% |

## Como terminam as partidas

- Motivo: {'throne': 4982, 'bar': 15018}
- Fase final: {'mid': 3232, 'late': 15604, 'early': 1164}
