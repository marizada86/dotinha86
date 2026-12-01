# Economia — simulação r5

> **O que muda nesta revisão (PLAN-DOTA86-012, 2026-12-01).** A conta começa sem cartas e abre o pacote inicial de
> **5 baús** (antes eram 3). Há um modo novo, "só baús temáticos", e o critério **E6**. Preço do baú temático:
> **80 Pontos**. A 100 Pontos, comprar só temáticos deixava o gratuito 25% mais lento (era armadilha); a 80 fica
> neutro: gratuito −9,6% (mais lento), VIP +2,9% (mais rápido), dentro do limite de 20%. O E7 (pacote monta deck em
> 100% das seeds) está em `tests/test_chests.py`. Comando: `python -B tools/economy_sim.py --rev 5`.
> O modelo do baú temático na simulação escolhe o tipo com mais faltas no deck-alvo (pro, herói ou item completo).
> O Baú de Posição não é simulado à parte, porque é um recorte de pros e heróis.


Data: 2026-12-01 · jogadores por perfil: 100 · dias: 180 · seed: 86
Gerado por `python -B tools/economy_sim.py`. Matchmaking por poder assumido (50% de vitória).

| Critério | Métrica | Valor | Alvo | Resultado |
|---|---|---|---|---|
| E2 | mediana de dias até o 1º deck a 100% (gratuito ativo) | 52.0 | 30–60 | PASS |
| E3 | VIP progride X vezes o gratuito (dias do gratuito ÷ dias do VIP; PLAN-DOTA86-007) | 1.529 | 1.4–1.6 | PASS |
| E4 | Pontos parados (gratuito ativo) nos dias 30/60/90 | [20.8, 22.2, 19.4] | estável | PASS |
| E5 | itens do deck-alvo utilizáveis no dia 7, gratuito ativo: sem Forja → com Forja (ganho) | [0.642, 0.705, 0.063] | com Forja >= 0.65 e ganho >= +0.05 (alvo revisto em 2026-11-30) | PASS |
| E6 | dias até o 1º deck: só baús comuns → só temáticos (encurtamento), gratuito e VIP | {'gratuito': [52.0, 57.0, -0.096], 'VIP': [34.0, 33.0, 0.029]} | encurtamento <= 20% (PLAN-DOTA86-012) | PASS |

| Perfil | Mediana (dias) | Completaram | P25–P75 | Progresso d30 / d60 / d90 | Pontos d90 | Fragmentos d90 |
|---|---|---|---|---|---|---|
| gratuito ativo (10 partidas/dia) | 52.0 | 100% | [48, 55] | 68% / 100% / 100% | 19.4 | 616.54 |
| VIP ativo (10 partidas/dia) | 34.0 | 100% | [32, 36] | 92% / 100% / 100% | 24.8 | 26745.43 |
| gratuito casual (5 partidas/dia) | 96.5 | 100% | [92, 104] | 54% / 72% / 91% | 13.2 | 127.81 |

Itens do deck-alvo utilizáveis (qualquer raridade, durabilidade > 0) nos dias 3 / 7 / 14:

- gratuito ativo (10 partidas/dia): 47% / 70% / 82%
- VIP ativo (10 partidas/dia): 63% / 80% / 90%
- gratuito casual (5 partidas/dia): 38% / 60% / 74%

Forja: ligada, preços {'initial': 0, 'common': 0, 'rare': 0, 'epic': None, 'legendary': None}, até 1 por dia.

Médias por jogador no período:

- gratuito ativo (10 partidas/dia): {'chests': 708.8, 'singles': 112.9, 'fusions': 224.3, 'repair_burn': 2298.5, 'repair_frag': 2704.1, 'dismantled': 2504.4, 'broken': 5763.0, 'forged': 85.4}
- VIP ativo (10 partidas/dia): {'chests': 1205.8, 'singles': 89.0, 'fusions': 313.9, 'repair_burn': 3880.8, 'repair_frag': 2066.8, 'dismantled': 4265.2, 'broken': 7058.1, 'forged': 6.2}
- gratuito casual (5 partidas/dia): {'chests': 385.5, 'singles': 148.7, 'fusions': 177.3, 'repair_burn': 1309.5, 'repair_frag': 1422.1, 'dismantled': 1342.0, 'broken': 3189.2, 'forged': 124.9}
