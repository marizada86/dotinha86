# Circuito PvE — simulação r7

Data: 2026-12-02 · jogadores novos: 400 por política · seed: 86 · 300 partidas por etapa e referência (calibração: 300)
Gerado por `python -B tools/pve_sim.py`. Bots de `data/seed/pve_bots.json` (calibração).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| P1 | menor degrau de poder dentro do circuito / medianas por circuito | [0.02, [681, 1226, 1648, 2006]] | >= 0.02 / crescentes | PASS |
| P2 | jogador novo sem reparo: partidas p/ fechar o Amador (mediana / P90 / fecharam) | [5.0, 9, 0.985] | <= 8 / <= 12 / >= 95% | PASS |
| P3 | maior desvio do alvo (referência do circuito) / novo no fim do Regional | [0.093, 0.0] | <= 0.1 / <= 35% | PASS |
| P4 | recompensas únicas (Pontos + baús em Pontos) / Pontos de 90 dias | 0.065 | <= 10% | PASS |

## Jogador novo no Circuito Amador

Tempo estimado = 3 min de montagem + 1 min por partida.

| Política | Partidas (mediana) | P90 | Fecharam | Tempo mediano | Tempo P90 |
|---|---|---|---|---|---|
| regra atual, sem reparo | 5.0 | 9 | 98% | 8 min | 12 min |
| D13 puro, sem reparo | 20.5 | 40 | 55% | 24 min | 43 min |
| D13 puro, reparo com os Fragmentos ganhos | 11.0 | 40 | 58% | 14 min | 43 min |

Regra atual: circuitos sem desgaste = [1].

Vitórias por etapa (regra atual, sem reparo):

| Etapa | Partidas | Vitórias | Taxa |
|---|---|---|---|
| 1 | 565 | 398 | 70% |
| 2 | 547 | 397 | 73% |
| 3 | 560 | 395 | 70% |
| 4 | 491 | 395 | 80% |
| 5 | 509 | 394 | 77% |

## Escada

Taxa de vitória de cada deck de referência contra o bot (sem desgaste). Em negrito, a referência do circuito, comparada ao alvo.

| Etapa | Circuito | Bot | Tática | Raridade máx. | Nível | Ini/Comp | Poder | Alvo | jogador novo | deck do 3º dia | deck pronto Comum nv1 | deck pronto até Rara nv10 | deck a 100% nv20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Circuito Amador 1/5 | sem time | early_push | common | 1 | 1/0 | 569.8 | 95% | **95%** | 99% | 100% | 100% | 100% |
| 2 | Circuito Amador 2/5 | sem time | balanced | common | 1 | 1/1 | 644.2 | 93% | **94%** | 99% | 100% | 100% | 100% |
| 3 | Circuito Amador 3/5 | sem time | balanced | common | 1 | 2/1 | 680.6 | 90% | **93%** | 98% | 100% | 100% | 100% |
| 4 | Circuito Amador 4/5 | sem time | farm_late | common | 1 | 2/2 | 701.9 | 88% | **89%** | 99% | 100% | 100% | 100% |
| 5 | Circuito Amador 5/5 | sem time | balanced | common | 1 | 3/2 | 722.4 | 85% | **87%** | 100% | 100% | 100% | 100% |
| 6 | Circuito Regional 1/5 | sem time | farm_late | common | 1 | 3/3 | 899.0 | 65% | 19% | **66%** | 100% | 100% | 100% |
| 7 | Circuito Regional 2/5 | Team Spirit Atual 2026 | farm_late | common | 1 | 3/4 | 1132.1 | 20% | 6% | **21%** | 99% | 100% | 100% |
| 8 | Circuito Regional 3/5 | Invictus Gaming TI2 2012 | balanced | common | 3 | 4/5 | 1225.7 | 60% | 0% | 1% | **67%** | 100% | 100% |
| 9 | Circuito Regional 4/5 | Natus Vincere TI1 2011 | balanced | common | 5 | 4/6 | 1318.9 | 55% | 0% | 1% | **64%** | 100% | 100% |
| 10 | Circuito Regional 5/5 | Team Liquid TI13 2024 | balanced | common | 8 | 4/6 | 1345.9 | 50% | 0% | 1% | **45%** | 100% | 100% |
| 11 | Circuito Profissional 1/5 | Team Liquid TI13 2024 | balanced | rare | 5 | 4/6 | 1556.0 | 80% | 0% | 0% | 0% | **78%** | 100% |
| 12 | Circuito Profissional 2/5 | L1. Atual 2026 | balanced | rare | 7 | 4/6 | 1595.9 | 70% | 0% | 0% | 0% | **67%** | 100% |
| 13 | Circuito Profissional 3/5 | Invictus Gaming TI2 2012 | balanced | rare | 9 | 4/6 | 1647.8 | 60% | 0% | 0% | 0% | **61%** | 100% |
| 14 | Circuito Profissional 4/5 | Nigma Galaxy Atual 2026 | balanced | rare | 10 | 4/6 | 1685.0 | 55% | 0% | 0% | 0% | **59%** | 100% |
| 15 | Circuito Profissional 5/5 | 1win Atual 2026 | balanced | rare | 12 | 4/6 | 1724.2 | 50% | 0% | 0% | 0% | **50%** | 100% |
| 16 | Circuito Mundial 1/5 | Tundra Esports TI11 2022 | early_push | legendary | 12 | 4/6 | 1644.6 | 80% | 0% | 0% | 0% | 5% | **83%** |
| 17 | Circuito Mundial 2/5 | Evil Geniuses TI5 2015 | gank_mid | legendary | 15 | 4/6 | 1897.3 | 70% | 0% | 0% | 0% | 0% | **76%** |
| 18 | Circuito Mundial 3/5 | Team Liquid TI13 2024 | balanced | legendary | 16 | 4/6 | 2006.4 | 60% | 0% | 0% | 0% | 0% | **61%** |
| 19 | Circuito Mundial 4/5 | PARIVISION Atual 2026 | balanced | legendary | 18 | 4/6 | 2047.4 | 55% | 0% | 0% | 0% | 0% | **59%** |
| 20 | Circuito Mundial 5/5 | Team Liquid TI13 2024 | balanced | legendary | 20 | 4/6 | 2123.9 | 50% | 0% | 0% | 0% | 0% | **56%** |

Recompensas únicas do circuito inteiro: 750 Pontos, 430 Fragmentos e 7 baús.
