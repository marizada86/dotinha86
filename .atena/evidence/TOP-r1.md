# TOP-r1 — topo no celular (bíblia §10; recado da frente do Manual/playtester)

Data: 2026-12-01 · aprovado pelo dono ("recomendações aprovadas", após DUR3)

## Problema
- 360–390 px: "DOTA86+" e "Guia" iam para a 2ª linha do topo (topo com 105 px de altura).
- Pílula do saldo de Marizetes (`header.top > a.pill`) com 56×33 px; a bíblia §10 pede 40 px no celular.

## Mudança (`web/src/main.jsx`, `web/src/styles.css`)
- Até 768 px: pílula do saldo com altura mínima de 40 px.
- Até 420 px: a marca DOTA86 sai do topo (continua no menu lateral); o selo DOTA86+ fica só com a coroa (40×40),
  e o nome vai para o rótulo acessível; o botão **Guia** mantém o texto, porque a tarefa do Guia diz "o botão Guia,
  no topo da tela".
- Até 400 px: o saldo de Marizetes sai do topo e vai para o menu lateral, junto com os contadores do dia. É o mesmo
  corte do F7 (UI-r7, D10 do COORD-001).

## Medição (`generated/top-r1/top-{antes,depois}-*.png`)
| Largura | Antes | Depois |
|---|---|---|
| 360 / 375 / 390 | 2 linhas, 105 px; DOTA86+ e Guia na 2ª | **1 linha, 57 px**; cerca de 60 px livres para números maiores |
| 414 | 3 linhas, 153 px | 2 linhas, 103 px (os contadores do dia voltam a partir de 401 px) |
| 768 | 2 linhas, 105 px (Guia na 2ª) | igual (fora do pedido) |

`ui_checks --pages inicio,partidas,loja --widths 360,1440 --checks overflow,targets,contrast,focus,dialogs`
(`generated/top-r1/checks.md`): 0 alvos < 40 px, 0 transbordo, 0 contraste abaixo da meta, foco sem falhas; o
menu do celular prende o foco, fecha com Esc e devolve o foco. A pílula no menu mede 56×40.
`test:guide` e `test:manual` ok; `vite build` ok.

## Restos (fora do pedido)
- De 401 a 420 px e a 768 px o topo ainda tem 2 linhas, por causa dos contadores do dia (a 768, o Guia fica na 2ª).
- O saldo de Marizetes aparece em duas instâncias (topo e menu), então a carteira é lida duas vezes ao carregar.
