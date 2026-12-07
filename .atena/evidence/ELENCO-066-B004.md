# ELENCO-066-B004 — Roteiro de playtest do dono

PLAN-DOTA86-066, lote B-004. 2026-12-07. **Aprovado pelo dono, com um ajuste.**

## Ambiente

- http://localhost:5173/#/elenco, usuário de desenvolvimento `atena_elenco` (conta local criada para este teste).
- Conta: 10 pro-players (5 Raras no deck "Playtest", par de Raras XBOCT com 150 e 50 de XP, par de Comuns Dendi, Comum ARS-ART sozinha), 1000 Fragmentos, treino em grupo liberado, Patrocínio ligado.
- A pasta local também tem mudanças não commitadas da Defesa reservada (PLAN-067); o app local as inclui.

## Passos e o esperado

| # | Faça | Esperado | Resultado |
|---|---|---|---|
| 1 | Abra o Elenco | Todos 10, No deck 5, Dá para treinar 7, Dá para fundir 4 | |
| 2 | Resgate o Patrocínio e abra Detalhes | Pontos sobem; Detalhes mostra a janela e as cartas que rendem | |
| 3 | Botão Guia, tarefa "Treinar um pro-player", Mostrar como | Aponta o menu Elenco e depois uma carta | |
| 4 | Toque em Ceb | Carta grande com Patrocínio e Evoluir dentro dela | |
| 5 | Evoluir, opção de 10 Fragmentos | "+50 XP", nível 2, 990 Fragmentos | |
| 6 | Feche; "Treinar o deck", 5 × 10 | Confirmação de 50 Fragmentos; as 5 do deck ganham 50 XP | |
| 7 | Toque num XBOCT, Evoluir, Fundir | Aviso: fica com 150 XP, perde 50. Cancele uma vez; depois confirme. Nasce 1 Épica | |
| 8 | Toque num Dendi, Evoluir | Só fusão, sem treino; funde sem aviso de XP e nasce 1 Rara | |
| 9 | Toque em ARS-ART | Motivo (falta par), sem botão Evoluir | |
| 10 | Abra a Oficina | Não há aba Treino | |
| 11 | No navegador, modo celular (F12) a 375 px, repita 4 e 5 | Janela sobe de baixo, sem rolagem lateral | |

Os passos 7 e 8 consomem cartas: para repetir, é preciso recriar a conta.

## Conferido antes de entregar

Só o passo 1 (contagens, barra do deck, botão de resgate) foi visto na tela com esta conta. Os demais não foram executados, para a conta chegar intacta ao dono.

## Resultado do dono (2026-12-07)

- Com uma captura da grade: "na tela em anexo já deveria aparecer o patrocinio de cada carta. o resto está aprovado". A coluna Resultado da tabela não foi preenchida passo a passo.
- Ajuste feito (`pages/Roster.jsx`): cada carta da grade mostra "Patrocínio: +X/dia" (a taxa da raridade, antes das faixas, como na carta aberta). Só com o Patrocínio ligado.
- `test:guide`, `test:workshop`, `test:cards`, `test:manual` e build OK; na tela, as 10 cartas da conta de teste mostram o valor, e a 375 px nada transborda.
- O ajuste ainda não foi visto pelo dono e está sem commit.
