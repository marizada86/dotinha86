# Evidência · PLAN-DOTA86-077 (r2) · Farm por herói, log, cartão do herói, cor de slot e streaks (N1 a N6)

Aprovado pelo dono em 2026-12-09 ("Aprovado, 1 commit"), com as recomendações ★ de D1 a D10. Tudo atrás de `COMBAT_V2`; números provisórios, sem calibrar a partida.

## O que mudou
- **N1, motor:** `data/seed/farm_profile.json` (índices `lh_index` e `xp_index` por herói, derivados do Dotabuff, 7 dias, Escolha Livre, todas as faixas, lido em 2026-12-09).
  `Catalog.farm_profile` (só com a chave ligada), `Economy.farm_weight` e `rules.LH_POS_WEIGHT` (peso de last hits por posição, provisório). Chave desligada: nada muda.
  O filtro por posição do Dotabuff não respondeu sem login (as 5 páginas voltaram iguais), então os índices usam a mistura de posições (alternativa do D2).
- **N3, replay e cartão:** `farm.cash` (ouro em caixa) por herói, trocado no `swap_sides`. Cartão: K/D/A, ouro atual com as variações subindo (`+abate`, `+assistência`, `+farm`,
  `−morte`, `−compra` em cinza), itens e nível; o patrimônio e o nível ficam na dica.
- **N5:** tokens `--slot-1` a `--slot-5` em `styles.css`; anel do slot no ícone, no marcador do mapa (o lado do time fica no fio de dentro), nome, K/D/A, LH, ouro e variações.
- **N4:** os creeps saíram das rotas. Selo `S` ou `M` junto à barraca do lado que sofre e legenda sob o mapa ("Creeps contra você: cima normal · meio super · ...").
- **N6:** `heroState.js` (derivado dos abates do replay): sequência de 3 a 10+, multi-abate de 2 a 5 no mesmo confronto, primeiro abate e corte de sequência, faixa no mapa
  e contador de chama no cartão. Nomes próprios em português.
- **N2:** no resumo: colunas GPM, XPM e maior sequência/multi-abate, gráfico de vantagem de ouro e XP, linha do tempo (primeiro abate, sequências, multi-abates, estruturas caídas).
  A linha "por que" de cada confronto já existia em `highlights` (counters, high-ground, itens).

## Medição (200 partidas do motor, chave ligada, sem calibrar)
| | pos 1 | pos 2 | pos 3 | pos 4 | pos 5 |
|---|---|---|---|---|---|
| LH: Dotabuff | 33% | 26% | 22% | 11% | 8% |
| LH: motor antes | 28% | 27% | 28% | 12% | 5% |
| LH: motor agora | 32% | 27% | 22% | 11% | 8% |
| Ouro: Dotabuff (GPM) | 25% | 23% | 21% | 17% | 15% |
| Ouro: motor agora | 28% | 23% | 21% | 15% | 14% |

Duração: mediana 54,2 min (antes 52,0), p95 60,8, máximo 65,2. O ouro da pos 1 subiu de 26% para 28% por consequência do LH maior; não recalibrei.

## Verificação
| Item | Resultado |
|---|---|
| Motor `pytest tests` | 397 passaram (novos: `test_farm_profile.py`; `test_combat_economy.py` adaptado aos índices) |
| Front, todas as suítes `npm run test:*` | passaram (`check_battle.mjs` ganhou: contraste e distinção das 5 cores de slot, sequência encerrada igual à do motor, ouro de abate, assistências, ouro em caixa, linha do tempo e série de vantagem) |
| `npm run build` | ok |
| API `manage.py test game` (chave desligada) | 742 testes, OK, 1 pulado |
| Captura da batalha completa (headless Edge, amostra v2) | vista: anéis de slot, faixa de sequência, selos S/M e legenda; ver pendências |

## Pendências (não verificadas)
- Playtest do dono: cartão com 5 heróis por lado em largura real e em 375 px; as linhas ficam apertadas, com nomes cortados em painel estreito.
- As variações de ouro de compra usam `buys[].cost` da loja; não conferi a soma contra o ouro em caixa.
- Streaks e limiares de memória do Dota (3 a 10 abates; multi-abate 2 a 5), ainda a confirmar na Liquipedia. Nomes são próprios, não os do anunciador.
- Índices de farm pela mistura de posições; se o Dotabuff liberar o filtro, refazer por posição.
- Sem som de anunciador (fora do escopo).
