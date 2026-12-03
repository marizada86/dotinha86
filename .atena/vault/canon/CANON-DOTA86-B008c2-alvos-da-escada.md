---
id: CANON-DOTA86-B008c2-alvos
title: B-008c2 · alvos de vitória das 25 etapas (E5)
status: APROVADO (2026-12-03, "Sim, aprovo e libero": E5-1, E5-2 e E5-3 como recomendado; calibração dos bots liberada)
base: PLAN-DOTA86-032 §5 (B-008), SPEC-DOTA86-033, PVE-r8, engine/dota86/pve.py
---

# Alvos de vitória da escada

**Alvo** = em quantas de cada 100 partidas o deck de referência vence o bot da etapa (sem desgaste). Tolerância da
conferência (P3): ±10 pontos. "Tentativas" = média até vencer (100 ÷ alvo), só para quem tem o deck de referência.

Decks de referência: **novo** (pacote inicial), **3º dia** (mais 15 baús), **Comum 1** (deck pronto Comum, nível 1),
**Rara 10** (até Rara, nível 10), **completo** (100%, nível 20).

| Etapa | Circuito | Referência | Hoje (PVE-r8) | Alvo proposto | Tentativas |
|---|---|---|---|---|---|
| 1 | Amador 1/5 | novo | 99 | 95 | 1,1 |
| 2 | Amador 2/5 | novo | 92 | 93 | 1,1 |
| 3 | Amador 3/5 | novo | 82 | 90 | 1,1 |
| 4 | Amador 4/5 | novo | **73** | 88 | 1,1 |
| 5 | Amador 5/5 | novo | **71** | 85 | 1,2 |
| 6 | Qual. Aberta 1/5 | 3º dia | **90** | 65 | 1,5 |
| 7 | Qual. Aberta 2/5 | 3º dia | **76** | 60 | 1,7 |
| 8 | Qual. Aberta 3/5 | Comum 1 | **72** | 55 | 1,8 |
| 9 | Qual. Aberta 4/5 | Comum 1 | **84** | 50 | 2,0 |
| 10 | Qual. Aberta 5/5 | Comum 1 | **75** | 45 | 2,2 |
| 11 | Qual. Regional 1/5 | Comum 1 | 66 | 70 | 1,4 |
| 12 | Qual. Regional 2/5 | Comum 1 | **42** | 65 | 1,5 |
| 13 | Qual. Regional 3/5 | Comum 1 | **29** | 60 | 1,7 |
| 14 | Qual. Regional 4/5 | Comum 1 | **36** | 55 | 1,8 |
| 15 | Qual. Regional 5/5 | Comum 1 | 40 | 50 | 2,0 |
| 16 | Tier 1 1/5 | Rara 10 | **62** | 80 | 1,3 |
| 17 | Tier 1 2/5 | Rara 10 | 76 | 70 | 1,4 |
| 18 | Tier 1 3/5 | Rara 10 | 67 | 60 | 1,7 |
| 19 | Tier 1 4/5 | Rara 10 | 58 | 55 | 1,8 |
| 20 | Tier 1 5/5 | Rara 10 | 55 | 50 | 2,0 |
| 21 | The International 1/5 | completo | 77 | 80 | 1,3 |
| 22 | The International 2/5 | completo | 78 | 70 | 1,4 |
| 23 | The International 3/5 | completo | 69 | 60 | 1,7 |
| 24 | The International 4/5 | completo | **69** | 55 | 1,8 |
| 25 | The International 5/5 | completo | **13** | 50 | 2,0 |

Em negrito: fora da tolerância hoje. Os alvos propostos são **os que já estão no código** (marcados lá como provisórios);
aprovar é torná-los definitivos.

## O que significa para quem joga
- Amador: quase só vitórias; um jogador novo fecha em poucas partidas (P2: mediana ≤ 8).
- Cada circuito depois começa mais fácil e fecha em 45–50%.
- **Degrau da etapa 7 para a 8:** a referência muda do deck do 3º dia para o deck Comum 1. Quem continua com o deck do
  3º dia deve cair para bem menos que os 55% (hoje: 76% na 7 e 41% na 8, com o bot da 8 ainda fácil). É onde o jogo
  passa a pedir evolução do deck.
- O jogador novo continua vencendo no máximo 35% no fim da Qualificatória Regional (P3).
- Muda em relação à escada de 20 etapas: o muro de 20% aceito na antiga etapa 7 não existe nesta tabela.

## Decisões
| Id | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| E5-1 | Alvos | os da tabela | mudar etapas específicas |
| E5-2 | Muro proposital em alguma etapa | nenhum até o playtest | repetir um muro (ex.: etapa 8 em 20–30%) |
| E5-3 | Se a busca de bots (mesma configuração, outra semente) não alcançar o alvo | permitir mudar nível e itens do bot da etapa, registrando cada mudança | aceitar o desvio e registrar |

## Limites
- São simulações com decks de referência, não com pessoas; diversão e dificuldade percebida só no playtest M1.4.
- Não está conferido que todos os alvos sejam alcançáveis, em especial o da etapa 25.
- Escala do índice de força, faixas da Ranked e defesas vêm depois da calibração e não entram nesta aprovação.

## Emenda de 2026-12-03 ("Sim, aprovo a opção A"): etapas 11 a 15
Alvos passam de 70/65/60/55/50 para **45/40/35/30/25** (deck Comum nível 1). Motivo: com a mesma referência da etapa 10
(45%), o alvo antigo obrigava os bots da Regional a serem mais fracos que os da Aberta (PVE-r9-calibracao-parcial).
Onde a tabela acima divergir, vale esta emenda.
