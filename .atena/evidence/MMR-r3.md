# MMR-r3: partida contra bot valendo MMR

Data: 2026-12-02. Rascunho não versionado sobre `tools/mmr_sim.py` (semente 86, 500 decks, 300 rodadas, faixa de MMR 500).
Vitória contra bot +10; bot = etapa do circuito de índice mais próximo.

| Jogadores | Derrota contra bot | Buscas que caem em bot | S1 | S2 | S3 | S4 |
|---|---|---|---|---|---|---|
| 10 | 0 | 12% | 0,97 | 2184 | 42 | 159 |
| 10 | -10 | 12% | 0,98 | 2192 | 1 | 38 |
| 50 | 0 | 0% | 0,99 | 1433 | 0 | 32 |

Todas passam (S1 ≥ 0,6; S2 ≥ 400; S3 ≤ 150; S4 ≤ 200). Não medidos: 50 com -10 e 500 (tempo limite da execução).
Não medido: um jogador sozinho, sem ninguém do nível, que só joga contra bot (com derrota 0, o MMR dele só sobe).

## Faixa de "mesmo nível" (sem contar MMR de bot)
| Jogadores | Diferença de MMR | Buscas que caem em bot | S1 | S3 | S4 |
|---|---|---|---|---|---|
| 10 | 200 / 500 / 800 | 47% / 15% / 2% | 0,96 / 0,97 / 0,97 | 29 / 38 / -32 | 95 / -34 / -68 |
| 50 | 200 / 500 / 800 | 4% / 0% / 0% | 0,99 / 0,99 / 0,99 | 0 / 35 / -1 | -16 / -31 / -31 |
| 500 | 200 / 500 / 800 | 0,1% / 0% / 0% | 0,99 / 0,99 / 0,99 | -11 / -15 / -24 | -52 / -49 / 0 |

500 fica como proposta.
