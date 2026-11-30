# Economia — simulação r4

Data: 2026-11-30 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 52.0 | 30–60 | PASS |
| E3 | VIP progride X vezes o gratuito (dias do gratuito ÷ dias do VIP; PLAN-DOTA86-007) | 1.552 | 1.4–1.6 | PASS |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [20.4, 19.2, 18.2] | estável | PASS |
| E5 | itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho) | [0.623, 0.689, 0.066] | com Forja >= 0.65 e ganho >= +0.05 (alvo revisto em 2026-11-30) | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 52.0 | 100% | [49, 56] | 68% / 100% / 100% | 18.2 | 588.03 |
| VIP ativo (10 partidas/dia) | 33.5 | 100% | [32, 37] | 92% / 100% / 100% | 24 | 26350.62 |
| gratuito casual (5 partidas/dia) | 98.0 | 100% | [91, 104] | 53% / 72% / 91% | 11.4 | 124.75 |

Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:

- gratuito ativo (10 partidas/dia): 44% / 69% / 83%
- VIP ativo (10 partidas/dia): 60% / 79% / 90%
- gratuito casual (5 partidas/dia): 33% / 56% / 72%

Forja: ligada, preços {'initial': 0, 'common': 0, 'rare': 0, 'epic': None, 'legendary': None}, até 1 por dia.

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 708.4, 'singles': 111.9, 'fusions': 225.5, 'repair_burn': 2297.7, 'repair_frag': 2709.9, 'dismantled': 2501.0, 'broken': 5769.7, 'forged': 83.7}
- VIP ativo (10 partidas/dia): {'chests': 1204.9, 'singles': 88.8, 'fusions': 311.7, 'repair_burn': 3891.8, 'repair_frag': 2066.2, 'dismantled': 4250.0, 'broken': 7043.4, 'forged': 6.2}
- gratuito casual (5 partidas/dia): {'chests': 383.8, 'singles': 147.9, 'fusions': 176.1, 'repair_burn': 1313.1, 'repair_frag': 1408.7, 'dismantled': 1326.1, 'broken': 3179.8, 'forged': 125.6}
