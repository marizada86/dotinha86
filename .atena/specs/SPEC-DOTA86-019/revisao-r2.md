---
id: SPEC-DOTA86-019 r2 (revisão)
status: DRAFT (aguarda o dono; falta a medição M-1; nada mudou no jogo)
base: SPEC-DOTA86-019 (D1 a D6 aprovadas em 2026-12-02), SPEC-DOTA86-040, RANK-INDICE-r1, MMR-r1 a r3
---

# MMR: o que envelheceu desde a spec

O que a SPEC-019 já decidiu continua: MMR inteiro desde 2000, calibração de 10 partidas em dobro, medalhas e estrelas,
oponente sorteado, defesa não mexe, bot ±10, quem já jogou calibra de novo e mantém V/D.

## Atualizações (sem decisão nova)
| Ponto | Era | Agora |
|---|---|---|
| Escala do índice | 0–20 | 0–25, bots calibrados |
| Previsão pela força | 0,52 | 2,2 (não muda o MMR, que usa a diferença de MMR) |
| Preâmbulo da Q12 | "a busca é cancelada" | vale o corpo da §2: **bot**, ±10 |
| Migração | número livre da época | a próxima depois da `0032` |
| Ranking | — | mantém o selo Fundador; playtester segue fora |
| "Ranqueada" | exige índice a ±3,0 | sai a lista; vale a faixa do sorteio |
| `tools/mmr_sim.py` | índice antigo | precisa rodar de novo na escala nova |

## Dois problemas
1. **Faixa de força larga demais.** `MMR_INDEX_BAND = 8,0`. Na escala nova, com 6 a 12 pontos de diferença o mais forte
   vence 96% (RANK-INDICE e SPEC-040). Como o MMR só olha a diferença de MMR, o sorteio entregaria partidas decididas.
   Ponto de partida para medir: **3,0** (o mais forte vence cerca de 71–74% no limite).
2. **Pouca gente.** O dota86-dev tem **9 contas** (backup de 2026-12-03), nem todas com defesa. Quase toda busca cairá em
   bot, e partida contra bot **não conta na calibração**: pela regra atual, é provável que ninguém ganhe medalha.

## M-1 · medição antes de construir
`mmr_sim.py` na escala nova, com faixas 2,0, 3,0, 4,0 e 8,0 e populações de **5**, 10, 50 e 500: critérios S1 a S4 e a
proporção de partidas sem pessoa. Evidência `MMR-r4`.

## Decisões do dono
| Id | Pergunta | Recomendação | Alternativas |
|---|---|---|---|
| R1 | Faixa de força do sorteio | a menor da M-1 que passe S1 a S4 sem aumentar muito as partidas contra bot (partida: 3,0) | manter 8,0 |
| R2 | Calibração com pouca gente | **partida contra bot conta como uma das 10** (continua ±10, sem dobro) | como hoje (só pessoas); calibração de 5 |
| R3 | Quando construir | **depois de haver mais jogadores**: M-1 agora, M5.2 a M5.4 quando o dev tiver cerca de 10 defesas ativas | construir já |
| R4 | Pedido ao site (faixas das métricas) | enviar já, porque trava o pacote | enviar só na hora de publicar |

R2 muda uma regra que o dono fixou em 2026-12-02 ("sem contar como uma das 10 partidas dela").

## Pendência externa
O `PEDIDO-para-conversa-do-site-faixas-de-mmr-dota86.md` consta como **não enviado**. Não conferido se o site já trata.
