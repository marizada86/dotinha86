# N2 · Excluir deck salvo (PLAN-DOTA86-022 §9, Q9)

Data: 2026-12-02. Aprovação do dono: "Sim, seguir N2" (Q9 como recomendado: vale também para o último deck e para o deck da defesa, com confirmação clara). **Nada commitado.**

## O que mudou
| Parte | Entrega |
|---|---|
| Serviço | `services.delete_deck(player_id, deck_id)` (transação): só apaga deck do próprio jogador; **antes de apagar** avalia as conquistas (`AC.evaluate`) e marca a tarefa "montar deck" do Guia como vista, para a exclusão não desfazer progresso; devolve `{ok, name, was_defense, left}` |
| API | `DELETE /api/decks/<id>` (login exigido; outros métodos e deck de outro jogador dão 400); sem migração |
| Web | Botão **"Excluir deck"** (token `--sombra`, à direita, fora do "Salvar"; só em deck já salvo) com confirmação "Excluir o deck?" que diz o nome, que **as cartas continuam na coleção**, que as **partidas antigas ficam no histórico**, que é irreversível e, quando for o caso, que o deck é a **defesa na Arena** (continua como está) ou o **único deck** (PvE e Arena pedem outro). Depois: aviso "Deck excluído", abre o primeiro deck que sobrou, ou o estado vazio "Montar meu time em 1 clique"; atualiza o Guia e o topo |
| Garantias do modelo | `Match.deck` e `DefenseDeck.deck` são `SET_NULL`; a defesa é retrato congelado (índice e linha de jogo intactos); `in_deck` vem dos decks que sobram, então as cartas ficam livres |

## Conferências
- `game.test_deck_delete`: 6 testes (cartas liberadas e coleção igual, só o dono apaga, login e método, conquistas **Primeiro deck** e **Deck completo** mantidas e tarefa do Guia mantida, PvE segue destrancado, partida antiga e defesa preservadas com snapshot igual, outros decks ficam).
- Suíte completa da API: **253 testes OK** (247 + 6). `makemigrations --check`: sem mudanças. `test:guide`, `test:manual` e `vite build` OK.
- Navegador (conta de teste local): deck novo salvo e excluído; o botão não aparece em deck não salvo; clicar fora do modal **cancela** (nada apagado); confirmar remove a aba, abre o outro deck e a coleção segue com as mesmas 48 cartas; excluir o **último** deck mostra o aviso próprio, cai no estado vazio e o Jogar PvE diz "Monte um deck primeiro em Decks".

## Limites e pendências
- O botão fica na linha de ações do deck; a 390 px não foi conferido por captura (só o layout geral da página).
- A exclusão não é "desfazer": se o jogador errar, o deck tem de ser montado de novo (o "Preencher com a coleção" refaz em 1 clique).
- A cor do botão usa uma regra em `web/src/own-art.css` (`.deck-delete`); se preferir, passa para `styles.css` na faxina de CSS.
- A conta de teste `atena_auditoria2` ficou sem deck (apenas o banco local).
