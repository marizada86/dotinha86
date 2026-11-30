# M0 — Relatório de balanceamento r4

Data: 2026-11-30 · partidas: 20000 · seed: 86
Gerado por `python -B tools/simulate.py`. Times aleatórios, salvo onde indicado.

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| A1 | max win rate por tática | 0.5498 | <= 0.60 | PASS |
| A2 | max win rate por herói / time | [0.5561, 0.5112] | <= 0.60 | PASS |
| A3 | trono antes do late | 0.223 | 0.20–0.35 | PASS |
| A4 | carry late vence a luta late (pos1 late × early) | 0.8094 | > 0.65 | PASS |
| A5 | violações item fora do atributo (por ouro) | 0 | 0 | PASS |
| A6 | partidas até 1º item (inicial ou completo) zerar (times com critério, cartas comuns) | [3, 3] | 3–5 | PASS |
| A7 | critério × aleatório | 0.9994 | >= 0.75 | PASS |
| A8 | partidas com log completo | 1.0 | 1.0 | PASS |
| F1 | itens completos comprados até o late, por posição | {1: 4.28, 2: 3.55, 3: 2.32, 4: 1.97, 5: 1.18} | 1: 3–5 · 2: 3–4 · 3: 2–3 · 4: 2 · 5: 1–2 | PASS |
| F2 | melhor − pior ordem da mesma build (pontos) | 9.2 | 5–20 | PASS |
| F3 | quem lidera a barra no fim do early vence | 0.5515 | 0.55–0.70 | PASS |
| F6 | linhas de loja / esperadas | 1.0 | 1.0 | PASS |
| I1 | times com critério, tática aleatória: max / min | [0.6888, 0.4037] | 0.40–0.60 | ATENÇÃO |
| I2 | times com critério, tática assinatura: max / min | [0.6461, 0.2729] | 0.40–0.60 | ATENÇÃO |

## Ordem de build (F2)

| Ordem | Win rate contra time com critério |
|---|---|
| asc | 49.2% |
| desc | 40.0% |
| shuffle | 44.9% |

## Times com critério entre si (informativo)

| Time | Tática aleatória (I1) | Tática assinatura (I2) |
|---|---|---|
| liquid_ti13 | 53.4% | 61.3% |
| liquid_ti7 | 40.4% | 27.3% |
| navi_ti1 | 45.4% | 53.9% |
| og_ti8 | 41.1% | 42.8% |
| spirit_ti10 | 50.5% | 49.9% |
| tundra_ti11 | 68.9% | 64.6% |

## Táticas

| Tática | Win rate |
|---|---|
| balanced | 55.0% |
| early_push | 54.3% |
| farm_late | 38.3% |
| gank_mid | 52.5% |

## Times

| Time | Win rate |
|---|---|
| liquid_ti13 | 50.7% |
| liquid_ti7 | 48.3% |
| navi_ti1 | 50.8% |
| og_ti8 | 51.1% |
| spirit_ti10 | 49.8% |
| tundra_ti11 | 49.3% |

## Heróis (5 maiores e 5 menores)

| Herói | Win rate |
|---|---|
| tidehunter | 55.6% |
| faceless_void | 55.4% |
| spectre | 55.1% |
| storm_spirit | 54.0% |
| dark_seer | 54.0% |
| tusk | 47.1% |
| templar_assassin | 46.0% |
| jakiro | 45.5% |
| witch_doctor | 45.4% |
| earth_spirit | 44.6% |

## Como terminam as partidas

- Motivo: {'bar': 14939, 'throne': 5061}
- Fase final: {'late': 15539, 'mid': 3174, 'early': 1287}
