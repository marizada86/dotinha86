# SPEC-DOTA86-003 — Raridade com potencial (M0.4) e simulador de economia (M0.5)

Status: APROVADA r1 (derivada de PLAN-DOTA86-003 r1, aprovado em 2026-11-30)
Escopo: motor e ferramentas offline. Nenhum site, banco, VPS, dependência, commit ou publicação.

## M0.4 — Requisitos

| ID | Requisito |
|----|-----------|
| P1 | Raridades: `common`, `rare`, `epic`, `legendary`, para pro, herói, item e time. Durabilidade de item: 3 / 4 / 5 / 6. |
| P2 | Cada carta tem `required_rarity` nos dados: itens completos pelo custo (≤2.999 comum · 3.000–4.499 rara · 4.500–5.499 épica · ≥5.500 lendária); itens iniciais comum; heróis por curadoria (maioria rara, alguns épica); pros pela edição (atual rara · histórica épica · comemorativa lendária); time épica. |
| P3 | Potencial = 100% − 15% por degrau abaixo do requisito (mínimo 55%). Acima do requisito: 100%. |
| P4 | Herói: o potencial multiplica a curva de PW. Item: multiplica atributos, push e passiva. Time: multiplica o bônus de time e o de tática assinatura. |
| P5 | Pro: teto de nível = 20 − 5 por degrau abaixo do requisito (20/15/10/5). O nível usado no cálculo é o menor entre o nível da carta e o teto. |
| P6 | O lineup informa a raridade de cada carta (pro, herói, time e cada item). |

Critério novo:

| ID | Métrica | Alvo |
|----|---------|------|
| E1 | ~~Mesmo deck com tudo Comum contra o deck a 100%: 15–30%~~ → redefinido (ver Execução) | Deck todo Comum × decks todos Comuns de outros times: 40–60% |

Os critérios existentes (A1–A8, F1–F6) rodam com todas as cartas no requisito (100%).

## M0.5 — Simulador de economia

| ID | Requisito |
|----|-----------|
| S1 | Parâmetros de economia num único módulo (`engine/dota86/economy.py`): recompensas, limite diário, preço e conteúdo dos baús, chances de raridade, valores de desmontar, custo de fusão e de reparo, aberturas diárias (gratuito e assinante), baús iniciais. |
| S2 | `tools/economy_sim.py` simula jogadores por 90 dias: partidas, Pontos e Fragmentos, baús, fusão, reparo (queima primeiro, Fragmentos depois), desmontar, desgaste de durabilidade. Política do jogador: completar um deck-alvo fixo. |
| S3 | Gera relatório em `.atena/evidence/`. |

Critérios:

| ID | Métrica | Alvo |
|----|---------|------|
| E2 | Dias até o 1º deck a 100%, jogador gratuito ativo (mediana) | 30–60 |
| E3 | Assinante em relação ao gratuito | no máximo 20% mais rápido |
| E4 | Saldo de Pontos parados por jogador nos dias 30, 60 e 90 | estável (sem crescer sem parar) |

## Execução r1 (2026-11-30)

Evidências: `.atena/evidence/M0-balance-r5.{md,json}` (motor, 20.000 partidas) e `.atena/evidence/ECON-r1.{md,json}` (economia, 100 jogadores por perfil, 180 dias). 49 testes passam.

### M0.4: raridade e potencial
Implementado conforme P1–P6. Requisitos nos dados: itens completos 18 comum / 9 rara / 16 épica / 5 lendária; heróis 27 rara / 13 épica; pros (todos históricos) épica; times épica.

**Achado e decisões do dono (2026-11-30):** o deck todo Comum tem 63–76% do poder do mesmo deck completo e, no motor determinístico, nunca vencia (−3% de poder → 15% de vitória; −5% → 5%). O alvo original do E1 (15–30%) era incompatível com a própria mecânica. Decisões:
1. **Progressão forte + matchmaking por poder efetivo**: mantém 15% por degrau e o teto de nível; o E1 passa a medir deck Comum contra decks Comuns de outros times (mesma categoria). `effective_power()` adicionado ao motor como base do matchmaking (M2).
2. **Variação de ±10% por duelo, com seed** (revisa D1): `play_match(..., seed=)` rola um fator por lado em cada duelo; o log mostra a rolagem; a mesma seed reproduz a partida. Sem seed o motor segue determinístico (previsões e testes).

Resultado r5: **todos os critérios passam** (A1–A8, F1–F3, F6, E1 = 49%). A variação também resolveu o desequilíbrio entre times com critério: **I1 agora passa** (45–58%; Tundra caiu de 69% para 58%). Deck Comum contra decks completos: ~0% (esperado; a proteção é o matchmaking).

### M0.5: economia
`engine/dota86/economy.py` (parâmetros) e `tools/economy_sim.py`.

| Critério | Valor | Alvo |
|---|---|---|
| E2 dias até o 1º deck a 100% (gratuito ativo, mediana) | **45,5** (P25–P75: 43–50) | 30–60 |
| E3 assinante mais rápido | **16,5%** (38 dias) | ≤ 20% |
| E4 Pontos parados d30/60/90 | 21 / 24 / 19 | estável |
| Casual (5 partidas/dia) | 86 dias | — (cabe numa temporada de 90) |

Parâmetros calibrados: baú 60 Pontos (5 cartas, até 5 por dia); carta avulsa 40 Pontos (até 4 por dia); vitória 30 / derrota 10 Pontos (10 partidas cheias por dia); Fragmentos: vitória 4 (+2 por trono), desmontar 10/30/90/270, fusão 10/30/90, reparo 5 por ponto de durabilidade.

Interpretações feitas para fechar o modelo (aprovadas pelo dono em 2026-11-30):
- **"Mais aberturas diárias" do assinante = baús grátis por dia** (gratuito 1, assinante 2). Como limite de compra ela não tinha efeito, porque ninguém junta Pontos para chegar ao limite.
- **Carta avulsa** (já listada na loja de colecionáveis do plano): cópia Comum de uma carta escolhida. Sem ela o deck não fechava em 180 dias: os itens de requisito Lendário pedem 8 cópias de um item específico.

### Achados
1. **A durabilidade é o maior ralo da economia**: ~23 itens quebram por dia por jogador ativo, e ~11 reparos por dia com Fragmentos, além das queimas. Recomenda-se, no M1, **reparo automático** (com confirmação de custo) para não virar tarefa repetitiva.
2. A simulação assume 50% de vitória (matchmaking por poder) e não simula o mercado entre jogadores.
