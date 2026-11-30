# M0 — Relatório de balanceamento r5

Data: 2026-11-30 · partidas: 20000 · seed: 86
Gerado por `python -B tools/simulate.py`. Times aleatórios, salvo onde indicado.

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| A1 | max win rate por tática | 0.5517 | <= 0.60 | PASS |
| A2 | max win rate por herói / time | [0.5412, 0.5114] | <= 0.60 | PASS |
| A3 | trono antes do late | 0.2364 | 0.20–0.35 | PASS |
| A4 | carry late vence a luta late (pos1 late × early) | 0.7868 | > 0.65 | PASS |
| A5 | violações item fora do atributo (por ouro) | 0 | 0 | PASS |
| A6 | partidas até 1º item (inicial ou completo) zerar (times com critério, cartas comuns) | [3, 3] | 3–5 | PASS |
| A7 | critério × aleatório | 0.998 | >= 0.75 | PASS |
| A8 | partidas com log completo | 1.0 | 1.0 | PASS |
| F1 | itens completos comprados até o late, por posição | {1: 4.27, 2: 3.6, 3: 2.33, 4: 2.0, 5: 1.18} | 1: 3–5 · 2: 3–4 · 3: 2–3 · 4: 2 · 5: 1–2 | PASS |
| F2 | melhor − pior ordem da mesma build (pontos) | 6.4 | 5–20 | PASS |
| F3 | quem lidera a barra no fim do early vence | 0.5578 | 0.55–0.70 | PASS |
| E1 | deck todo Comum × decks todos Comuns de outros times (mesma categoria) | 0.492 | 0.40–0.60 | PASS |
| F6 | linhas de loja / esperadas | 1.0 | 1.0 | PASS |
| I1 | times com critério, tática aleatória: max / min | [0.5771, 0.4481] | 0.40–0.60 | ok |
| I2 | times com critério, tática assinatura: max / min | [0.6228, 0.328] | 0.40–0.60 | ATENÇÃO |

## Ordem de build (F2)

| Ordem | Win rate contra time com critério |
|---|---|
| asc | 50.2% |
| desc | 43.8% |
| shuffle | 47.7% |

## Times com critério entre si (informativo)

| Time | Tática aleatória (I1) | Tática assinatura (I2) |
|---|---|---|
| liquid_ti13 | 53.9% | 56.5% |
| liquid_ti7 | 46.3% | 32.8% |
| navi_ti1 | 47.3% | 47.3% |
| og_ti8 | 44.8% | 48.4% |
| spirit_ti10 | 49.8% | 52.0% |
| tundra_ti11 | 57.7% | 62.3% |

## Táticas

| Tática | Win rate |
|---|---|
| balanced | 55.2% |
| early_push | 54.1% |
| farm_late | 39.7% |
| gank_mid | 51.0% |

## Times

| Time | Win rate |
|---|---|
| liquid_ti13 | 50.4% |
| liquid_ti7 | 47.8% |
| navi_ti1 | 50.6% |
| og_ti8 | 51.1% |
| spirit_ti10 | 50.3% |
| tundra_ti11 | 49.7% |

## Heróis (5 maiores e 5 menores)

| Herói | Win rate |
|---|---|
| drow_ranger | 54.1% |
| underlord | 53.9% |
| luna | 53.8% |
| tidehunter | 53.6% |
| spectre | 53.5% |
| jakiro | 47.8% |
| crystal_maiden | 47.1% |
| templar_assassin | 46.6% |
| witch_doctor | 45.5% |
| earth_spirit | 45.5% |

## Como terminam as partidas

- Motivo: {'throne': 5609, 'bar': 14391}
- Fase final: {'mid': 3425, 'late': 15272, 'early': 1303}
