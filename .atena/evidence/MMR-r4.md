# MMR-r4: faixa de força na escala nova (2026-12-03)

`tools/mmr_sim.py --index-bands 2,3,4,8` (semente 86, 500 decks, 300 rodadas, faixa de MMR 500; bot ±10 incluído).
Dados em `MMR-r4.json`. Correlação índice × habilidade: 0,99. Feito pelo mesmo assistente.

| Faixa | S1 (ordena; ≥ 0,6) 5 / 10 / 50 / 500 | S2 (separa; ≥ 400) | Buscas em bot (5 / 10) | Passa |
|---|---|---|---|---|
| 2,0 | 0,20 / 0,34 / 0,37 / 0,34 | 223 / 283 / 259 / 306 | 42% / 24% | não |
| 3,0 | 0,34 / 0,29 / 0,50 / 0,47 | 352 / 241 / 416 / 347 | 27% / 17% | não |
| 4,0 | 0,44 / 0,57 / 0,64 / 0,62 | 510 / 574 / 558 / 503 | 22% / 11% | só com 50 e 500 |
| **8,0** | **0,84 / 0,95 / 0,97 / 0,97** | 998 / 1350 / 1033 / 740 | 21% / 4% | **todos** |

S3 e S4 passam em todos os casos.

**Terminam a calibração em 30 buscas, contando só pessoas** (faixa 8,0): 95% com 5 jogadores, 100% com 10 ou mais.
Contando bot, 100%.

**Leitura:** com faixa estreita, quase todo mundo enfrenta gente igualmente forte, e o MMR não tem como separar quem é
forte de quem é fraco. A proposta anterior (3,0) estava errada.

**Limites:** na simulação todos têm defesa e jogam toda rodada; o limite de 3 partidas por defensor por dia não é
simulado; decks fixos. Com faixa 8,0 há partidas bem desiguais no começo, até o MMR de cada um se afastar.
