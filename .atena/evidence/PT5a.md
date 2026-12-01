---
id: PT5a
spec: SPEC-DOTA86-012 (PT5a: Arena do playtester)
date: 2026-12-01
tools: percurso Playwright (script de rodada, fora do git), tools/ui_checks.py, testes da API
images: fora do git (scratchpad da rodada)
---

# PT5a: Arena do playtester

O que já vinha do M2.2 (`api/game/pvp.py`): defesas de playtester fora da busca, desafio do playtester casual (sem
ranking, sem mexer no defensor, com "teria ganho") e playtesters fora da tabela do ranking.

## Peças desta rodada

| Peça | Arquivo |
|---|---|
| Ranking: o playtester não recebe posição ("você"), mesmo com registro de Rating (criado ao procurar oponentes); antes aparecia "Nº no ranking" | `api/game/pvp.py` (`ranking`), teste em `api/game/test_playtest_pvp.py` |
| Arena para o playtester: cartão "Fora do ranking" no lugar da patente; texto da defesa sem prometer desafios; aviso no bloco Desafiar; jogadores marcados "jogador · teste, sem ranking"; resultado com "Não conta no ranking, e o defensor não ganha nem perde nada" e o "teria ganho"; link "Abrir no console" | `web/src/pages/PvpPage.jsx`, `web/src/Replay.jsx` |

## Resultado

| Critério | Resultado |
|---|---|
| PV1 (ranking) | teste: com o playtester no maior Rating, a tabela só tem o outro jogador, o playtester não tem posição e o outro fica em 1º. No navegador: o playtester não aparece no ranking depois de desafiar |
| PV2 (desafio) | percurso (1440 e 390, contra `pvp_def_b` e `pvp_atk`): resultado com selo Teste e "Não conta no ranking"; ranking inteiro igual antes e depois (nomes e pontos); saldo do playtester igual |
| PV4 (console) | "Abrir no console" abre a partida da Arena em Partidas com o console de eventos |
| Percurso | 23/23, sem erros no console |
| Arena de conta normal (regressão) | `ui_checks --pages pvp` com `pvp_atk` em 360 e 1440: sem transbordo, contraste, foco e papéis sem achados; único alvo pequeno: a pílula do saldo no topo (PLAN-014) |
| Testes | PvP (12) ok; suíte da API: 135, com 1 falha em `CardArtTests` vinda do trabalho de arte de times em andamento (PLAN-015, outra sessão), não da PT5a; `test:guide` e build ok |

## Observação

Durante a rodada outra sessão reiniciou a API e rodou a suíte num container próprio (`docker compose run`), que usa o
mesmo banco de teste. Rodar duas suítes ao mesmo tempo derruba uma delas: esperar o container `api-run` sair.
