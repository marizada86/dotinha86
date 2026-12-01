---
id: MAN-r2
spec: SPEC-DOTA86-014 (MAN2: "?" nas telas e "Saiba mais" nas tarefas)
date: 2026-12-01
tools: percurso Playwright com as medidas do tools/ui_checks.py (script de rodada, fora do git; conta de teste pvp_atk, só leitura), tools/ui_checks.py, tools/guide_shots.py, npm run test:manual
images: fora do git (scratchpad da rodada)
---

# MAN2: ligações do Manual

## Peças

| Peça | Arquivo |
|---|---|
| Mapas declarados: tela → seção (`HELP_PLACES`, 9 lugares) e tarefa do Guia → seção (`TASK_SECTION`, 15 tarefas) | `web/src/guide/manual.js` |
| Botão "?" ao lado do título (círculo dourado, 32 px; 40 px no celular), nome acessível "Como funciona: <seção> (abre o Manual)", abre o Manual na seção | `web/src/guide/HelpLink.jsx`, `web/src/guide/manual.css` |
| "?" em Decks, Coleção, Loja, Oficina, Circuito PvE, Arena PvP, DOTA86+ e Marizetes, Partidas e no Replay | `web/src/pages/{Decks,Collection,Shop,CombatShop,Pve,PvpPage,Marizetes,Matches}.jsx` |
| "Saiba mais" em cada tarefa do Guia, abrindo a seção certa | `web/src/pages/GuidePage.jsx` |
| Ao fechar a lateral, o foco volta ao "?" que a abriu | `web/src/main.jsx` |
| `test:manual` (MN6): toda ligação aponta para seção que existe; toda tarefa do mapa existe no Guia; todo `<HelpLink place>` usado nas páginas está declarado e todo lugar declarado está numa página | `web/scripts/check_manual.mjs` |
| `guide_shots` passa a clicar "Mostrar como" (a tarefa agora tem dois botões) | `tools/guide_shots.py` |

## Resultado

| Critério | Resultado |
|---|---|
| MN6 (percurso 1440 × 900 e 360 × 780: 43/43, sem erros no console) | nas 9 telas, o "?" abre a lateral na aba Manual com o foco no título da seção certa; Esc fecha e devolve o foco ao "?"; 15 "Saiba mais" nas tarefas; o da Forja abre a Oficina; sem transbordo |
| `test:manual` | 9 seções, 22 termos, 129 números do motor, 9 "?" nas telas, 15 "Saiba mais"; ok |
| `ui_checks` nas 8 páginas com "?" (360 e 1440, `pvp_atk`) | sem achados; único alvo pequeno: a pílula do saldo no topo (PLAN-014) |
| Medidas com o Guia aberto em Tarefas (com "Saiba mais") e na Loja com o "?" | sem achados além da pílula |
| Regressão do Guia | `guide_shots` com conta nova: a primeira rodada falhou (30 falhas: o seletor da ferramenta clicava "o botão" da tarefa e agora são dois); corrigido o seletor, 156 passos, 0 falhas; erros de console: 401 do login e um `createRoot` de recarga do Vite (outra sessão editando o front); `test:guide` ok |
| Build | ok |

## Fecha o PLAN-DOTA86-016

MAN0 (dc7ecd2), MAN1 (13fd085) e MAN2 feitas: o Guia tem o Manual do jogo, com os números do motor, busca,
glossário, âncoras por seção e ligações a partir das telas e das tarefas.
