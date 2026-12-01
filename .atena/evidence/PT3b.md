---
id: PT3b
spec: SPEC-DOTA86-012 (PT3b: partida de teste e console de eventos)
date: 2026-12-01
tools: percurso Playwright (script de rodada, fora do git), funções do tools/ui_checks.py sobre a tela da partida, npm run test:trace, tools/guide_shots.py
images: .atena/generated/pt3b-r1 (fora do git)
---

# PT3b: partida de teste e console de eventos

## Peças

| Peça | Arquivo |
|---|---|
| Aba "Partida de teste" no modo playtester: A = sandbox ou deck real; B = bot de qualquer etapa ou sandbox (espelho); seed; Sem variação; Rejogar com a mesma seed | `web/src/pages/PlaytestMatch.jsx`, `web/src/pages/Playtest.jsx` |
| Console: lista do `Match.trace`, filtros (tipo, lane, lado), busca por herói, detalhe de cada tipo (duelo com a conta completa e "a conta fecha", loja, ouro, fase, trono, resultado; o "teria ganho" aparece quando a partida o traz) | `web/src/MatchConsole.jsx`, `web/src/trace.js` |
| Sincronia: o duelo do replay ganha "Ver conta"; escolher no console destaca e rola o replay, e vice-versa | `web/src/ReplayBoard.jsx`, `web/src/Replay.jsx` |
| Checagem do console contra partidas reais do motor (fixture com 3 partidas: com rolagem, sem rolagem e com trono) e teste de fixture velho | `web/scripts/check_trace.mjs` (`npm run test:trace`), `tools/trace_fixture.py`, `tests/fixtures/trace_sample.json`, `tests/test_trace.py` |

Os decks entram pela versão salva. Para medir uma mudança isolada: salvar no Sandbox e "Rejogar com a seed N".

## Resultado (51/51 no percurso, 1440 × 900 e 390 × 844)

| Critério | Resultado |
|---|---|
| U4 partida | bot da última etapa (20) sem trava de progresso; **mesma seed → mesmo log** (424242); espelho sandbox × sandbox; **sem variação** marcado na partida (`replay.playtest.no_variance`), todas as rolagens = 1 e "Rejogar sem variação" repete o log; nada creditado (0 Pontos, 0 Fragmentos) |
| U5 console | lista todos os eventos do trace (11 de 11); filtros de tipo, lane (Mid × Mid), lado (B) e busca por herói; **todo duelo mostra "a conta fecha" nos dois lados**; detalhe de loja, ouro e resultado. `test:trace`: 22 duelos de 3 partidas do motor fecham (±0,05) |
| U6 sincronia | console → replay: o duelo fica destacado e à vista; replay → console: o evento fica marcado; no celular, a conta vem à vista ao tocar "Ver conta" |
| Acessibilidade da tela da partida (JS do `ui_checks` depois de jogar, 360 e 1440) | nenhum transbordo, alvo < 40 px, texto abaixo do contraste, foco sem contorno, clicável sem papel ou fora do Tab |
| Replay do PvE (regressão) | percurso do guia (`guide_shots`, conta nova): 133 passos, 0 falhas; "Primeiro combate" passa pelo replay compartilhado nas duas larguras; resultado igual ao da PT3a |
| Testes | 109 da API; 100 do motor (+1: fixture do trace em dia); `test:guide`, `test:cards`, `test:sandbox`, `test:trace` ok; build ok |

## Ajustes feitos durante a rodada

- "Sem variação": a API do PT2 guarda seed 0 e marca `no_variance`; o front passou a ler a marca (antes mostraria "seed 0").
- O rótulo da seed envolvia a caixa "Sem variação" (o campo ganhava o nome errado); "Sem variação" virou botão de alternar, com 40 px no celular.
- A linha do duelo era clicável sem papel acessível: ficou só o botão "Ver conta".
- No celular, os resumos "Loja…" e "Detalhes da partida" do replay tinham 20 px de altura: passam a 40 px (vale também para o replay do PvE e do PvP).
- O replay não rola mais sozinho quando a escolha nasce nele (no celular, deixava a conta fora da vista).

## Observação

A partida de teste do sandbox (`/api/playtest/battle`, PT2) não calcula o "teria ganho"; só a partida casual do PvE
com deck real (`battle_pve`) calcula. O console mostra o valor quando a partida o traz. Se quiser o "teria ganho" também
no sandbox contra bot, é uma mudança pequena na API (fica para o PT4 ou para quando você pedir).
