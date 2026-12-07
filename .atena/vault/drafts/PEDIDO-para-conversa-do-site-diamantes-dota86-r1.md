# Pedido para a conversa do site: conversão de Marizetes em Diamantes (Dotinha86)

DRAFT r1, 2026-12-07. Origem: PLAN-DOTA86-073. Não autoriza publicação, merge nem mudança na VPS; cada passo segue as
aprovações do site.

## Contexto

O Dotinha86 passa a vender tudo em **Diamantes**, moeda do próprio jogo. No Marizverso, a única função da Marizete no jogo
será virar Diamante, a **1:1, sem volta**. O jogo guarda o saldo de Diamantes; a Central só debita Marizetes e comprova.

## Perguntas sobre o estado atual (responder primeiro)

1. A renovação semanal (saldo volta a 100 toda quinta) está ligada hoje em produção?
2. Existe algum Marizete vindo de dinheiro (doação, Pix, Catarse, crédito manual)? Como o extrato o distingue?
3. Quando e como pretende encerrar a renovação e o crédito de teste? A `DEC-ECON-CREDITO-TESTE-20261129` diz que o
   crédito de teste permanece na conta ao fim da fase. Para a conversão, pedimos que saldo de teste **não vire Diamante**.
   Mudar essa decisão é do dono.

## O que o jogo precisa

| # | Item |
|---|---|
| 1 | Produto `dota86_diamonds` com **cotação por quantidade** (1 a 32.767), preço = quantidade, em Marizetes, com validade |
| 2 | **Origem comprovada** no recibo e no evento de entrega: o débito saiu de saldo que pode virar Diamante. Recomendação: encerrar a renovação e zerar ou separar o saldo de teste. Alternativa: informar a origem de cada parte do débito, inclusive em conta com saldo misturado |
| 3 | Confirmação idempotente pela chave da intenção; recuperar o mesmo recibo após timeout |
| 4 | Fila de entrega e confirmação como nas compras atuais; reprocessar sem creditar duas vezes |
| 5 | Estorno e contestação: o que acontece se o Pix for devolvido **depois** de os Diamantes serem gastos |
| 6 | Comportamento no reset semanal, se ele continuar: antes, durante e depois de uma conversão aberta |
| 7 | Manter os produtos atuais (`dota86_vip*`, `dota86_perk_*`) à venda até o jogo encerrar; encerrar só depois de não haver intenção pendente |
| 8 | Avisar antes de ligar a recarga Pix (`MZ_PIX_DEPOSIT`), para coordenar com a conversão |
| 9 | Painel: o mapa `wallet` das métricas passará a contar conversões; dizer se quer chaves separadas |

## Deixa de ser necessário

O crédito mensal de 3 Marizetes das missões (passagem B-004). O prêmio passa a ser em Diamantes, dentro do jogo.

## Entrega esperada

Contrato (formatos de cotação, recibo e evento), um provedor de ensaio com dados sintéticos e a ordem de ativação. O
jogo guarda o contrato antes de escrever a integração real.
