# Pedido para a conversa do site: conversão de Marizetes em Diamantes (Dotinha86)

DRAFT r2, 2026-12-07 (substitui a r1). Origem: PLAN-DOTA86-073. Não autoriza publicação, merge nem mudança na VPS; cada passo segue as
aprovações do site.

## Contexto

O Dotinha86 passa a vender tudo em **Diamantes**, moeda do próprio jogo. No Marizverso, a única função da Marizete no jogo
será virar Diamante, a **1:1, sem volta**. O jogo guarda o saldo de Diamantes; a Central só debita Marizetes e comprova.

## Decisões do dono

- O `dota86-dev.marizverso.com` é de testes. Enquanto isso, o saldo de teste (com a renovação semanal a 100) **pode** virar
  Diamante.
- O jogo vai estrear em **`dotinha86.marizverso.com`**, do zero. Nesse momento **param as recargas automáticas** de
  Marizetes.

## Perguntas (responder primeiro)

1. A renovação semanal está ligada hoje em produção?
2. Existe algum Marizete vindo de dinheiro (doação, Pix, Catarse, crédito manual)? Como o extrato o distingue?
3. Na estreia, como encerrar a renovação **e o crédito para contas novas**, e o que fazer com o saldo de teste que já está
   nas contas? A `DEC-ECON-CREDITO-TESTE-20261129` diz que ele permanece ao fim da fase. Pedimos que saldo de teste não
   vire Diamante no jogo novo. A carteira também serve a Ruth e o resto do site: mudar a decisão é do dono.

## O que o jogo precisa

| # | Item |
|---|---|
| 1 | Produto `dota86_diamonds` com **cotação por quantidade** (1 a 32.767), preço = quantidade, em Marizetes, com validade |
| 2 | **Origem informada** na cotação, no recibo e no evento (`sandbox` para saldo de teste, outro valor para saldo pago). O `dota86-dev` aceita `sandbox`; o domínio novo recusa |
| 3 | Confirmação idempotente pela chave da intenção; recuperar o mesmo recibo após timeout |
| 4 | Fila de entrega e confirmação como nas compras atuais; reprocessar sem creditar duas vezes |
| 5 | Estorno e contestação: o que acontece se o Pix for devolvido **depois** de os Diamantes serem gastos |
| 6 | Comportamento no reset semanal, se ele continuar: antes, durante e depois de uma conversão aberta |
| 7 | Manter os produtos atuais (`dota86_vip*`, `dota86_perk_*`) à venda até o jogo encerrar; encerrar só depois de não haver intenção pendente |
| 8 | Avisar antes de ligar a recarga Pix (`MZ_PIX_DEPOSIT`), para coordenar com a conversão |
| 9 | Painel: o mapa `wallet` das métricas passará a contar conversões; dizer se quer chaves separadas |

## Para a estreia

Registrar `dotinha86.marizverso.com` como retorno do login e como recurso da carteira (cliente novo ou ampliado, a seu
critério), com credencial própria do worker; DNS e proxy; painel de métricas com o ambiente `prod`.

## Deixa de ser necessário

O crédito mensal de 3 Marizetes das missões (passagem B-004). O prêmio passa a ser em Diamantes, dentro do jogo.

## Entrega esperada

Contrato (formatos de cotação, recibo e evento), um provedor de ensaio com dados sintéticos e a ordem de ativação. O
jogo guarda o contrato antes de escrever a integração real.
