# Economia — simulação r7

> **O que muda nesta revisão (PLAN-DOTA86-017, 2026-12-01).** A durabilidade máxima de cada item passa a ser
> sorteada na faixa da raridade (Comum 2–4, Rara 3–5, Épica 4–6, Lendária 5–7; 25/50/25), a Forja fica no meio e a
> fusão tem piso. O **E5 passa a ser a média de 3 seeds pareadas** (86, 87, 88; rodadas de 14 dias nos dois lados),
> decisão do dono em 2026-12-01. A comparação com o máximo fixo (ECON-r6) em 3 seeds está em `DUR-r3.md`.

Data: 2026-12-01 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 51.0 | 30–60 | PASS |
| E3 | VIP progride X vezes o gratuito (dias do gratuito ÷ dias do VIP; PLAN-DOTA86-007) | 1.545 | 1.4–1.6 | PASS |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [18.2, 18.6, 21.2] | estável | PASS |
| E5 | itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho); média de 3 seeds | [0.669, 0.724, 0.055] | com Forja >= 0.65 e ganho >= +0.05 (alvo revisto em 2026-11-30; média de 3 seeds desde 2026-12-01) | PASS |
| E6 | dias até o 1º deck: só baús comuns → só temáticos (encurtamento), gratuito e VIP | {'gratuito': [51.0, 59.0, -0.157], 'VIP': [33.0, 33.0, 0.0]} | encurtamento <= 20% (PLAN-DOTA86-012) | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 51.0 | 100% | [49, 56] | 69% / 100% / 100% | 21.2 | 579 |
| VIP ativo (10 partidas/dia) | 33.0 | 100% | [31, 36] | 93% / 100% / 100% | 25.5 | 26839.88 |
| gratuito casual (5 partidas/dia) | 97.0 | 100% | [91, 104] | 54% / 72% / 92% | 13.8 | 137.57 |

Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:

- gratuito ativo (10 partidas/dia): 52% / 72% / 82%
- VIP ativo (10 partidas/dia): 65% / 80% / 90%
- gratuito casual (5 partidas/dia): 44% / 63% / 75%

Forja: ligada, preços {'initial': 0, 'common': 0, 'rare': 0, 'epic': None, 'legendary': None}, até 1 por dia.

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 711.4, 'singles': 114.2, 'fusions': 225.5, 'repair_burn': 2305, 'repair_frag': 2682.4, 'dismantled': 2516.3, 'broken': 5748.9, 'forged': 85.5, 'repair_frag_spent': 59110.6, 'matches': 1800}
- VIP ativo (10 partidas/dia): {'chests': 1208.0, 'singles': 89.2, 'fusions': 313.7, 'repair_burn': 3898.5, 'repair_frag': 1969.8, 'dismantled': 4262.9, 'broken': 6953.7, 'forged': 5.3, 'repair_frag_spent': 40559.7, 'matches': 1800}
- gratuito casual (5 partidas/dia): {'chests': 386.9, 'singles': 149.8, 'fusions': 178.7, 'repair_burn': 1320.7, 'repair_frag': 1439.3, 'dismantled': 1340.0, 'broken': 3210.6, 'forged': 123.6, 'repair_frag_spent': 29083.6, 'matches': 900}
