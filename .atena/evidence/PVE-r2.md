# Circuito PvE — simulação r2

Data: 2026-11-30 · jogadores novos: 400 por política · seed: 86 · 300 partidas por etapa e referência (calibração: 300)
Gerado por `python -B tools/pve_sim.py`. Bots de `data/seed/pve_bots.json` (calibração).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| P1 | menor degrau de poder dentro do circuito / medianas por circuito | [0.027, [603, 1126, 1506, 1773]] | >= 0.02 / crescentes | PASS |
| P2 | jogador novo sem reparo: partidas p/ fechar o Amador (mediana / P90 / fecharam) | [5.0, 9, 0.988] | <= 8 / <= 12 / >= 95% | PASS |
| P3 | maior desvio do alvo (referência do circuito) / novo no fim do Regional | [0.103, 0.0] | <= 0.1 / <= 35% | FAIL |
| P4 | recompensas únicas (Pontos + baús em Pontos) / Pontos de 90 dias | 0.065 | <= 10% | PASS |

## Jogador novo no Circuito Amador

Tempo estimado = 3 min de montagem + 1 min por partida.

| Política | Partidas (mediana) | P90 | Fecharam | Tempo mediano | Tempo P90 |
|---|---|---|---|---|---|
| regra atual, sem reparo | 5.0 | 9 | 99% | 8 min | 12 min |
| D13 puro, sem reparo | 7.0 | 40 | 78% | 10 min | 43 min |
| D13 puro, reparo com os Fragmentos ganhos | 5.0 | 40 | 80% | 8 min | 43 min |

Regra atual: circuitos sem desgaste = [1].

Vitórias por etapa (regra atual, sem reparo):

| Etapa | Partidas | Vitórias | Taxa |
|---|---|---|---|
| 1 | 468 | 399 | 85% |
| 2 | 538 | 398 | 74% |
| 3 | 576 | 396 | 69% |
| 4 | 533 | 395 | 74% |
| 5 | 521 | 395 | 76% |

## Escada

Taxa de vitória de cada deck de referência contra o bot (sem desgaste). Em negrito, a referência do circuito, comparada ao alvo.

| Etapa | Circuito | Bot | Tática | Raridade máx. | Nível | Ini/Comp | Poder | Alvo | jogador novo | deck do 3º dia | deck pronto Comum nv1 | deck pronto até Rara nv10 | deck a 100% nv20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Circuito Amador 1/5 | sem time | early_push | common | 1 | 1/0 | 538.2 | 95% | **98%** | 100% | 100% | 100% | 100% |
| 2 | Circuito Amador 2/5 | sem time | gank_mid | common | 1 | 1/1 | 557.3 | 93% | **95%** | 100% | 100% | 100% | 100% |
| 3 | Circuito Amador 3/5 | sem time | gank_mid | common | 1 | 2/1 | 602.8 | 90% | **89%** | 100% | 100% | 100% | 100% |
| 4 | Circuito Amador 4/5 | sem time | gank_mid | common | 1 | 2/2 | 619.3 | 88% | **89%** | 100% | 100% | 100% | 100% |
| 5 | Circuito Amador 5/5 | sem time | balanced | common | 1 | 3/2 | 653.6 | 85% | **85%** | 100% | 100% | 100% | 100% |
| 6 | Circuito Regional 1/5 | sem time | early_push | common | 1 | 3/3 | 861.8 | 65% | 0% | **69%** | 98% | 100% | 100% |
| 7 | Circuito Regional 2/5 | Team Spirit TI10 2021 | early_push | common | 1 | 3/4 | 997.3 | 50% | 0% | **49%** | 100% | 100% | 100% |
| 8 | Circuito Regional 3/5 | OG TI8 2018 | gank_mid | common | 3 | 4/5 | 1126.0 | 60% | 0% | 7% | **63%** | 100% | 100% |
| 9 | Circuito Regional 4/5 | Team Spirit TI10 2021 | early_push | common | 5 | 4/6 | 1199.5 | 55% | 0% | 4% | **56%** | 100% | 100% |
| 10 | Circuito Regional 5/5 | OG TI8 2018 | gank_mid | common | 8 | 4/6 | 1257.7 | 50% | 0% | 3% | **44%** | 100% | 100% |
| 11 | Circuito Profissional 1/5 | Team Spirit TI10 2021 | early_push | rare | 5 | 4/6 | 1394.8 | 80% | 0% | 0% | 0% | **84%** | 100% |
| 12 | Circuito Profissional 2/5 | OG TI8 2018 | gank_mid | rare | 7 | 4/6 | 1463.0 | 70% | 0% | 0% | 0% | **75%** | 100% |
| 13 | Circuito Profissional 3/5 | Tundra Esports TI11 2022 | early_push | rare | 9 | 4/6 | 1505.8 | 60% | 0% | 0% | 0% | **59%** | 100% |
| 14 | Circuito Profissional 4/5 | Team Spirit TI10 2021 | early_push | rare | 10 | 4/6 | 1565.3 | 55% | 0% | 0% | 0% | **56%** | 100% |
| 15 | Circuito Profissional 5/5 | Natus Vincere TI1 2011 | balanced | rare | 12 | 4/6 | 1703.9 | 50% | 0% | 0% | 0% | **48%** | 100% |
| 16 | Circuito Mundial 1/5 | Tundra Esports TI11 2022 | early_push | legendary | 12 | 4/6 | 1648.5 | 80% | 0% | 0% | 0% | 4% | **79%** |
| 17 | Circuito Mundial 2/5 | Team Spirit TI10 2021 | early_push | legendary | 14 | 4/6 | 1713.2 | 70% | 0% | 0% | 0% | 0% | **80%** |
| 18 | Circuito Mundial 3/5 | Tundra Esports TI11 2022 | early_push | legendary | 16 | 4/6 | 1772.8 | 60% | 0% | 0% | 0% | 0% | **60%** |
| 19 | Circuito Mundial 4/5 | OG TI8 2018 | gank_mid | legendary | 18 | 4/6 | 1850.0 | 55% | 0% | 0% | 0% | 0% | **61%** |
| 20 | Circuito Mundial 5/5 | Natus Vincere TI1 2011 | balanced | legendary | 20 | 4/6 | 2091.3 | 50% | 0% | 0% | 0% | 0% | **59%** |

Recompensas únicas do circuito inteiro: 750 Pontos, 430 Fragmentos e 7 baús.
