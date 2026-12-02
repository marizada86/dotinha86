---
id: PLAN-DOTA86-014
title: DOTA86+ em pacotes de 3, 6 e 12 meses com desconto
status: APROVADO r1 (2026-12-01, "recomendações aprovadas": Q1 10/15/20%, Q2 mês de 30 dias, Q3 soma sem reembolso nem renovação, Q4 S0–S1 já, pacotes escondidos até o central)
base: PLAN-DOTA86-004 (Marizetes, preço no central), PLAN-DOTA86-007 (VIP 10 Marizetes/mês, 1,5×)
emenda: PLAN-DOTA86-023 (2026-12-02): DOTA86+ a 5 Marizetes por mês; pacotes de 1, 3 e 6 meses sem desconto; sem pacote de 12 meses. Preços e descontos citados abaixo (10, 27, 51, 96; 10/15/20%) estão SUPERADOS.
---

# PLAN-DOTA86-014: assinatura em pacotes

Pedido (2026-12-01): "Opção de pagar 3 meses, 6 meses ou 1 ano de assinatura de uma vez, ganhando desconto."

## 1. Hoje

- Produto único `dota86_vip`: 10 Marizetes, 30 dias, somando ao que restar (`economy.MARIZETE_PRODUCTS`).
- O preço que vale é o do **central** (carteira). O do jogo só aparece antes do orçamento (PLAN-004 §2.2).
- A entrega já soma `days × quantity` a `subscriber_until` (`api/game/wallet.py`).

## 2. Recomendação: três produtos novos, desconto crescente

| Produto | Dias | Preço cheio | **Preço** | Desconto | Por mês |
|---|---|---|---|---|---|
| `dota86_vip` (já existe) | 30 | 10 | **10** | — | 10,0 |
| `dota86_vip_3m` | 90 | 30 | **27** | 10% | 9,0 |
| `dota86_vip_6m` | 180 | 60 | **51** | 15% | 8,5 |
| `dota86_vip_12m` | 360 | 120 | **96** | 20% | 8,0 |

- **Mês = 30 dias** em todos (o "1 ano" dá 360 dias). Assim o desconto é exatamente o da tabela e a regra fica igual à
  do produto mensal. Alternativa: 365 dias no anual (5 dias de brinde, desconto efetivo de 21%).
- Preços inteiros (Marizetes não têm fração).
- Cada pacote **soma** ao que restar, como o mensal. Não há troca de plano, reembolso ou renovação automática:
  quem compra 12 meses e depois 3 fica com 15.
- A vantagem no jogo é a mesma (1,5×, PLAN-007). Só muda o preço por dia; **E1–E7 não mudam** (o simulador não
  modela preço em Marizetes).

Alternativas de desconto:
- (b) Menor, 5% / 10% / 15% → 28 / 54 / 102.
- (c) Maior, 15% / 25% / 35% → 25 / 45 / 78. **Não recomendado**: o anual sai a 6,5 por mês e o mensal parece caro.

## 3. Onde muda

| Peça | Mudança |
|---|---|
| `economy.MARIZETE_PRODUCTS` | os três produtos, com `label`, `price`, `days` e `months` |
| `api/game/wallet.py` | nada no fluxo (intenção → confirmação → fila → entrega já é por produto); teste de entrega e soma para cada pacote |
| `GET /api/wallet` | lista os quatro produtos em ordem, com `full_price` (10 × meses) para a tela mostrar a economia |
| Tela DOTA86+ e Marizetes | quatro cartões: "1 mês · 10", "3 meses · 27 (economiza 3)", "6 meses · 51 (economiza 9)", "1 ano · 96 (economiza 24)", com o preço por mês; o anual marcado como "melhor preço". Cada um abre o mesmo orçamento de hoje, e o orçamento diz até que dia a assinatura vai |
| **Central (passagem para a conversa do site)** | cadastrar os três produtos na carteira do Dota86 com os preços acima. Sem isso o central não reconhece o produto e a compra não fecha. Até o site entregar, os pacotes ficam escondidos (`enabled` por produto) |
| Bíblia visual | nada novo: os cartões usam o Painel e o selo existentes |

## 4. Riscos

- **Pay-to-win por um ano**: o anual barateia a vantagem de 1,5×. Mitigação: a vantagem não muda e o mensal
  continua barato. O desconto só premia quem já decidiu ficar.
- **Mudanças de regra no meio do pacote** (ex.: recalibrar o VIP): o pacote compra *dias de VIP*, não um valor fixo
  de vantagem. Escrever isso no texto do orçamento.
- **Preço divergente** entre o jogo e o central: o orçamento sempre mostra o preço do central (já é assim).

## 5. Etapas

| Etapa | Entrega |
|---|---|
| S0 | produtos no `economy.py`, API, testes (entrega e soma para cada pacote, produto desligado recusado) |
| S1 | tela com os quatro cartões e a economia; percurso no navegador (computador e celular) |
| S2 | passagem para a conversa do site: três produtos na carteira do Dota86 |
| S3 | ligar os pacotes quando o central confirmar; integração local ponta a ponta |

## 6. Perguntas

- **Q1**: Descontos de 10% / 15% / 20% (27 / 51 / 96 Marizetes)? **(recomendado)** Ou (b) 5/10/15, ou (c) 15/25/35.
- **Q2**: Mês de 30 dias, anual de 360 dias? **(recomendado)** Ou anual de 365.
- **Q3**: Pacotes somam ao que restar, sem reembolso nem renovação automática? **(recomendado)**
- **Q4**: Fazer S0–S1 já, com os pacotes escondidos até o central (S2–S3)? **(recomendado)**

## 7. Execução (2026-12-01)

- **S0**: `economy.MARIZETE_PRODUCTS` gerado de `VIP_MONTH_PRICE`, `VIP_MONTH_DAYS` e `VIP_BUNDLE_DISCOUNT`
  (10 / 27 / 51 / 96); `wallet.products()` esconde os pacotes sem `WALLET_BUNDLES_ENABLED`
  (`DOTA86_WALLET_BUNDLES_ENABLED`, desligado por padrão), e a entrega aceita qualquer produto do catálogo.
  `GET /api/wallet` traz `full_price`. Testes: `BundleTests` (4) em `api/game/test_account.py`; API 127/127.
- **S1**: tela DOTA86+ e Marizetes com quatro cartões (preço, preço por mês, economia, dias somados e a nova data
  de fim para quem já assina), anual marcado como "melhor preço"; conferida no navegador (1440 e 390 px) com os
  pacotes ligados só durante a conferência.
- **S2**: passagem escrita em `.atena/specs/SPEC-DOTA86-006/handoff-para-conversa-do-site.md` §7.
- **S3**: pendente (o site cadastra os produtos; depois ligar `DOTA86_WALLET_BUNDLES_ENABLED=1`).
