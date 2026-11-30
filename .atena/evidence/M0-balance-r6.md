# M0 — Relatório de balanceamento r6

Data: 2026-11-30 · partidas: 20000 · seed: 86
Gerado por `python -B tools/simulate.py`. Times aleatórios, salvo onde indicado.

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| A1 | max win rate por tática | 0.5423 | <= 0.60 | PASS |
| A2 | max win rate por herói / time | [0.5551, 0.5176] | <= 0.60 | PASS |
| A3 | trono antes do late | 0.2331 | 0.20–0.35 | PASS |
| A4 | carry late vence a luta late (pos1 late × early) | 0.776 | > 0.65 | PASS |
| A5 | violações item fora do atributo (por ouro) | 0 | 0 | PASS |
| A6 | partidas até 1º item (inicial ou completo) zerar (times com critério, cartas comuns) | [3, 3] | 3–5 | PASS |
| A7 | critério × aleatório | 0.9982 | >= 0.75 | PASS |
| A8 | partidas com log completo | 1.0 | 1.0 | PASS |
| F1 | itens completos comprados até o late, por posição | {1: 4.27, 2: 3.6, 3: 2.33, 4: 2.0, 5: 1.18} | 1: 3–5 · 2: 3–4 · 3: 2–3 · 4: 2 · 5: 1–2 | PASS |
| F2 | melhor − pior ordem da mesma build (pontos) | 6.7 | 5–20 | PASS |
| F3 | quem lidera a barra no fim do early vence | 0.5556 | 0.55–0.70 | PASS |
| E1 | deck todo Comum × decks todos Comuns de outros times (mesma categoria) | 0.4998 | 0.40–0.60 | PASS |
| F6 | linhas de loja / esperadas | 1.0 | 1.0 | PASS |
| I1 | times com critério, tática aleatória: max / min | [0.5747, 0.4379] | 0.40–0.60 | ok |
| I2 | times com critério, tática assinatura: max / min | [0.6229, 0.3337] | 0.40–0.60 | ATENÇÃO |

## Ordem de build (F2)

| Ordem | Win rate contra time com critério |
|---|---|
| asc | 50.1% |
| desc | 43.4% |
| shuffle | 47.6% |

## Times com critério entre si (informativo)

| Time | Tática aleatória (I1) | Tática assinatura (I2) |
|---|---|---|
| liquid_ti13 | 53.3% | 57.1% |
| liquid_ti7 | 47.0% | 33.4% |
| navi_ti1 | 47.9% | 47.9% |
| og_ti8 | 43.8% | 47.5% |
| spirit_ti10 | 50.1% | 51.2% |
| tundra_ti11 | 57.5% | 62.3% |

## Táticas

| Tática | Win rate |
|---|---|
| balanced | 54.2% |
| early_push | 52.9% |
| farm_late | 41.2% |
| gank_mid | 51.6% |

## Times

| Time | Win rate |
|---|---|
| liquid_ti13 | 50.4% |
| liquid_ti7 | 47.4% |
| navi_ti1 | 49.9% |
| og_ti8 | 51.8% |
| spirit_ti10 | 50.3% |
| tundra_ti11 | 50.3% |

## Heróis (5 maiores e 5 menores)

| Herói | Win rate |
|---|---|
| luna | 55.5% |
| underlord | 54.2% |
| tidehunter | 54.0% |
| spectre | 53.8% |
| rubick | 53.2% |
| lion | 46.7% |
| jakiro | 46.5% |
| crystal_maiden | 46.3% |
| witch_doctor | 46.2% |
| earth_spirit | 44.6% |

## Como terminam as partidas

- Motivo: {'throne': 5517, 'bar': 14483}
- Fase final: {'mid': 3372, 'late': 15339, 'early': 1289}
