---
id: PT4
spec: SPEC-DOTA86-012 (PT4: lote e ferramentas)
date: 2026-12-01
tools: percurso Playwright (script de rodada, fora do git), tools/ui_checks.py --playtest, testes da API, do motor e do front
images: fora do git (scratchpad da rodada)
---

# PT4: lote, pacote de reprodução e ferramentas da conta

## Peças

| Peça | Arquivo |
|---|---|
| Lote de 50, 200 ou 1000 partidas com seeds seguidas, rodado na própria requisição (decisão do dono, 2026-12-01); a trava da conta garante um lote por vez; 5.000 partidas de lote por dia; guarda os dois decks como estavam, a faixa de seeds e o agregado (vitórias, motivo, fase final, barra média por fase, e por seed: venceu, motivo, fase); Ledger `playtest_batch` | `api/game/sandbox.py` (`batch`, `summarize`), `PlaytestBatch` em `api/game/models.py`, migração `0014` |
| Abrir uma seed do lote: recalcula com os decks guardados no lote, com trace e console | `sandbox.open_batch_match`, `POST /api/playtest/batch/<id>/open` |
| "Teria ganho" também na partida de sandbox contra bot (mesma conta do PvE casual) | `sandbox._would_get` |
| Versões do motor e do catálogo (hash curto do código do motor e dos JSON do catálogo) em toda partida de teste e lote | `sandbox.versions`, `GET /api/playtest/versions` |
| Ferramentas da conta: zerar limites do dia e definir etapa (`pve_cleared`), sem crédito de moeda; Ledger `playtest_reset` e `playtest_stage` | `sandbox.reset_day`, `sandbox.set_stage`, `POST /api/playtest/tools` |
| Rotas da PT4 num módulo próprio (mesma permissão do PT2) | `api/game/playtest_views.py`, `api/game/urls.py` |
| Front: seção Lote na aba Partida de teste (tamanho, seed inicial, uso do dia, agregado, lista de seeds com filtro e "Abrir"); "Copiar para relatório" no console (com o evento escolhido) e no lote; aba Ferramentas | `web/src/pages/PlaytestBatch.jsx`, `web/src/report.js`, `web/src/MatchConsole.jsx`, `web/src/pages/PlaytestTools.jsx`, `web/src/pages/Playtest.jsx`, `web/src/pages/PlaytestMatch.jsx`, `web/src/styles.css` |
| Checagens | `api/game/test_playtest_batch.py`, `web/scripts/check_report.mjs` (`npm run test:report`), `tools/ui_checks.py --playtest` (mais duas telas: lote e ferramentas) |

## Resultado

| Critério | Resultado |
|---|---|
| PL1 agregado | o lote de 50 (seed 1000, bot da etapa 10) bate com o motor rodado direto: vitórias, motivos, fases, barra média do early e a lista de seeds (`test_pl1_summary_matches_engine`). No navegador, o texto "A venceu X de 50" e "seeds 1.000–1.049" bate com a API |
| PL2 limites | tamanho fora de 50/200/1000 dá 400; com 4.900 usadas, um lote de 200 dá 400 com "restam 100" e um de 50 passa; 403 em toda rota nova sem a permissão; o lote não grava partidas; Pontos, Fragmentos, cartas e contadores intactos |
| PL3 reprodução | abrir 5 seeds do lote dá o mesmo resultado (venceu, motivo, fase) que elas tiveram no lote; seed fora da faixa dá 400. No navegador: "Abrir" na lista mostra a partida com console e a nota "partida do lote #N"; o "Rejogar" some (a partida já vem dos decks do lote) |
| PL4 ferramentas | zerar limites leva baús, Forja e recompensa cheia a 0; definir etapa 9 grava `pve_cleared = 9`; etapa 999 e ferramenta desconhecida dão 400; Ledger `playtest_reset` e `playtest_stage` com delta 0. No navegador: confirmação, avisos e "agora: 5 de 20" |
| Pacote de reprodução | o JSON copiado traz seed, lote, etapa, os dois decks (retrato v1), as versões iguais às de `/api/playtest/versions` e o evento escolhido no console; o do lote traz a faixa de seeds e o agregado sem a lista |
| Teria ganho | aparece no detalhe do evento "resultado" da partida de sandbox contra bot; o espelho não tem |
| Percurso (1440 × 900 e 390 × 844) | 35/35, sem erros no console; nada creditado (saldo igual ao do kit inicial da conta) |
| `ui_checks --playtest` (360, 768, 1440) | as seis telas do modo playtester: sem transbordo, contraste 0 abaixo da meta, foco sem contorno 0, clicável sem papel 0, fora do Tab 0. O chip "50" do lote tinha 36 px de largura em 360 e foi corrigido (mínimo de 48 px). Único alvo pequeno: a pílula do saldo no topo (do PLAN-014) |
| Tempo | 1000 partidas no container: 2,25 s; agregado de um lote de 1000: 24 KB |
| Testes | 134 da API (+5); 123 do motor; `test:guide`, `test:cards`, `test:sandbox`, `test:trace`, `test:report` ok; build ok |

## Observações

- O nome `.pt-tools` já era das ferramentas de carta do editor (PT3a); a seção nova usa `.pt-account`.
- O lote não calcula o "teria ganho" por partida (depende dos contadores do dia, que mudam a cada partida numa conta
  normal); a partida aberta do lote calcula.
