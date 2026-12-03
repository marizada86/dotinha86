# MENU-r1 — menu novo (PLAN-DOTA86-032 B-001, SPEC-DOTA86-026)

Data do projeto: 2026-12-02. Ambiente local (Docker Compose), navegador do app e `tools/ui_checks.py`.

## Entregue
Grupos Jogar, Meu time, Loja e Mais; conta em uma linha; `DP` (Deck Power) em verde e `MMR` em vermelho; ponto de baú
grátis na Loja; créditos recolhidos no rodapé; DP em verde na página do Modo Carreira; `rating` em `GET /api/me`;
textos do Guia com os grupos novos; bíblia r12.

## Passou
| Verificação | Resultado |
|---|---|
| `manage.py test game` | 367 OK, 1 pulado (inclui `test_menu.py`) |
| `npm run test:*` (11) | OK |
| `vite build` | OK |
| `ui_checks` 360 e 1440 | sem transbordo nem contraste abaixo da meta (após tirar o texto de leitor de tela de dentro do ponto) |
| Gaveta no celular (ui_checks) | foco em Início, fecha com Esc, devolve o foco |
| 1440×900 | menu sem rolagem; DP `--luz`, MMR `--sombra` |
| 375×812 | primeiro item a 100 px; menu sem rolagem (33 px de folga); nenhum alvo < 40 px |
| Conta nova | Carreira e Ranked dizem "trancada" |
| Console, carga limpa | sem erro (os 401 do `ui_checks` são a tela de entrada antes do login) |

Com "Créditos" aberto, o menu passa a rolar em 1440×900 (947 de 900 px).

## Não foi feito
- A5: o dono ainda não disse se o menu agradou.
- Percurso do Guia no navegador (`guide_shots.py`) não foi rodado; só a checagem estática.
- Faixa de ambiente de teste do dota86-dev não medida no celular.
- Alvos < 40 px fora do menu, já existentes: "Patches anteriores" (Início) e "Ranking" (Ranked).
- Sem nota de patch, commit ou publicação (B-002).

## Árvore compartilhada
Durante o lote, outra conversa editava a Oficina (PLAN-031 B-002): `CombatShop.jsx`, `pages/workshop/`, `styles.css`,
`card-art.css`, `achievements.css`, `manual.js`, `package.json`, e partes de `tasks.js` e `anchors.js`. Este lote não
alterou os cinco primeiros. As checagens acima rodaram sobre a árvore com os dois trabalhos juntos. Um commit precisa
separar os dois.

## Dados locais
Contas `atena_menu_20261202` e `atena_menu_novo` (apagáveis).
