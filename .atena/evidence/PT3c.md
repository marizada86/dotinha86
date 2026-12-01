---
id: PT3c
spec: SPEC-DOTA86-012 (PT3c: selo, filtro e console em Partidas; ui_checks do modo playtester)
date: 2026-12-01
tools: percurso Playwright (script de rodada, fora do git), tools/ui_checks.py --playtest, testes da API e do front
images: fora do git (scratchpad da rodada)
---

# PT3c: Partidas da conta playtester

## Peças

| Peça | Arquivo |
|---|---|
| Selo **Teste** na ficha; filtro Todas / Reais / Teste (só aparece quando há partida de teste), com vitórias e derrotas contadas dentro do filtro; ficha de teste mostra "nada creditado" no lugar das moedas e o nome dos lados sem "vs" | `web/src/pages/Matches.jsx` |
| Abrir uma partida casual em Partidas mostra o replay com o console de eventos (PLAN-011 §4.1); o bloco replay + console virou o componente `ReplayConsole`, usado também pela aba "Partida de teste" | `web/src/MatchConsole.jsx`, `web/src/pages/PlaytestMatch.jsx` |
| Início não mostra partida de teste nem a conta nas vitórias | `web/src/pages/Dashboard.jsx` (já no commit 73d2bd0) |
| PvE casual do playtester: link "Abrir no console" no resultado | `web/src/pages/Pve.jsx` |
| Comando de dev `dev_playtester USUARIO`: cria conta **nova** já marcada como playtester; só com DEBUG; recusa conta existente | `api/game/management/commands/dev_playtester.py`; o teste (`test_dev_playtester_command` em `api/game/tests.py`) já entrou no commit 73d2bd0 |
| `ui_checks --playtest NOVO`: cria `NOVO_<largura>` como playtester e mede quatro telas depois de usar (Sandbox com deck salvo, partida de teste com o console, Partidas filtrada em Teste, partida de teste aberta em Partidas) | `tools/ui_checks.py` |

## Resultado

| Critério | Resultado |
|---|---|
| U7 Partidas (percurso, 1440 × 900 e 390 × 844, 33/33) | sem partida de teste, o filtro não aparece; com duas, aparece "Todas (2) · Reais (0) · Teste (2)"; selo Teste e "nada creditado" nas duas fichas; filtro Teste e Reais corretos; contagem de vitórias dentro do filtro; ficha sem "vs" |
| Console em Partidas | a partida aberta lista todo o trace; o duelo mostra "a conta fecha" nos dois lados; o replay destaca o duelo escolhido; sem transbordo |
| Início | nenhuma partida de teste nas duas larguras |
| PvE casual (1440) | link "Abrir no console" aparece no resultado e abre a partida em Partidas com o console; Pontos e Fragmentos iguais antes e depois (160 → 160 P, 10 → 10 F). Em 390 o pacote inicial sorteado não fechou um deck (faltou um pro) e o passo foi pulado |
| `ui_checks --playtest` (360, 768, 1440) | as quatro telas: nenhum transbordo, contraste 0 abaixo da meta, foco sem contorno 0, clicável sem papel 0, fora do Tab 0. Único alvo < 40 px: a pílula do saldo no topo em 360 (56 × 33), que veio com o PLAN-014 e não é da PT3c |
| Testes | 127 da API (inclui `test_dev_playtester_command`); `test:guide`, `test:cards`, `test:sandbox`, `test:trace` ok; build ok |

## Observações

- Durante a rodada outra sessão editava o front (guia, `main.jsx`). As recargas do Vite deram erros falsos (`createRoot` chamado duas vezes, `removeChild`) e uma medição quebrada em 1440; a medição foi refeita e passou. O percurso do guia (`guide_shots`) não foi rodado: a PT3c não mexe no guia e o guia estava em edição.
- Motor: `test_collector.AchievementTests.test_ids_unique_and_fields` falha (id `primeiro-deck` repetido em `engine/dota86/achievements.py`, do commit 73d2bd0). Não é da PT3c.
- A pílula do saldo no topo tem 33 px de altura em 360; a Bíblia §10 pede 40 px. Fica para a frente do PLAN-014.
