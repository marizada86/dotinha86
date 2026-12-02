# Economia — simulação r8

> **O que muda nesta revisão (PLAN-DOTA86-019 B-002, SPEC-DOTA86-016, 2026-12-01).** Entra a **sorte acumulada**:
> dois contadores por conta (cartas de baú desde a última Épica+ e desde a última Lendária); passou do limite
> (**40** e **150**, valores iniciais), a próxima Épica (ou Lendária) vira a **1ª carta do próximo baú**, nunca uma carta
> do meio. Contam os baús comum, grátis, temático e de recompensa do circuito; o pacote inicial, a carta avulsa e a Forja
> não contam. Gratuito e VIP iguais. Novos critérios: **E8a** (teto da sequência sem Épica+/Lendária), **E8b** (a garantia
> só na 1ª carta; coberto por `tests/test_pity.py` e `PityTests`, não pela simulação) e **E8c** (E2–E6 continuam).
>
> **Comparação pareada** (mesma seed, mesmo gerador: a garantia só troca a raridade depois do sorteio): com a garantia
> **desligada** (`--pity off`) a simulação reproduz o **ECON-r7 inteiro** (E2 51,0; E3 1,545; E4 18,2/18,6/21,2; E5
> 0,669 → 0,724; E6 −15,7%), e a maior sequência sem Épica+ chega a **136** cartas e sem Lendária a **914**. Com 40/150:
> **46 e 156** (o teto previsto), E2 e E3 iguais, E5 vai a 0,664 → 0,718 (ganho **+0,054**, perto do piso de +0,05) e E6
> continua passando. Em média a Lendária passa de uma a cada ~101 cartas para ~79; a Épica+ quase não muda (12,6 → 11,9).
> A garantia, portanto, **corta o azar extremo** sem acelerar quem tem sorte normal.
>
> **Limites testados na calibração (60 000 baús):** 30/120 → Lendária a cada ~72 cartas; 25/100 → ~65; 50/200 → ~87.
> Fica **40/150** (o plano da D2): o menor efeito na economia que ainda limita o azar. Revisar depois do playtest M1.4.

Data: 2026-12-01 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 51.0 | 30–60 | PASS |
| E3 | VIP progride X vezes o gratuito (dias do gratuito ÷ dias do VIP; PLAN-DOTA86-007) | 1.545 | 1.4–1.6 | PASS |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [16.4, 22, 20] | estável | PASS |
| E5 | itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho); média de 3 seeds | [0.664, 0.718, 0.054] | com Forja >= 0.65 e ganho >= +0.05 (alvo revisto em 2026-11-30; média de 3 seeds desde 2026-12-01) | PASS |
| E6 | dias até o 1º deck: só baús comuns → só temáticos (encurtamento), gratuito e VIP | {'gratuito': [51.0, 58.0, -0.137], 'VIP': [33.0, 32.0, 0.03]} | encurtamento <= 20% (PLAN-DOTA86-012) | PASS |
| E8a | maior sequência de cartas de baú sem Épica+ / sem Lendária (todos os perfis) | [46, 156] | <= 46 / <= 156 | PASS |
| E8c | E2–E6 continuam passando com a garantia ligada | {'E2': True, 'E3': True, 'E4': True, 'E5': True, 'E6': True} | todos PASS | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 51.0 | 100% | [48, 54] | 69% / 100% / 100% | 20 | 665.38 |
| VIP ativo (10 partidas/dia) | 33.0 | 100% | [31, 35] | 93% / 100% / 100% | 24.2 | 28966.08 |
| gratuito casual (5 partidas/dia) | 95.5 | 100% | [91, 102] | 55% / 73% / 93% | 13.8 | 145.37 |

Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:

- gratuito ativo (10 partidas/dia): 54% / 72% / 84%
- VIP ativo (10 partidas/dia): 65% / 80% / 91%
- gratuito casual (5 partidas/dia): 45% / 63% / 75%

Sorte acumulada (PLAN-DOTA86-019): cartas de baú por Épica+ e por Lendária, em média (200 000 baús de 7 cartas):

- sem garantia: 12.6 por Épica+, 101.5 por Lendária
- com garantia: 11.9 por Épica+, 79.4 por Lendária
- limites usados: {'epic': 40, 'legendary': 150} (garantia ligada)
- gratuito ativo (10 partidas/dia): garantias usadas por jogador 22.42; maior sequência sem Épica+ 46, sem Lendária 156
- VIP ativo (10 partidas/dia): garantias usadas por jogador 38.07; maior sequência sem Épica+ 46, sem Lendária 156
- gratuito casual (5 partidas/dia): garantias usadas por jogador 11.38; maior sequência sem Épica+ 46, sem Lendária 156

Forja: ligada, preços {'initial': 0, 'common': 0, 'rare': 0, 'epic': None, 'legendary': None}, até 1 por dia.

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 711.9, 'singles': 112.9, 'fusions': 226.0, 'repair_burn': 2291.8, 'repair_frag': 2788.7, 'dismantled': 2529.1, 'broken': 5846.1, 'forged': 75.4, 'repair_frag_spent': 61329.4, 'matches': 1800}
- VIP ativo (10 partidas/dia): {'chests': 1208.5, 'singles': 89.5, 'fusions': 312.2, 'repair_burn': 3879.1, 'repair_frag': 1966.0, 'dismantled': 4288.2, 'broken': 6951.5, 'forged': 5.4, 'repair_frag_spent': 40405.3, 'matches': 1800}
- gratuito casual (5 partidas/dia): {'chests': 385.8, 'singles': 152.0, 'fusions': 174.2, 'repair_burn': 1320.0, 'repair_frag': 1471.1, 'dismantled': 1340.0, 'broken': 3236.7, 'forged': 118.9, 'repair_frag_spent': 29912.3, 'matches': 900}
