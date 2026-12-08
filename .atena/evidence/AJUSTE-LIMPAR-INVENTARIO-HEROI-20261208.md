# Ajuste: "Limpar inventário" só no herói selecionado

Data: 2026-12-08. Pedido do dono: "Limpar inventário deve limpar apenas o inventário do herói selecionado".

## Mudança
- `web/src/deck.js` (`clearItems(deck, position)`), `web/src/pages/Challenge.jsx` (botão só ativo se o herói tem itens),
  `web/src/guide/manual.js`, `web/scripts/check_shop.mjs`, nota `2026-12-08.2` em `data/patch_notes.json`.

## Verificações
- Build do site e todos os `test:*` OK (o teste antigo das lojas foi ajustado à regra nova).
- `game.test_patch_notes` e os outros testes que leem as notas: 16 OK.
- Na tela, no ensaio local (conta de teste, dois itens dados no banco local): um item em cada um de dois heróis;
  limpar o primeiro esvaziou só ele, e o segundo manteve o item. Sem itens, o botão fica desativado. Nada foi salvo.

Commit, push e pacote autorizados ("Sim, autorizo"). Publicação: pendente, pelo dono.

## Pacote (clone limpo, com arte)
- Push `7023bc2..de4cb31`. Engine no clone: 269 OK.
- `Dota86-de4cb3189b21.tar` sha256 `1b12a59438c5b1446023285d47000481b7c50dc936014ad5b773c232ec7ea443`.
- Arte idêntica à já publicada (`Dota86-art-20261208.tar`, sha256 `22cb4dca…`). Sem migração, Docker ou dependência nova.

## Publicação (pelo dono)
- 10:16 UTC: `PASS dota86-dev atualizado: 7023bc2cfbfb -> de4cb3189b21`; sem migração; backup `dota86_dev-20261208T101424Z.dump` conferido; sondas públicas ok.
- 10:17 UTC: `PASS sobreposições reaplicadas`; todos os serviços da aplicação em `de4cb3189b21`, banco saudável.
- Pendente: conferência das telas pelo dono.
