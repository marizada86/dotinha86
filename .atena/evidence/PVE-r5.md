# Circuito PvE — simulação r5

> **O que muda nesta revisão (PLAN-DOTA86-012, 2026-12-01).** O jogador novo agora abre o pacote inicial de 5 baús
> (35 cartas, das quais 19 garantidas). Com os bots da r4, o Amador ficou fácil demais: o desvio máximo do alvo foi
> 0,103 e o **P3 falhou** (relatório guardado fora do git). Os bots foram recalibrados com
> `python -B tools/pve_sim.py --calibrate --apply` (só `data/seed/pve_bots.json` mudou) e o relatório foi refeito.
> **P5** (a ponte Amador → Regional segue calibrada com o novo início): a etapa 6 ficou em 64% contra o alvo de 65%.
> Os testes do motor e da API passam com os bots novos.


Data: 2026-12-01 · jogadores novos: 400 por política · seed: 86 · 300 partidas por etapa e referência (calibração: 300)
Gerado por `python -B tools/pve_sim.py`. Bots de `data/seed/pve_bots.json` (calibração).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| P1 | menor degrau de poder dentro do circuito / medianas por circuito | [0.022, [635, 1135, 1583, 1914]] | >= 0.02 / crescentes | PASS |
| P2 | jogador novo sem reparo: partidas p/ fechar o Amador (mediana / P90 / fecharam) | [5.0, 8, 0.985] | <= 8 / <= 12 / >= 95% | PASS |
| P3 | maior desvio do alvo (referência do circuito) / novo no fim do Regional | [0.07, 0.0] | <= 0.1 / <= 35% | PASS |
| P4 | recompensas únicas (Pontos + baús em Pontos) / Pontos de 90 dias | 0.065 | <= 10% | PASS |

## Jogador novo no Circuito Amador

Tempo estimado = 3 min de montagem + 1 min por partida.

| Política | Partidas (mediana) | P90 | Fecharam | Tempo mediano | Tempo P90 |
|---|---|---|---|---|---|
| regra atual, sem reparo | 5.0 | 8 | 98% | 8 min | 11 min |
| D13 puro, sem reparo | 25.0 | 40 | 54% | 28 min | 43 min |
| D13 puro, reparo com os Fragmentos ganhos | 19.5 | 40 | 56% | 22 min | 43 min |

Regra atual: circuitos sem desgaste = [1].

Vitórias por etapa (regra atual, sem reparo):

| Etapa | Partidas | Vitórias | Taxa |
|---|---|---|---|
| 1 | 432 | 400 | 93% |
| 2 | 498 | 399 | 80% |
| 3 | 524 | 397 | 76% |
| 4 | 547 | 395 | 72% |
| 5 | 574 | 394 | 69% |

## Escada

Taxa de vitória de cada deck de referência contra o bot (sem desgaste). Em negrito, a referência do circuito, comparada ao alvo.

| Etapa | Circuito | Bot | Tática | Raridade máx. | Nível | Ini/Comp | Poder | Alvo | jogador novo | deck do 3º dia | deck pronto Comum nv1 | deck pronto até Rara nv10 | deck a 100% nv20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Circuito Amador 1/5 | sem time | early_push | common | 1 | 1/0 | 572.9 | 95% | **95%** | 100% | 100% | 100% | 100% |
| 2 | Circuito Amador 2/5 | sem time | gank_mid | common | 1 | 1/1 | 608.4 | 93% | **92%** | 100% | 100% | 100% | 100% |
| 3 | Circuito Amador 3/5 | sem time | gank_mid | common | 1 | 2/1 | 635.0 | 90% | **91%** | 100% | 100% | 100% | 100% |
| 4 | Circuito Amador 4/5 | sem time | gank_mid | common | 1 | 2/2 | 666.5 | 88% | **90%** | 100% | 100% | 100% | 100% |
| 5 | Circuito Amador 5/5 | sem time | balanced | common | 1 | 3/2 | 681.1 | 85% | **86%** | 100% | 100% | 100% | 100% |
| 6 | Circuito Regional 1/5 | sem time | balanced | common | 1 | 3/3 | 883.2 | 65% | 3% | **64%** | 100% | 100% | 100% |
| 7 | Circuito Regional 2/5 | Team Spirit TI10 2021 | early_push | common | 1 | 3/4 | 978.2 | 50% | 1% | **43%** | 100% | 100% | 100% |
| 8 | Circuito Regional 3/5 | Alliance TI3 2013 | early_push | common | 3 | 4/5 | 1135.4 | 60% | 0% | 1% | **54%** | 100% | 100% |
| 9 | Circuito Regional 4/5 | OG TI8 2018 | gank_mid | common | 5 | 4/6 | 1192.3 | 55% | 0% | 3% | **57%** | 100% | 100% |
| 10 | Circuito Regional 5/5 | Team Spirit TI10 2021 | early_push | common | 8 | 4/6 | 1223.1 | 50% | 0% | 2% | **44%** | 100% | 100% |
| 11 | Circuito Profissional 1/5 | Evil Geniuses TI5 2015 | gank_mid | rare | 5 | 4/6 | 1462.5 | 80% | 0% | 0% | 0% | **81%** | 100% |
| 12 | Circuito Profissional 2/5 | Aurora Gaming Atual 2026 | gank_mid | rare | 7 | 4/6 | 1500.3 | 70% | 0% | 0% | 0% | **63%** | 100% |
| 13 | Circuito Profissional 3/5 | Invictus Gaming TI2 2012 | balanced | rare | 9 | 4/6 | 1582.8 | 60% | 0% | 0% | 0% | **57%** | 100% |
| 14 | Circuito Profissional 4/5 | Team Liquid TI13 2024 | balanced | rare | 10 | 4/6 | 1663.1 | 55% | 0% | 0% | 0% | **49%** | 100% |
| 15 | Circuito Profissional 5/5 | Team Liquid TI7 2017 | farm_late | rare | 12 | 4/6 | 1763.7 | 50% | 0% | 0% | 0% | **49%** | 100% |
| 16 | Circuito Mundial 1/5 | Team Spirit TI10 2021 | early_push | legendary | 12 | 4/6 | 1690.3 | 80% | 0% | 0% | 0% | 3% | **87%** |
| 17 | Circuito Mundial 2/5 | Tundra Esports TI11 2022 | early_push | legendary | 15 | 4/6 | 1774.6 | 70% | 0% | 0% | 0% | 0% | **76%** |
| 18 | Circuito Mundial 3/5 | Evil Geniuses TI5 2015 | gank_mid | legendary | 16 | 4/6 | 1913.8 | 60% | 0% | 0% | 0% | 1% | **59%** |
| 19 | Circuito Mundial 4/5 | Team Yandex Atual 2026 | balanced | legendary | 18 | 4/6 | 1996.8 | 55% | 0% | 0% | 0% | 0% | **51%** |
| 20 | Circuito Mundial 5/5 | Team Liquid TI13 2024 | balanced | legendary | 20 | 4/6 | 2071.7 | 50% | 0% | 0% | 0% | 0% | **53%** |

Recompensas únicas do circuito inteiro: 750 Pontos, 430 Fragmentos e 7 baús.
