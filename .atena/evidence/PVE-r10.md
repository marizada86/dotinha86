# Circuito PvE — simulação r10

Data: 2026-12-03 · jogadores novos: 400 por política · seed: 86 · 300 partidas por etapa e referência (calibração: 300)
Gerado por `python -B tools/pve_sim.py`. Bots de `data/seed/pve_bots.json` (calibração).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| P1 | menor degrau de poder dentro do circuito / medianas por circuito | [0.021, [662, 1122, 1282, 1509, 1547]] | >= 0.02 / crescentes | PASS |
| P2 | jogador novo sem reparo: partidas p/ fechar o Amador (mediana / P90 / fecharam) | [5.0, 7, 1.0] | <= 8 / <= 12 / >= 95% | PASS |
| P3 | maior desvio do alvo (referência do circuito) / novo no fim do Regional | [0.087, 0.04] | <= 0.1 / <= 35% | PASS |
| P4 | recompensas únicas (Pontos + baús em Pontos) / Pontos de 90 dias | 0.078 | <= 10% | PASS |

## Jogador novo no Circuito Amador

Tempo estimado = 3 min de montagem + 1 min por partida.

| Política | Partidas (mediana) | P90 | Fecharam | Tempo mediano | Tempo P90 |
|---|---|---|---|---|---|
| regra atual, sem reparo | 5.0 | 7 | 100% | 8 min | 10 min |
| D13 puro, sem reparo | 7.0 | 28 | 95% | 10 min | 31 min |
| D13 puro, reparo com os Fragmentos ganhos | 6.0 | 24 | 96% | 9 min | 27 min |

Regra atual: circuitos sem desgaste = [1].

Vitórias por etapa (regra atual, sem reparo):

| Etapa | Partidas | Vitórias | Taxa |
|---|---|---|---|
| 1 | 425 | 400 | 94% |
| 2 | 430 | 400 | 93% |
| 3 | 442 | 400 | 90% |
| 4 | 462 | 400 | 87% |
| 5 | 500 | 400 | 80% |

## Escada

Taxa de vitória de cada deck de referência contra o bot (sem desgaste). Em negrito, a referência do circuito, comparada ao alvo.

| Etapa | Circuito | Bot | Tática | Raridade máx. | Nível | Ini/Comp | Poder | Alvo | jogador novo | deck do 3º dia | deck pronto Comum nv1 | deck pronto até Rara nv10 | deck a 100% nv20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Circuito Amador 1/5 | sem time | farm_late | common | 1 | 1/0 | 593.4 | 95% | **95%** | 99% | 100% | 100% | 100% |
| 2 | Circuito Amador 2/5 | sem time | gank_mid | common | 1 | 1/1 | 619.0 | 93% | **91%** | 97% | 100% | 100% | 100% |
| 3 | Circuito Amador 3/5 | sem time | farm_late | common | 1 | 2/1 | 661.7 | 90% | **88%** | 96% | 99% | 100% | 100% |
| 4 | Circuito Amador 4/5 | sem time | gank_mid | common | 1 | 2/2 | 679.8 | 88% | **83%** | 94% | 98% | 100% | 100% |
| 5 | Circuito Amador 5/5 | sem time | balanced | common | 1 | 3/2 | 714.3 | 85% | **76%** | 92% | 98% | 100% | 100% |
| 6 | Qualificatória Aberta 1/5 | sem time | balanced | common | 1 | 3/3 | 919.8 | 65% | 37% | **60%** | 87% | 100% | 100% |
| 7 | Qualificatória Aberta 2/5 | sem time | gank_mid | common | 1 | 3/4 | 951.2 | 60% | 32% | **59%** | 85% | 99% | 100% |
| 8 | Qualificatória Aberta 3/5 | Rising Rage Atual 2026 | balanced | common | 1 | 3/5 | 1121.7 | 55% | 9% | 26% | **58%** | 94% | 99% |
| 9 | Qualificatória Aberta 4/5 | Lindorfitos Atual 2026 | balanced | common | 2 | 4/5 | 1197.7 | 50% | 10% | 21% | **53%** | 90% | 99% |
| 10 | Qualificatória Aberta 5/5 | Red Hot Chilli Pibble Atual 2026 | balanced | common | 3 | 4/5 | 1230.4 | 45% | 7% | 18% | **43%** | 90% | 99% |
| 11 | Qualificatória Regional 1/5 | x5Gaming Atual 2026 | balanced | common | 1 | 4/3 | 1175.7 | 45% | 7% | 18% | **48%** | 92% | 99% |
| 12 | Qualificatória Regional 2/5 | Hokori Atual 2026 | balanced | common | 1 | 4/5 | 1238.1 | 40% | 8% | 20% | **43%** | 90% | 99% |
| 13 | Qualificatória Regional 3/5 | Estar Backs Atual 2026 | balanced | common | 7 | 4/6 | 1281.8 | 35% | 5% | 12% | **41%** | 84% | 97% |
| 14 | Qualificatória Regional 4/5 | Amaru Gaming Atual 2026 | balanced | common | 1 | 4/6 | 1313.3 | 30% | 4% | 10% | **33%** | 76% | 96% |
| 15 | Qualificatória Regional 5/5 | PlayTime Atual 2026 | balanced | common | 7 | 4/6 | 1387.5 | 25% | 4% | 10% | **30%** | 78% | 96% |
| 16 | Tier 1 1/5 | Team Resilience Atual 2026 | balanced | rare | 6 | 4/0 | 1227.2 | 80% | 2% | 10% | 33% | **85%** | 97% |
| 17 | Tier 1 2/5 | Vici Gaming Atual 2026 | balanced | rare | 11 | 4/4 | 1466.3 | 70% | 3% | 8% | 24% | **72%** | 91% |
| 18 | Tier 1 3/5 | GamerLegion Atual 2026 | balanced | rare | 9 | 4/5 | 1509.3 | 60% | 1% | 5% | 19% | **56%** | 91% |
| 19 | Tier 1 4/5 | Aurora Gaming Atual 2026 | gank_mid | rare | 16 | 4/5 | 1558.8 | 55% | 0% | 3% | 12% | **57%** | 84% |
| 20 | Tier 1 5/5 | LGD Gaming Atual 2026 | balanced | rare | 12 | 4/6 | 1672.5 | 50% | 1% | 1% | 12% | **51%** | 86% |
| 21 | The International 1/5 | Team Liquid Atual 2026 | balanced | legendary | 10 | 2/3 | 1396.6 | 80% | 1% | 2% | 12% | 52% | **85%** |
| 22 | The International 2/5 | BetBoom Team Atual 2026 | balanced | legendary | 6 | 2/3 | 1438.6 | 70% | 1% | 2% | 7% | 38% | **72%** |
| 23 | The International 3/5 | Team Yandex Atual 2026 | balanced | legendary | 20 | 2/3 | 1546.8 | 60% | 0% | 1% | 5% | 27% | **66%** |
| 24 | The International 4/5 | PARIVISION Atual 2026 | balanced | legendary | 20 | 4/1 | 1579.4 | 55% | 0% | 0% | 3% | 22% | **57%** |
| 25 | The International 5/5 | Team Spirit Atual 2026 | farm_late | legendary | 1 | 2/5 | 1619.9 | 50% | 0% | 0% | 1% | 15% | **43%** |

Recompensas únicas do circuito inteiro: 925 Pontos, 530 Fragmentos e 8 baús.

## Notas (B-008c2, SPEC-038)
Feito pelo mesmo assistente que calibrou (não é revisão independente).

- P1 a P4 passam. Maior desvio do alvo: 8,7 p.p.; jogador novo no fim da Regional: 4%.
- Etapas 1–10: `pve_sim.py --calibrate` (só a semente). Etapas 11–25: busca de nível e itens (E5-3), com scripts
  temporários; **o `--calibrate` do repositório não reproduz essas etapas** (para na Regional).
- Alvos de 11–15 pela emenda do canon (45/40/35/30/25). Nível e itens de cada etapa: colunas "Nível" e "Ini/Comp".
- O poder não cresce de um circuito para o outro em toda etapa: 11 < 10, 16 < 15 e 21 < 20 (o critério olha medianas).
- Alguns bots ficaram com nível irregular entre etapas (ex.: 25 no nível 1).
- Testes: motor 204 OK; 11 checagens do web OK. **API não testada** (Docker desligado).
- Não feito: escala do índice, ranking, faixas, reindex das defesas, nota de patch, pacote.

## Depois, com o Docker ligado (mesmo dia)
- API: 382 testes, OK (1 pulado).
- Tela: Modo Carreira a 1440 px com conta playtester local (etapa 8): circuitos, times, níveis e poder dos bots novos
  aparecem. Nenhuma partida jogada contra os bots novos na tela; 390 px não visto.
