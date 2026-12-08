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
