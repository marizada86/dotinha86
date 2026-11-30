# Economia — simulação r3

Data: 2026-11-30 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 46.0 | 30–60 | PASS |
| E3 | assinante mais rápido que gratuito (fração) | 0.174 | <= 0.20 | PASS |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [19.8, 20, 20.2] | estável | PASS |
| E5 | itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho) | [0.568, 0.648, 0.08] | ganho >= +0.08 | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 46.0 | 100% | [43, 51] | 71% / 100% / 100% | 20.2 | 303.59 |
| assinante ativo (10 partidas/dia) | 38.0 | 100% | [35, 41] | 83% / 100% / 100% | 18.6 | 405.86 |
| gratuito casual (5 partidas/dia) | 89.5 | 100% | [81, 96] | 58% / 74% / 96% | 15.6 | 132.68 |

Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:

- gratuito ativo (10 partidas/dia): 40% / 65% / 68%
- assinante ativo (10 partidas/dia): 44% / 71% / 78%
- gratuito casual (5 partidas/dia): 29% / 50% / 60%

Forja: ligada, preços {'initial': 0, 'common': 0, 'rare': 0, 'epic': None, 'legendary': None}, até 1 por dia.

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 709.7, 'singles': 107.7, 'fusions': 236.0, 'repair_burn': 1611.3, 'repair_frag': 1990.3, 'dismantled': 1773.6, 'broken': 4302.1, 'forged': 163.6}
- assinante ativo (10 partidas/dia): {'chests': 905.0, 'singles': 85.7, 'fusions': 267.4, 'repair_burn': 2039.7, 'repair_frag': 2585.3, 'dismantled': 2249.9, 'broken': 5410.1, 'forged': 128.0}
- gratuito casual (5 partidas/dia): {'chests': 384.5, 'singles': 146.9, 'fusions': 181.5, 'repair_burn': 939.0, 'repair_frag': 995.4, 'dismantled': 936.8, 'broken': 2367.1, 'forged': 171.8}
