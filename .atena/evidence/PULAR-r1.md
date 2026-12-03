# Melhoria Pular abertura (SPEC-DOTA86-048)

2026-12-03. Commit local autorizado; **não publicado**.

- Motor 217 e 12 checagens web passaram; build no contêiner passou; `game.test_perks`, `game.test_shop_count` e
  `game.test_account`: 60 OK.
- Navegador, ambiente isolado a 375 px, conta comum: a API lista a Melhoria; sem ela o botão mostra cadeado e o clique,
  o Esc e o clique fora não fecharam nem trocaram o botão, sem estouro horizontal. Depois do `grant_perk`, o Pular
  revelou as 7 cartas do baú inicial e virou "Continuar".
- Não exercitado: compra da Melhoria pela Bancada, pacote avulso, movimento reduzido, 1440 px e o texto do Manual na tela.

**Árvore compartilhada.** A conversa da Roleta (SPEC-047) alterou ao mesmo tempo `web/src/guide/manual.js` e
`tests/fixtures/manual_numbers.json`. Os testes acima rodaram com o trabalho em andamento dela junto.
Arquivos só desta mudança: `engine/dota86/perks.py`, `web/src/OpeningOverlay.jsx`, `web/src/pages/Shop.jsx`,
`data/patch_notes.json`, a spec e esta evidência.

## Cópia limpa (conteúdo do commit `58cefbc`, sem a Roleta)
Motor 205, 12 checagens web, `vite build` com `npm ci` e API 412 (1 pulado): tudo passou. O commit `9aa54dd` (Roleta), posterior, não entrou neste teste.
