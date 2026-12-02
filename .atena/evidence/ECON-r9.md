# Economia — simulação r9

> **O que muda nesta revisão (PLAN-DOTA86-019 B-003, SPEC-DOTA86-016, 2026-12-01).** Entram as **coleções completas**: 28
> conjuntos do álbum (12 times, 2 edições, 5 posições, 4 atributos, 5 lojas) com **prêmio único em Pontos e Fragmentos**,
> resgatado à mão, e 10 conquistas (só título). O simulador resgata cada prêmio assim que o conjunto fecha. Novos
> critérios: **E9a** (Pontos de prêmio ÷ Pontos de partidas até o dia 90, por perfil, alvo ≤ 5%) e **E9b** (E2–E6 continuam).
> A garantia de raridade do ECON-r8 (40/150) continua ligada; a comparação é com o ECON-r8.
>
> **Calibração do prêmio** (a tabela inicial pagava demais; mesma seed, 100 jogadores, 180 dias; baseline ECON-r8: E2 51,0 ·
> E3 1,545 · E5 +0,054):
>
> | Escala da tabela inicial (20/5 a 160/40) | E2 | E3 | E5 (ganho) | E6 gratuito | E9a ativo / VIP / casual |
> |---|---|---|---|---|---|
> | 1,00 (inicial) | 46,0 | 1,484 | **+0,045 FALHA** | −19,6% | 10,8% / 7,2% / 18,1% |
> | 0,50 | 48,0 | 1,548 | +0,056 | −16,7% | 5,4% / 3,6% / 8,6% |
> | **0,33 (adotada)** | **49,0** | **1,531** | **+0,051** | **−12,2%** | **3,5% / 2,4% / 5,5%** |
> | 0,25 | 49,0 | 1,531 | +0,050 (falha por arredondamento) | −14,3% | 2,7% / 1,8% / 4,2% |
> | tabela intermediária 6/2 a 48/13 | 49,5 | 1,547 | +0,047 FALHA | −17,2% | 3,2% / 2,2% / 5,1% |
>
> **Tabela adotada** (tamanho do conjunto → Pontos e Fragmentos): até 4 cartas, 7 e 2 · até 9, 13 e 3 · até 14, 26 e 7 · até
> 19, 40 e 10 · 20 ou mais, 53 e 13. O catálogo inteiro (28 conjuntos) paga **638 Pontos e 159 Fragmentos** uma vez; no
> simulador todo jogador completa os 28 em menos de 180 dias, então o pagamento total é sempre esse.
>
> **Resultado:** E2–E6, E8a, E8c e E9b passam; **E9a falha só no perfil casual (5,5% contra o alvo de 5%)**; gratuito ativo
> (3,5%) e VIP (2,4%) passam. O E9a é um critério novo deste lote (valor escolhido antes da simulação); a folga que falta
> é de 0,5 ponto percentual.
>
> **Leitura do E5 (atenção).** O ganho da Forja no dia 7 oscila entre +0,045 e +0,056 nas cinco tabelas, **sem tendência
> com o tamanho do prêmio** (1,00 → +0,045; 0,50 → +0,056; 0,33 → +0,051; 0,25 → +0,050): um pouco mais de baús comprados
> muda o caminho do gerador compartilhado e o E5, que já estava em +0,054 antes dos prêmios (ECON-r8) e em +0,055 no
> ECON-r7, mede ruído perto do piso de +0,05. A tabela adotada passa o E5 nesta seed e nas seeds pareadas 86–88, mas não é
> uma margem confiável.

Data: 2026-12-01 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 49.0 | 30–60 | PASS |
| E3 | VIP progride X vezes o gratuito (dias do gratuito ÷ dias do VIP; PLAN-DOTA86-007) | 1.531 | 1.4–1.6 | PASS |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [35.67, 36.1, 37.59] | estável | PASS |
| E5 | itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho); média de 3 seeds | [0.67, 0.721, 0.051] | com Forja >= 0.65 e ganho >= +0.05 (alvo revisto em 2026-11-30; média de 3 seeds desde 2026-12-01) | PASS |
| E6 | dias até o 1º deck: só baús comuns → só temáticos (encurtamento), gratuito e VIP | {'gratuito': [49.0, 55.0, -0.122], 'VIP': [32.0, 33.0, -0.031]} | encurtamento <= 20% (PLAN-DOTA86-012) | PASS |
| E8a | maior sequência de cartas de baú sem Épica+ / sem Lendária (todos os perfis) | [46, 156] | <= 46 / <= 156 | PASS |
| E8c | E2–E6 continuam passando com a garantia ligada | {'E2': True, 'E3': True, 'E4': True, 'E5': True, 'E6': True} | todos PASS | PASS |
| E9a | Pontos de prêmios de coleção até o dia 90 ÷ Pontos de partidas até o dia 90 (por perfil) | {'gratuito ativo (10 partidas/dia)': 0.035, 'VIP ativo (10 partidas/dia)': 0.024, 'gratuito casual (5 partidas/dia)': 0.055} | <= 0.05 | FALHA |
| E9b | E2–E6 continuam passando com os prêmios de coleção ligados | {'E2': True, 'E3': True, 'E4': True, 'E5': True, 'E6': True} | todos PASS | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 49.0 | 100% | [46, 52] | 71% / 100% / 100% | 37.59 | 639.88 |
| VIP ativo (10 partidas/dia) | 32.0 | 100% | [30, 35] | 95% / 100% / 100% | 31.7 | 30712.8 |
| gratuito casual (5 partidas/dia) | 90.0 | 100% | [86, 95] | 56% / 76% / 96% | 30.32 | 221.63 |

Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:

- gratuito ativo (10 partidas/dia): 52% / 71% / 83%
- VIP ativo (10 partidas/dia): 65% / 81% / 91%
- gratuito casual (5 partidas/dia): 44% / 64% / 77%

Sorte acumulada (PLAN-DOTA86-019): cartas de baú por Épica+ e por Lendária, em média (200 000 baús de 7 cartas):

- sem garantia: 12.6 por Épica+, 101.5 por Lendária
- com garantia: 11.9 por Épica+, 79.4 por Lendária
- limites usados: {'epic': 40, 'legendary': 150} (garantia ligada)
- gratuito ativo (10 partidas/dia): garantias usadas por jogador 22.37; maior sequência sem Épica+ 46, sem Lendária 156
- VIP ativo (10 partidas/dia): garantias usadas por jogador 38.75; maior sequência sem Épica+ 46, sem Lendária 156
- gratuito casual (5 partidas/dia): garantias usadas por jogador 12.39; maior sequência sem Épica+ 46, sem Lendária 156

Coleções completas (PLAN-DOTA86-019 B-003): prêmio único, resgatado assim que o conjunto fecha:

- gratuito ativo (10 partidas/dia): 28 coleções por jogador em 180 dias; 638.0 Pontos e 159.0 Fragmentos de prêmio; até o dia 90, 629.6 Pontos (de 18066.8 vindos de partidas)
- VIP ativo (10 partidas/dia): 28 coleções por jogador em 180 dias; 638.0 Pontos e 159.0 Fragmentos de prêmio; até o dia 90, 638.0 Pontos (de 27008.7 vindos de partidas)
- gratuito casual (5 partidas/dia): 27.98 coleções por jogador em 180 dias; 637.6 Pontos e 158.9 Fragmentos de prêmio; até o dia 90, 493.9 Pontos (de 9009.2 vindos de partidas)

Forja: ligada, preços {'initial': 0, 'common': 0, 'rare': 0, 'epic': None, 'legendary': None}, até 1 por dia.

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 725.6, 'singles': 109.7, 'fusions': 224.6, 'repair_burn': 2342.8, 'repair_frag': 2824.1, 'dismantled': 2569.8, 'broken': 5927.3, 'forged': 72.5, 'repair_frag_spent': 62567.3, 'matches': 1800}
- VIP ativo (10 partidas/dia): {'chests': 1218.3, 'singles': 87.6, 'fusions': 312.4, 'repair_burn': 3921.6, 'repair_frag': 1928.9, 'dismantled': 4312.1, 'broken': 6952.7, 'forged': 5.6, 'repair_frag_spent': 39744.4, 'matches': 1800}
- gratuito casual (5 partidas/dia): {'chests': 399.6, 'singles': 147.4, 'fusions': 175.7, 'repair_burn': 1344.7, 'repair_frag': 1580.1, 'dismantled': 1398.8, 'broken': 3381.6, 'forged': 108.0, 'repair_frag_spent': 31934.2, 'matches': 900}
