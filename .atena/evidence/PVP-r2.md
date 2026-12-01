# PvP — medição do matchmaking r2

Data: 2026-11-30 · decks: 600 · pares aleatórios: 1500 · seed: 86
Gerado por `python -B tools/pvp_sim.py` (SPEC-DOTA86-008, M2.0).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| MM1 | pares casados com vitória real do desafiante em 35–65% (confronto simulado; comparação: só índice / poder efetivo) | [0.882, 0.437, 0.205] | >= 0.90 (melhor variante: 80 partidas, 40–60%) | FALHA |
| MM2 | replays idênticos pela seed | 1.0 | 1.0 | PASS |
| MM3 | erro de calibração da vitória esperada (índice / poder efetivo) | [0.019, 0.023] | índice <= 0.05 e < poder | PASS |
| MM4 | deck novo casado com deck a 100% (confronto simulado) | 0 | 0 | PASS |
| MM5 | economia (E2–E5) | por construção | limite diário compartilhado | PASS |
| MM6 | segundos por índice | 0.209 | <= 1.0 | PASS |

## Casamento

| Métrica de casamento | Pares em 35–65% | Mediana de |vitória − 50%| | Pior par (min / max) | Novo × deck a 100% |
|---|---|---|---|---|
| **Confronto simulado** (80 partidas, 40–60%) | 88% | 7% | [0.23, 0.68] | 0 |
| Índice de força (3 vizinhos) | 44% | 18% | [0.0, 1.0] | 0 |
| Poder efetivo | 20% | 39% | [0.0, 1.0] | 0 |

## Variantes do confronto simulado

Triagem pelo índice ±1.5 (até 30 mais próximos); teste com seeds fixas; resultado real com 100 partidas de seeds novas.

| Base | Variante | Pares em 35–65% | Pior par | Lista cheia | Lista parcial | Só bots |
|---|---|---|---|---|---|---|
| 600 decks | 20 partidas, 35–65% | 60% | [0.25, 0.89] | 98% | 2% | 0% |
| 600 decks | 40 partidas, 35–65% | 70% | [0.17, 0.77] | 98% | 2% | 0% |
| 600 decks | 40 partidas, 40–60% | 79% | [0.19, 0.78] | 93% | 6% | 1% |
| 600 decks | 80 partidas, 35–65% | 81% | [0.19, 0.7] | 98% | 2% | 0% |
| 600 decks | 80 partidas, 40–60% | 88% | [0.23, 0.68] | 93% | 6% | 1% |
| 150 decks | 20 partidas, 35–65% | 59% | [0.3, 0.84] | 87% | 11% | 1% |
| 150 decks | 40 partidas, 35–65% | 70% | [0.18, 0.67] | 91% | 8% | 1% |
| 150 decks | 40 partidas, 40–60% | 82% | [0.21, 0.64] | 67% | 30% | 3% |
| 150 decks | 80 partidas, 35–65% | 78% | [0.23, 0.69] | 86% | 12% | 2% |
| 150 decks | 80 partidas, 40–60% | 82% | [0.25, 0.68] | 60% | 35% | 5% |

Custo do teste: 600 decks: {'candidatos testados (média)': 29.7, 'segundos por lista com 80 partidas (média / máx)': [1.924, 4.584]} · 150 decks: {'candidatos testados (média)': 26.1, 'segundos por lista com 80 partidas (média / máx)': [2.04, 3.802]}

## Índice

- Escala logística ajustada: índice 0.52 · poder (log da razão) 0.0995
- Repetibilidade (mesmo deck, outras seeds): diferença média de 0.14 etapa
- Correlação índice × poder efetivo: 0.946
- Viés por tática do deck A (vitória real − esperada pelo índice): balanced -1.0%, early_push +2.1%, farm_late -2.2%, gank_mid +1.1%

| Tipo de deck | Índice mín | Mediana | Máx | Decks |
|---|---|---|---|---|
| colecao | 2.8 | 6.2 | 7.7 | 108 |
| novo | 0.4 | 4.7 | 5.7 | 89 |
| time | 7.0 | 10.0 | 18.6 | 403 |

Tempo: população 1.1 s · índices 125.5 s · total 2060.4 s.
