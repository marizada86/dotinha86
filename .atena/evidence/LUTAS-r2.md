---
id: LUTAS-r2
spec: SPEC-DOTA86-030 (B-007a, motor ainda desligado)
data: 2026-12-02
verificação: feita pelo mesmo assistente que implementou (não é revisão independente)
---

# B-007a · preparação da partida por lutas

## Entregue (commit local autorizado em 2026-12-02; não publicado)
- Testes da API aceitam o formato do motor ligado.
- Manual: texto próprio para as lutas (`fights_on`); Guia: motivo da Missão 1 (`match_engine` em `/api/me`).
- Virada no late: a regra serve como está; teste novo. Com a chave desligada nada muda na tela.

## Verificado
| Verificação | Resultado |
|---|---|
| Motor | 201 OK |
| API, chave desligada / ligada | 374 OK (1 pulado) nas duas |
| `npm run test:*` (11) | OK; o do Manual confere os dois textos |
| Tela, motor ligado, site isolado (banco apagado depois) | Carreira e Ranked com janela e resumo; teamfight 5x5 com a faixa em 390 px; resumo sem rolagem lateral; histórico da Ranked; Manual a 1440; motivo da Missão 1 no Guia |

## Medições (160 decks, 1.500 pares, 40 partidas por lutas por par; Python local)
| Índice calculado em | acerta o favorito | mediana \|vitória − 50%\| até 1,5 | tempo por deck | 20 bots |
|---|---|---|---|---|
| duelos (o de hoje) | 88,3% | 25 p.p. | 0,30 s | 6 s |
| lutas, 20 partidas por etapa | 99,3% | 15 p.p. | 1,67 s | 34 s |
| lutas, 10 partidas por etapa | 99,0% | 15 p.p. | cerca de metade (não cronometrado) | — |

Só entram no acerto os pares com favorito claro (60% ou mais). O critério MM1 pede mediana até 20 p.p.: o índice em
duelos **reprova**. A recomendação anterior (manter em duelos) valia só se ele previsse as lutas; não vale.
Escala da vitória esperada que melhor se ajusta: 1,3 a 1,4 (hoje 0,52).
No site local (contêiner): definir defesa 2,9 s; listar oponentes 2,6 s.

## Carreira: vitória do deck de referência (200 decks por etapa; decks sem 5 posições descartados)
| Etapa | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| alvo | 95 | 93 | 90 | 88 | 85 | 65 | 20 | 60 | 55 | 50 | 80 | 70 | 60 | 55 | 50 | 80 | 70 | 60 | 55 | 50 |
| duelos | 95 | 90 | 86 | 88 | 86 | 68 | 16 | 60 | 60 | 54 | 84 | 68 | 66 | 60 | 52 | 82 | 74 | 68 | 56 | 46 |
| lutas | 99 | 93 | 82 | 66 | 72 | 48 | 4 | 33 | 32 | 31 | 62 | 60 | 44 | 30 | 38 | 95 | 56 | 46 | 37 | 32 |

Com as lutas a Carreira fica bem mais difícil da etapa 4 em diante; a 7 vira um muro de 4%. Nada recalibrado.

## Não coberto
Tutorial passo a passo com a janela; teamfight a 1440; Ranked contra humano; Manual a 390; VPS; leitor de tela;
`ui_checks`. O console do playtester não lê o formato novo e o botão "sem variação" fala em duelo (fora do lote).
