# Economia — simulação r6

> **O que muda nesta revisão (PLAN-DOTA86-013, 2026-12-01).** A conta nova ganha o **kit do colecionador** (160 Pontos e
> 10 Fragmentos) e o pacote inicial passa a ser aleatório. O kit entra no saldo inicial da simulação. E1–E6 seguem
> passando. O E7 virou E7′ (deck completo no dia 1 em 100% das seeds): `tools/collector_sim.py`, resultado em
> `ECON-r6-collector.json` e no K-DOTA86-013.

Data: 2026-12-01 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 51.5 | 30–60 | PASS |
| E3 | VIP progride X vezes o gratuito (dias do gratuito ÷ dias do VIP; PLAN-DOTA86-007) | 1.585 | 1.4–1.6 | PASS |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [19.2, 21.8, 17.6] | estável | PASS |
| E5 | itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho) | [0.658, 0.721, 0.063] | com Forja >= 0.65 e ganho >= +0.05 (alvo revisto em 2026-11-30) | PASS |
| E6 | dias até o 1º deck: só baús comuns → só temáticos (encurtamento), gratuito e VIP | {'gratuito': [51.5, 57.0, -0.107], 'VIP': [32.5, 33.0, -0.015]} | encurtamento <= 20% (PLAN-DOTA86-012) | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 51.5 | 100% | [47, 55] | 70% / 100% / 100% | 17.6 | 555.3 |
| VIP ativo (10 partidas/dia) | 32.5 | 100% | [31, 34] | 94% / 100% / 100% | 23.7 | 27302.1 |
| gratuito casual (5 partidas/dia) | 97.0 | 100% | [91, 105] | 54% / 72% / 92% | 12.6 | 136.34 |

Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:

- gratuito ativo (10 partidas/dia): 52% / 72% / 83%
- VIP ativo (10 partidas/dia): 64% / 81% / 90%
- gratuito casual (5 partidas/dia): 43% / 63% / 76%

Forja: ligada, preços {'initial': 0, 'common': 0, 'rare': 0, 'epic': None, 'legendary': None}, até 1 por dia.

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 711.9, 'singles': 112.7, 'fusions': 223.0, 'repair_burn': 2308.9, 'repair_frag': 2727.7, 'dismantled': 2515.3, 'broken': 5791.5, 'forged': 84.8}
- VIP ativo (10 partidas/dia): {'chests': 1207.7, 'singles': 89.4, 'fusions': 313.2, 'repair_burn': 3873.3, 'repair_frag': 2080.7, 'dismantled': 4287.0, 'broken': 7063.1, 'forged': 5.6}
- gratuito casual (5 partidas/dia): {'chests': 386.7, 'singles': 151.5, 'fusions': 176.8, 'repair_burn': 1318.3, 'repair_frag': 1405.2, 'dismantled': 1344.2, 'broken': 3179.8, 'forged': 126.5}
