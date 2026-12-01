---
id: PT5b
spec: SPEC-DOTA86-012 (PT5b: defesa real como lado B)
date: 2026-12-01
tools: percurso Playwright (script de rodada, fora do git), tools/ui_checks.py --playtest, testes da API, do motor e do front
images: fora do git (scratchpad da rodada)
---

# PT5b: defesa real como lado B da partida de teste e do lote

## Peças

| Peça | Arquivo |
|---|---|
| `GET /api/playtest/defenses[?sandbox=ID\|deck=ID]`: defesas ativas de não-playtesters (mesma regra da busca do PvP), ordenadas pela distância ao índice de força do lado A (sem A, do maior índice para o menor), até 50, com nome, índice, time, tática e heróis | `api/game/sandbox.py` (`defenses`, `_defense`), `api/game/playtest_views.py`, `api/game/urls.py` |
| Lado B `{"defense": id}` na partida de teste e no lote: usa o retrato congelado; recusa a própria defesa, a de playtester e a inativa; nada do defensor é lido para escrita (Rating, Pontos, Ledger, `last_challenged`) | `sandbox._side` |
| Seletor do lado B ganha o grupo "Defesas reais (o defensor não é afetado)", relido quando o lado A muda | `web/src/pages/PlaytestMatch.jsx` |
| Testes | `api/game/test_playtest_pvp.py` (`DefenseAsSideBTests`) |

## Correção junto

O commit da PT4 (e1d25b2) levou o `api/game/sandbox.py` com acentos estragados em 32 linhas (uma edição pelo
`Get-Content`/`Set-Content` do PowerShell 5.1, que lê arquivo sem BOM como ANSI): o jogador veria "Deck do sandbox
invÃ¡lido" e "Ã—" no nome da partida de teste. O arquivo foi corrigido linha a linha (só as linhas estragadas) e
comparado com a versão anterior à PT4: a diferença é só o que a PT4 e a PT5b mudaram de propósito. Os outros arquivos
das rodadas PT3c–PT5b foram varridos e estão limpos.

## Resultado

| Critério | Resultado |
|---|---|
| PV1 | a lista não traz a própria defesa nem a de outro playtester; desafiar essas defesas pela partida de teste dá 400; 403 sem a permissão |
| PV2 | teste: depois de duas partidas, uma sem variação, um lote de 50 e abrir uma seed, o defensor tem os mesmos Pontos, Fragmentos, Rating, vitórias e derrotas de defesa, `last_challenged`, hash do retrato e Ledger. Percurso: o mesmo conferido no banco antes e depois, nas duas larguras |
| PV3 | mesma seed (42) → mesmo log, na API e no navegador ("Rejogar com a seed 42"); o lote de 50 contra a defesa roda e abrir uma seed dá o mesmo resultado do lote |
| Percurso (1440 × 900 e 390 × 844) | 21/21, sem erros no console: lista de defesas reais (`pvp_def_b`, `pvp_def_c`, `pvp_def_a`, `pvp_atk`) ordenada pela distância ao índice do lado A; grupo no seletor; partida, rejogar, lote, abrir seed; sem transbordo |
| `ui_checks --playtest` (360 e 1440) | as seis telas do modo playtester sem achados; único alvo pequeno: a pílula do saldo no topo (PLAN-014) |
| Testes | 137 da API (suíte inteira); 123 do motor; `test:guide`, `test:cards`, `test:sandbox`, `test:trace`, `test:report` ok; build ok |

## Fecha o PLAN-DOTA86-011

PT0–PT5 feitas (SPEC-DOTA86-012 em FEITA). Fora do plano: Q9 no mercado (M3).
