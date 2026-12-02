# MMR-r2: regra adotada de pareamento (SPEC-DOTA86-019)

Data: 2026-12-02. `python -B tools/mmr_sim.py --rule mmr --rev 2` (semente 86, 500 decks, 300 rodadas; dados em `MMR-r2.json`).
Lista: decks a até 8,0 de índice de força; entre eles os 6 de MMR mais próximo, 3 sorteados.

| Jogadores | Escolha | S1 (≥ 0,6) | S2 (≥ 400) | S3 (≤ 150) | S4 (≤ 200) | Vitória p10–p90 |
|---|---|---|---|---|---|---|
| 10 | sorteio | 0,97 | 2261 | -4 | 62 | 5%–96% |
| 10 | o mais fraco | 0,96 | 2216 | **762** | **1067** | 14%–100% |
| 50 | sorteio | 0,99 | 1537 | -14 | 17 | 38%–64% |
| 50 | o mais fraco | 0,99 | 1495 | **1033** | **1403** | 57%–84% |
| 500 | sorteio | 0,99 | 708 | -1 | -50 | 46%–53% |
| 500 | o mais fraco | 0,99 | 946 | **853** | **999** | 56%–66% |

- Com oponente sorteado, S1–S4 passam nos três tamanhos.
- Se **todos** escolhem sempre o deck mais fraco da lista, o MMR infla (S3) e premia volume (S4); a ordem se mantém.
- Com 10 jogadores há confrontos muito desiguais (vitória 5%–96%): é falta de gente parecida, não do cálculo.
- Limites: decks fixos; sem o limite de 3 por defensor por dia; sem medir só parte dos jogadores escolhendo o mais fraco.

## Proposta (aguarda o dono)
O desafio ranqueado passa a ser contra **um oponente sorteado** da lista (o caso "sorteio" já medido), sem escolha.
