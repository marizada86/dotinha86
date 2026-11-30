# Economia — simulação r2

Data: 2026-11-30 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 47.0 | 30–60 | PASS |
| E3 | assinante mais rápido que gratuito (fração) | 0.213 | <= 0.20 | FALHA |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [17.6, 19.2, 18.6] | estável | PASS |
| E5 | itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho) | [0.568, 0.672, 0.104] | ganho >= +0.08 | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 47.0 | 100% | [43, 51] | 72% / 100% / 100% | 18.6 | 278.73 |
| assinante ativo (10 partidas/dia) | 37.0 | 100% | [35, 40] | 85% / 100% / 100% | 19 | 427.77 |
| gratuito casual (5 partidas/dia) | 86.5 | 100% | [80, 95] | 58% / 76% / 97% | 20 | 167.09 |

Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:

- gratuito ativo (10 partidas/dia): 42% / 67% / 67%
- assinante ativo (10 partidas/dia): 48% / 72% / 80%
- gratuito casual (5 partidas/dia): 33% / 54% / 59%

Forja: ligada, preços {'initial': 0, 'common': 0, 'rare': 0, 'epic': None, 'legendary': None}, até 2 por dia.

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 709.2, 'singles': 109.5, 'fusions': 239.1, 'repair_burn': 1619.1, 'repair_frag': 1985.9, 'dismantled': 1773.9, 'broken': 4455.6, 'forged': 322.7}
- assinante ativo (10 partidas/dia): {'chests': 907.8, 'singles': 82.0, 'fusions': 263.0, 'repair_burn': 2033.7, 'repair_frag': 2651.5, 'dismantled': 2271.6, 'broken': 5596.2, 'forged': 243.0}
- gratuito casual (5 partidas/dia): {'chests': 389.2, 'singles': 139.9, 'fusions': 176.1, 'repair_burn': 954.4, 'repair_frag': 1023.8, 'dismantled': 949.9, 'broken': 2572.7, 'forged': 335.6}
