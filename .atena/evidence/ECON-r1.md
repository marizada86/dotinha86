# Economia — simulação r1

Data: 2026-11-30 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 45.5 | 30–60 | PASS |
| E3 | assinante mais rápido que gratuito (fração) | 0.165 | <= 0.20 | PASS |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [21.4, 24.4, 18.8] | estável | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 45.5 | 100% | [43, 50] | 71% / 99% / 100% | 18.8 | 296.3 |
| assinante ativo (10 partidas/dia) | 38.0 | 100% | [35, 41] | 84% / 100% / 100% | 20.8 | 366.19 |
| gratuito casual (5 partidas/dia) | 86.0 | 100% | [80, 92] | 57% / 76% / 97% | 18.4 | 161.3 |

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 714.7, 'singles': 103.5, 'fusions': 235.7, 'repair_burn': 1583.1, 'repair_frag': 2009.9, 'dismantled': 1787.6, 'broken': 4168.8}
- assinante ativo (10 partidas/dia): {'chests': 906.2, 'singles': 85.7, 'fusions': 266.2, 'repair_burn': 2014.6, 'repair_frag': 2615.8, 'dismantled': 2265.2, 'broken': 5315.0}
- gratuito casual (5 partidas/dia): {'chests': 392.4, 'singles': 136.1, 'fusions': 175.5, 'repair_burn': 889.6, 'repair_frag': 1027.5, 'dismantled': 962.0, 'broken': 2244.7}
