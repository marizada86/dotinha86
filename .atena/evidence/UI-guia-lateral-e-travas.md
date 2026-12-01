---
id: UI-guia-lateral-e-travas
date: 2026-12-01
pedido: "gostaria que o guia fosse um menu na lateral direita que abre e fecha"; "Jogar PvE e Arena PvP devem ficar
  trancadas; ao clicar, aparece a conquista necessária e o quanto falta"; "a conquista do PvE é a de criar o primeiro deck"
related: PLAN-DOTA86-013 (conquistas, trava da Arena), GUIDE-r5 (imagens em .atena/generated/guide-r5, fora do git)
---

# Guia na lateral direita e páginas trancadas por conquista

## O que mudou

| Peça | Onde |
|---|---|
| Guia saiu do menu da esquerda e virou **lateral direita** que abre e fecha pelo botão "Guia" no topo; lembra se estava aberta; Esc e o X fecham; o foco vai para o X ao abrir e volta ao botão ao fechar. Em tela ≥ 1600 px empurra o conteúdo; abaixo disso cobre por cima com fundo escurecido. Começar um tutorial fecha a lateral (o holofote precisa da tela). O link antigo `#/guia` abre a lateral | `web/src/main.jsx`, `pages/GuidePage.jsx`, `guide/guide.css` |
| Passo "As dicas ficam no Guia" do tutorial Completar o deck: clique no botão do topo (antes: rota `#/guia`) | `guide/tasks.js`, `anchors.js` |
| Conquista nova **Primeiro deck** ("Salvar o seu primeiro deck"; título Estrategista, Comum): destrava o **Jogar PvE**. Total: 25 conquistas | `engine/dota86/achievements.py` |
| Trava genérica por conquista (`GATES`: PvE → Primeiro deck, Arena → Pronto para a Arena); o servidor recusa partida PvE sem a conquista; playtester entra sempre | `api/game/achievements.py`, `services.battle_pve` |
| `GET /api/me` traz `locks`: para cada página trancada, a conquista, o título e os passos com o que falta (baús 0/5, deck salvo; deck completo com "faltam N cartas", Amador x/5) | `api/game/achievements.py`, `views.py` |
| "trancada" no menu para PvE e Arena; a página mostra a conquista, a barra, os passos e "Ver o caminho no Guia" / "Conquistas" | `web/src/Locked.jsx`, `main.jsx`, `PvpPage.jsx`, `achievements.css` |

Por que "Primeiro deck" e não "Deck completo" (decisão do dono): o Amador continua jogável com o deck provisório,
que é a saída das dicas do colecionador quando o jogador fica sem Pontos.

## Verificação

- Motor 123 · API 129 (2 novos: `PveGateTests`) · `npm run test:guide` (77 marcas) · `vite build`.
- Navegador (1700, 1440 e 390 px): PvE e Arena trancadas com a conquista e o que falta; lateral abre, Esc fecha,
  foco no X, `#/guia` abre a lateral; 1700 px empurra, 1440 e 390 px cobrem.
- GUIDE-r5 (`tools/guide_shots.py`, conta nova, computador e celular): **156 passos, 0 falhas**; alvos ausentes os
  mesmos da r4 (Reparo sem item gasto, Fusão sem par no computador). O passo "clique no Guia do topo" foi
  conferido à parte (o percurso começa a tarefa pela dica): o clique abre a lateral e o tutorial segue para as dicas.
- Erros de console: os 401 de antes do login e um aviso de `createRoot` do recarregamento do Vite durante o
  percurso (editei um arquivo enquanto ele rodava).

## Pendências

- ~~Bíblia visual~~: feito (aprovado em 2026-12-01): bíblia **r7** com Lateral do Guia e Painel de trava na §7 e
  amostra no guia vivo `#/biblia`.
- No celular o botão Guia vai para a 2ª linha do topo, junto do DOTA86+.
