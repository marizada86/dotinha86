# SPEC-DOTA86-075 · Lotes E2-b, E2-c, E3, F, G, H, I e J (execução única, 2026-12-08)

Plano: `PLAN-DOTA86-075-execucao-unica-r1.md` (aprovado: "Aprovado"), adendos E2 e E3. Tudo atrás de `COMBAT_V2`;
valores provisórios, sem calibrar.

| # | Regra | Onde |
|---|---|---|
| B1 | High-ground do ancient ativo enquanto o defensor tem alguma barraca; torres do ancient levam ×0,5 nesse estado; mega creeps o tiram | `fights.ancient_high`, `hit_ancient` |
| B2 | Cada torre viva do ancient dá um tiro por rodada de abate num herói do outro lado (35% / 10%); morte sem abate de ninguém | `fights.tower_shots` |
| B3 | Peso 1,15 na luta de quem defende com high-ground (barraca ou ancient) | `fights.high_ground` |
| C1 | Replay mostra torres do ancient, high-ground (`high`), tiros (`shots`) e as frases | `timeline.js`, `BattleMap.jsx`, `MatchStats.jsx` |
| E3-a | Cada confronto traz `farm` (LH, patrimônio, XP, farmador e creeps por trilha) | `match_economy.farm_view` |
| E3-b | Painel de farm nas linhas dos times, com números animados e "+N" | `FarmCell.jsx` |
| E3-c | Ondas normal/super/mega no minimapa | `BattleMap.Creeps` |
| F | Vantagens entre heróis: leve 3%, forte 6%, soma limitada a ±12%, +10% de last hits na rota; dados provisórios em `data/seed/counters.json` | `catalog._counters`, `fights.counter_*` |
| G | INI, TRAVA, LETAL, TANQUE, SALVA, FUGA, FURA, IMUNE, EXPLODE, ÁREA, REFLETE, RECARGA (e CURA, VOLTA) na luta | `itemfx.py`, `fights.fight` |
| H | AURA, CURA, CERCO, TROPA, SPLIT, FARM, VOLTA, Aghanim | `itemfx.py`, `fights.resolve`, `match_economy` |
| I | Frases dos itens e do SPLIT, placar por fase no resumo | `timeline.highlights`, `MatchStats.PhaseBoard` |
| J | Medição de tempo e duração, sem calibrar bots | evidência |

Dados dos itens: `data/seed/item_fx.json` (71 itens, valores do PLAN-075 §8.3 e §8.4).
