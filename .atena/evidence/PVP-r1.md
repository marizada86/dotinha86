# PvP — medição do matchmaking r1

Data: 2026-11-30 · decks: 600 · pares aleatórios: 1500 · seed: 86
Gerado por `python -B tools/pvp_sim.py` (SPEC-DOTA86-008, M2.0).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| MM1 | pares casados com vitória do desafiante em 35–65% (índice / poder efetivo) | [0.46, 0.183] | >= 0.90 (índice) | FALHA |
| MM2 | replays idênticos pela seed | 1.0 | 1.0 | PASS |
| MM3 | erro de calibração da vitória esperada (índice / poder efetivo) | [0.019, 0.023] | índice <= 0.05 e < poder | PASS |
| MM4 | deck novo casado com deck a 100% (índice) | 0 | 0 | PASS |
| MM5 | economia (E2–E5) | por construção | limite diário compartilhado | PASS |
| MM6 | segundos por índice | 0.207 | <= 1.0 | PASS |

## Casamento pelos 3 vizinhos mais próximos

| Métrica de casamento | Pares em 35–65% | Mediana de |vitória − 50%| | Pior par (min / max) | Novo × deck a 100% |
|---|---|---|---|---|
| Índice de força | 46% | 17% | [0.0, 1.0] | 0 |
| Poder efetivo | 18% | 35% | [0.0, 1.0] | 0 |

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

Tempo: população 0.8 s · índices 124.3 s · total 244.1 s.
