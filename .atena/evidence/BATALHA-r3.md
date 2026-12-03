---
id: BATALHA-r3
spec: SPEC-DOTA86-036 (janela da batalha com altura fixa)
data: 2026-12-03
verificação: feita pelo mesmo assistente que implementou (não é revisão independente)
---

# Janela da batalha com altura fixa (sem commit)

## Entregue
Caixa "Agora" fixa (cinco lugares por lado, 2 abates e "+N", resultado reservado; early em três faixas; loja com
ícones), histórico de linhas fixas que abrem ao clicar, três abas no celular. Inclui os pedidos anteriores (abates com
retrato, vencedor e dano, compras dos dois times).

## Verificado (conta local de teste, uma partida)
| Medida | 1440×900 | 1280×800 | 390×844 |
|---|---|---|---|
| Altura do painel lateral | 600 | 540 | 326 |
| Mapa e controles se movem | não | não | não |
| Rolagem da janela durante a partida | não medida | não | não |
| Corte na caixa Agora | 0 | 0 | 0 |

Método: amostragem no navegador a cada 200 ms por até 24 s em 2× (intro, loja, early, mid e fim) e passagem pelos 25
confrontos pela lista. `test:battle`, `test:report` e `test:guide` OK.

## Não coberto
- A2 a 1440×900 durante a partida; A3 com loja cheia no late conferida só pela medição, sem foto.
- A4: teclado e leitor de tela não testados. A5: tutorial da Missão 1 não rodado.
- Telas com menos de 800 px de altura ou entre 390 e 820 px de largura.

## Teste pedido pelo dono: campo dividido e itens em tempo real (mesmo dia, sem commit)
Caixa "Agora" com um lado para cada time, só ícones, itens de cada herói acumulados até o momento (borda dourada nos
recém-comprados); no early, uma linha de resultado por rota. Medido durante a partida a 1440×900, 1280×800 e 390×844:
painel, mapa e controles parados, sem rolagem e sem corte. Na conta de teste o lado do jogador não comprou nada, então
o lado esquerdo foi visto vazio. `test:battle` (inclui o inventário), `test:report` e `test:guide` OK.
Duração em 1× nas amostras: 66 a 79 s.

## Pedido seguinte do dono (mesmo dia, sem commit)
"Agora" passou a ter os **resultados dos combates à esquerda** (substitui o histórico e a aba) e, à direita, os dois
times com **inventário 3×2** e **frags (abates/mortes)**. Com mais de seis itens aparecem os seis últimos. Medido a
1440×900, 1280×800 e 390×844: nada se move, sem corte. `test:battle` confere os frags contra a tabela da partida.

## Meta de duração (dono: "combate normal durar 35 segundos em média"; sem commit)
Só os tempos de exibição (`MS` em `timeline.js`); o motor não muda. Em 300 partidas (bot da etapa n contra n+1), em 1×:
média **35,2 s** (antes 85,2), mediana 36,1, p10 27,8, p90 40,3, mínimo 20,9, máximo 47,3. Cada abate passou de 0,8 s
para 0,32 s. Legibilidade nesse ritmo não avaliada. Os "66 a 79 s" citados antes eram só as 3 amostras.

Aprovação do dono: "Aprovadissimo, commite as mudanças da batalha" (2026-12-03).
