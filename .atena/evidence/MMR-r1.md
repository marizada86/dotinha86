# MMR-r1: o MMR separa os jogadores? (SPEC-DOTA86-019, M5.1)

Data: 2026-12-02. `python -B tools/mmr_sim.py --rev 1` (semente 86, 500 decks, 300 rodadas; dados em `MMR-r1.json`).
"Habilidade" = vitória do deck contra decks da população, no motor. Correlação índice de força x habilidade: **0,99**.

## Regra atual de pareamento (lista por força do deck)
| Jogadores | Escolha do oponente | S1 (≥ 0,6) | S2 (≥ 400) | S3 (≤ 150) | S4 (≤ 200) |
|---|---|---|---|---|---|
| 10 | sorteio | **0,47** | 1019 | -15 | -138 |
| 10 | o mais fraco | **0,32** | 979 | **580** | **1446** |
| 50 | sorteio | **0,40** | 522 | 34 | -149 |
| 50 | o mais fraco | **0,34** | 699 | **515** | 108 |
| 500 | sorteio | **-0,02** | **9** | -19 | 13 |
| 500 | o mais fraco | **0,05** | **104** | 116 | 199 |

**S1 falha.** E, com o `+x / −y` à vista (D5), escolher sempre o mais fraco infla o MMR e premia volume.

## Variantes (50 jogadores, 6 amostras de uma população de 200; oponente sorteado entre os escolhidos)
| Variante | S1 | S2 | S3 | S4 | Vitória p10–p90 |
|---|---|---|---|---|---|
| A: lista por força (hoje) | 0,47 | 855 | -7 | -205 | 21%–81% |
| B: 6 de MMR mais próximo | 0,99 | 1573 | 8 | -3 | 37%–64% |
| C: força até 8 pontos, depois MMR mais próximo | 0,99 | 1527 | 2 | 33 | 37%–64% |
| D: qualquer um | 0,99 | 2324 | -9 | 15 | 9%–92% |

B e C passam nos quatro critérios. Roteiro das variantes: script de rascunho, não versionado.

## Limites
Decks fixos (sem evolução); sem limite de 3 por defensor por dia; todos jogam igualmente; as variantes não testam a escolha
do mais fraco (em B e C a lista teria os mais próximos em MMR).

## Consequência
Pela SPEC §5, **parar antes da M5.2** e voltar ao dono: a decisão Q12 (lista por força) impede o MMR de funcionar.
