# Circuito PvE — simulação r8

Data: 2026-12-03 · jogadores novos: 400 por política · seed: 86 · 300 partidas por etapa e referência (calibração: 300)
Gerado por `python -B tools/pve_sim.py`. Bots de `data/seed/pve_bots.json` (calibração).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| P1 | menor degrau de poder dentro do circuito / medianas por circuito | [0.02, [681, 1079, 1348, 1558, 1913]] | >= 0.02 / crescentes | PASS |
| P2 | jogador novo sem reparo: partidas p/ fechar o Amador (mediana / P90 / fecharam) | [6.0, 8, 1.0] | <= 8 / <= 12 / >= 95% | PASS |
| P3 | maior desvio do alvo (referência do circuito) / novo no fim do Regional | [0.373, 0.053] | <= 0.1 / <= 35% | FAIL |
| P4 | recompensas únicas (Pontos + baús em Pontos) / Pontos de 90 dias | 0.078 | <= 10% | PASS |

## Jogador novo no Circuito Amador

Tempo estimado = 3 min de montagem + 1 min por partida.

| Política | Partidas (mediana) | P90 | Fecharam | Tempo mediano | Tempo P90 |
|---|---|---|---|---|---|
| regra atual, sem reparo | 6.0 | 8 | 100% | 9 min | 11 min |
| D13 puro, sem reparo | 10.0 | 40 | 88% | 13 min | 43 min |
| D13 puro, reparo com os Fragmentos ganhos | 8.0 | 40 | 89% | 11 min | 43 min |

Regra atual: circuitos sem desgaste = [1].

Vitórias por etapa (regra atual, sem reparo):

| Etapa | Partidas | Vitórias | Taxa |
|---|---|---|---|
| 1 | 404 | 400 | 99% |
| 2 | 419 | 400 | 96% |
| 3 | 476 | 400 | 84% |
| 4 | 578 | 400 | 69% |
| 5 | 544 | 400 | 74% |

## Escada

Taxa de vitória de cada deck de referência contra o bot (sem desgaste). Em negrito, a referência do circuito, comparada ao alvo.

| Etapa | Circuito | Bot | Tática | Raridade máx. | Nível | Ini/Comp | Poder | Alvo | jogador novo | deck do 3º dia | deck pronto Comum nv1 | deck pronto até Rara nv10 | deck a 100% nv20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Circuito Amador 1/5 | sem time | early_push | common | 1 | 1/0 | 569.8 | 95% | **99%** | 100% | 100% | 100% | 100% |
| 2 | Circuito Amador 2/5 | sem time | balanced | common | 1 | 1/1 | 644.2 | 93% | **92%** | 98% | 100% | 100% | 100% |
| 3 | Circuito Amador 3/5 | sem time | balanced | common | 1 | 2/1 | 680.6 | 90% | **82%** | 95% | 99% | 100% | 100% |
| 4 | Circuito Amador 4/5 | sem time | farm_late | common | 1 | 2/2 | 701.9 | 88% | **73%** | 86% | 96% | 100% | 100% |
| 5 | Circuito Amador 5/5 | sem time | balanced | common | 1 | 3/2 | 722.4 | 85% | **71%** | 91% | 98% | 100% | 100% |
| 6 | Qualificatória Aberta 1/5 | sem time | early_push | common | 1 | 3/3 | 851.6 | 65% | 74% | **90%** | 99% | 100% | 100% |
| 7 | Qualificatória Aberta 2/5 | sem time | early_push | common | 1 | 3/4 | 896.1 | 60% | 57% | **76%** | 94% | 100% | 100% |
| 8 | Qualificatória Aberta 3/5 | Rising Rage Atual 2026 | balanced | common | 1 | 3/5 | 1079.4 | 55% | 19% | 41% | **72%** | 97% | 100% |
| 9 | Qualificatória Aberta 4/5 | Lindorfitos Atual 2026 | balanced | common | 2 | 4/5 | 1102.4 | 50% | 31% | 58% | **84%** | 98% | 100% |
| 10 | Qualificatória Aberta 5/5 | Red Hot Chilli Pibble Atual 2026 | balanced | common | 3 | 4/5 | 1126.5 | 45% | 29% | 51% | **75%** | 99% | 100% |
| 11 | Qualificatória Regional 1/5 | x5Gaming Atual 2026 | balanced | common | 4 | 4/6 | 1292.9 | 70% | 16% | 34% | **66%** | 96% | 99% |
| 12 | Qualificatória Regional 2/5 | Hokori Atual 2026 | balanced | common | 5 | 4/6 | 1319.8 | 65% | 5% | 18% | **42%** | 87% | 98% |
| 13 | Qualificatória Regional 3/5 | Estar Backs Atual 2026 | balanced | common | 6 | 4/6 | 1347.9 | 60% | 2% | 7% | **29%** | 66% | 94% |
| 14 | Qualificatória Regional 4/5 | Amaru Gaming Atual 2026 | balanced | common | 8 | 4/6 | 1376.1 | 55% | 6% | 16% | **36%** | 86% | 97% |
| 15 | Qualificatória Regional 5/5 | PlayTime Atual 2026 | balanced | common | 10 | 4/6 | 1403.6 | 50% | 5% | 14% | **40%** | 80% | 97% |
| 16 | Tier 1 1/5 | Team Resilience Atual 2026 | balanced | rare | 5 | 4/4 | 1418.9 | 80% | 0% | 3% | 14% | **62%** | 92% |
| 17 | Tier 1 2/5 | Vici Gaming Atual 2026 | balanced | rare | 7 | 4/5 | 1464.0 | 70% | 3% | 10% | 29% | **76%** | 92% |
| 18 | Tier 1 3/5 | GamerLegion Atual 2026 | balanced | rare | 9 | 4/6 | 1558.3 | 60% | 1% | 7% | 23% | **67%** | 94% |
| 19 | Tier 1 4/5 | Aurora Gaming Atual 2026 | gank_mid | rare | 10 | 4/6 | 1590.3 | 55% | 0% | 4% | 16% | **58%** | 86% |
| 20 | Tier 1 5/5 | LGD Gaming Atual 2026 | balanced | rare | 12 | 4/6 | 1640.6 | 50% | 1% | 1% | 14% | **55%** | 89% |
| 21 | The International 1/5 | Team Liquid Atual 2026 | balanced | legendary | 12 | 4/6 | 1808.6 | 80% | 1% | 1% | 10% | 43% | **77%** |
| 22 | The International 2/5 | BetBoom Team Atual 2026 | balanced | legendary | 15 | 4/6 | 1872.1 | 70% | 0% | 2% | 10% | 45% | **78%** |
| 23 | The International 3/5 | Team Yandex Atual 2026 | balanced | legendary | 16 | 4/6 | 1913.1 | 60% | 0% | 1% | 7% | 34% | **69%** |
| 24 | The International 4/5 | PARIVISION Atual 2026 | balanced | legendary | 18 | 4/6 | 1952.4 | 55% | 1% | 2% | 5% | 28% | **69%** |
| 25 | The International 5/5 | Team Spirit Atual 2026 | farm_late | legendary | 20 | 4/6 | 2131.3 | 50% | 0% | 0% | 0% | 2% | **13%** |

Recompensas únicas do circuito inteiro: 925 Pontos, 530 Fragmentos e 8 baús.

## Notas (B-008c1, só medição, 2026-12-03)

Verificação feita pelo mesmo assistente que mudou a ferramenta (não é revisão independente). Liberação: "Sim, libero o c1".

- Os bots são os **provisórios** do B-008b, não calibrados; nada neles, na economia ou na Ranked mudou.
- `tools/pve_sim.py` mudou em dois pontos: o critério "fim do Regional" passou a olhar a etapa 15 (olhava a 10), e uma
  coleção nova que não monta as 5 posições é sorteada de novo.
- **Achado:** 42 de 3.000 contas novas simuladas (1,4%) não montam 5 posições depois do pacote inicial, do baú grátis e
  das dicas (32 sem herói, 10 sem pro); com mais 15 baús, nenhuma. As medições acima excluem esses casos. Não conferido
  na API nem investigada a causa.
- Fora de ±10 p.p. do alvo: etapas 4 a 10, 12 a 14, 16, 24 e 25.

## Adendo: causa da conta nova sem deck (investigação, mesmo dia)

- É consequência de uma decisão registrada na [ECON-r16](ECON-r16.md): o pacote inicial só garante 3 pros e 3 heróis, e
  há 2 pacotes avulsos por janela de 8 h. O dono aceitou que cerca de 10% completem o deck só depois da 1ª janela.
- Medido agora: 20.000 contas no motor, 8,0% sem deck completo no dia 1 (`collector_sim.py`, 1.000 sementes: 7,8%).
  Os 1,4% acima são o recorte que nem 5 pros e 5 heróis tem. Quase todas sobram com 100 Pontos e sem pacote na janela.
- Lido no código, não reproduzido na API nem na tela: sem 5 posições o deck não salva, mas a dica de `collector.tips`
  manda jogar o Amador "com o deck provisório".

**Opção A (liberada: "Sim, faça a A").** Reproduzido na API (`StuckNewPlayerTipTests`): o deck não salva e a dica era
`pve`. Agora `collector.tips` devolve `wait` quando há Pontos mas não há pacote na janela, ou quando não há 5 pros e 5
heróis. Economia sem mudança. Tela não vista no navegador.
