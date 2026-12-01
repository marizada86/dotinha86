---
id: PT3a
spec: SPEC-DOTA86-012 (PT3a: faixa do modo, editor do sandbox e atalhos)
date: 2026-12-01
tools: percurso Playwright (script de rodada, fora do git), tools/ui_checks.py --pages playtest,decks, npm run test:sandbox, tools/guide_shots.py
images: .atena/generated/pt3a-r1 (fora do git)
---

# PT3a: modo playtester no navegador (faixa, sandbox e atalhos)

## Montagem

Contas de dev novas por largura: `pt3a4n<largura>` (normal) e `pt3a4p<largura>` (marcada como playtester por
`manage.py shell`, igual ao admin com DEBUG). Percurso em 1440 × 900 e 390 × 844.

## Peças

| Peça | Arquivo |
|---|---|
| Lanes, linha do tempo e lista de itens saem de Decks para um componente compartilhado, com `tools(id)` para controles extras | `web/src/DeckLanes.jsx`, `web/src/pages/Decks.jsx` |
| Conversão retrato v1 ↔ modelo do editor (cartas virtuais), Tudo Comum/Lendário, candidatas do catálogo | `web/src/sandbox.js` |
| Página do modo playtester (decks do sandbox, raridade e nível por carta, atalhos, exportar e importar) | `web/src/pages/Playtest.jsx` |
| Faixa fixa e grupo "Teste" no menu, só com `me.playtester` | `web/src/main.jsx`, `web/src/styles.css` |
| Checagem do front | `web/scripts/check_sandbox.mjs` (`npm run test:sandbox`) |

## Resultado (43/43 no percurso)

| Critério | Resultado |
|---|---|
| U1 faixa | conta normal: sem faixa, sem menu, rota mostra "não liberado" sem chamar a API. Playtester: faixa em Início, Decks, PvE e Partidas, acima do cabeçalho e do conteúdo (não cobre nada), sem transbordo nas duas larguras |
| U2 editor | preencher em Lendário → **Tudo Comum** baixa o poder (1.203,7 → 891,9) e **Tudo Lendário** volta ao mesmo número; raridade por carta muda o poder; nível 20 e raridade salvos no retrato; herói repetido mostra o erro do motor ("o mesmo herói não pode aparecer duas vezes no time"); salvar e apagar. Limite de 30: o botão "+ Novo deck" desativa com aviso e o servidor recusa com mensagem (teste da API do PT2); o caso não foi exercitado no navegador |
| U3 atalhos | preencher pelo motor, copiar bot da etapa 5, copiar deck real (desativado sem deck real), importar; **exportar → importar → salvar devolve o mesmo retrato**; `test:sandbox` confere a ida e volta com raridade, nível, durabilidade, ordem dos itens e time |
| Acessibilidade (`ui_checks`, 360/390/768/1440) | modo playtester: nenhum transbordo, alvo < 40 px, texto abaixo do contraste, foco sem contorno ou fora do Tab (156 paradas em 1440) |
| Decks reais (regressão) | `ui_checks` com `pvp_atk` (com cartas): 78 paradas em 1440 e 67 em 360, seletor de carta com foco preso e devolvido, nenhum achado. Percurso do guia: ver abaixo |
| Percurso do guia (`guide_shots`, conta nova) | 133 passos, 0 falhas; "Montar o time" e "Primeiro combate" passam pela tela de Decks compartilhada nas duas larguras; progresso 8/13 no servidor e alvos de Fusão e Reparo ausentes por falta de par e de item gasto, igual à GUIDE-r3 |
| Testes | 99 do motor e 109 da API passam; `test:guide`, `test:cards` e `test:sandbox` ok; build ok |
| Console | só os 401 de antes do login e os 400 esperados da prévia do deck com herói repetido |

## Ajustes feitos durante a rodada

- A faixa era um link e, por isso, um alvo de 28 px no celular: virou aviso não interativo (o menu já leva à página).
- No celular, os seletores de raridade e o campo de nível passam a 40 px (bíblia §10).
- Na lista de itens, o seletor de raridade ficou compacto (só a letra, na cor da raridade) para não esconder o nome.
- A linha do tempo ignorava a diferença entre a prévia (que chega 250 ms depois) e o rascunho já editado: gerava
  chaves vazias no React ao tirar um item. Corrigido no componente compartilhado (vale também para Decks).
- A página não chama a API sem a permissão (antes, a conta normal gerava dois 403 no console).
