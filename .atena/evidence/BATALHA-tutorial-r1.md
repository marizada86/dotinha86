# Tutorial da Missão 1 na janela nova da batalha (2026-12-03)

Base: commit 88cc89a, site local, contas novas `tutorial_m1_pc` (1440x900) e `tutorial_m1_cel` (390x844).

## Passou
- 1440x900: passos 1 a 6; a 390x844: passos 2 a 6 (o 1 é pulado porque já estava no Modo Carreira).
- A reprodução para no fim da primeira rodada do Early e continua depois de "Concluir".
- Destaques de `replay.phase` e `replay.map` caem no lugar certo.
- As duas partidas terminaram em vitória por trono, com resultado, resumo e "Todos os confrontos".
- A tarefa fica "Feita" (conferido na conta de 390 px). Sem rolagem lateral a 390 px.

## Falhou
- 390x844, passos 4 a 6: o log de combate e os inventários ficam quase invisíveis. A janela termina em 604 px
  (`.bt-ov { bottom: 240px }`), o balão começa entre 663 e 685 px, e os controles cobrem o painel (458 a 804 px):
  sobra cerca de uma linha. Depois de "Concluir" a tela volta ao normal.

## Observação
- 1440x900, passo 4: o balão cobre o topo da lista dos times. Não impede o uso.

## Não testado
- Teclado, leitor de tela, "Voltar" e "Sair do tutorial", alturas abaixo de 800 px, larguras entre 390 e 820 px.

## Correção (2026-12-03, sem commit)
`web/src/battle/battle.css`, só até 820 px de largura e com o balão em folha: reserva de 188 px (era 240), minimapa
menor (224 px a 390x844) e painel terminando acima dos controles, com os itens rolando.
- 390x844, passo 4: log de combate visível acima dos controles (painel 378–600 px, controles em 600 px).
- Os itens aparecem 3 heróis por time; os outros 2 exigem rolar.
- Depois de "Concluir", o painel volta ao tamanho normal.
- `test:battle` e `test:guide` passam.
- **Continua falhando a 375x667:** os controles ficam em 423 px e o painel começa em 374 px; o log fica escondido
  enquanto o balão está aberto.

## Telas baixas (2026-12-03, sem commit)
Até 820 px de largura e 801 px de altura, com o balão em folha: barra de vantagem, abas e controles somem, e o minimapa
fica entre 150 e 220 px.
- 375x667, passos 4 a 6: log de combate visível (painel 279–462 px, balão a partir de 486 px); o destaque do mapa no
  passo 5 continua certo. Aparecem 3 heróis por time nos itens (rolam).
- 390x800: painel 329–595 px, acima do balão.
- Depois de "Concluir", abas, vantagem e controles voltam.
- `test:battle` e `test:guide` passam.
- Sem o balão, a 375x667 o painel passa da tela (termina em 720 px) e fica em parte atrás dos controles: é o layout
  normal, não mexido aqui.
- Não testado: alturas abaixo de 667 px.

## Batalha normal em telas baixas (2026-12-03, sem commit)
Até 820 px de largura e 790 px de altura: minimapa entre 150 e 220 px, painel terminando acima dos controles e itens
rolando quando não couberem. Nenhum controle some.
- 375x667: painel 321–599 px, controles em 611 px; 4 heróis por time visíveis, o 5º rola.
- 390x780: painel 374–712 px, controles em 724 px; os 5 heróis visíveis.
- 390x844: igual a antes (painel 418–764 px).
- Não testado: alturas abaixo de 667 px, aba "Times", tutorial repetido depois desta mudança.
