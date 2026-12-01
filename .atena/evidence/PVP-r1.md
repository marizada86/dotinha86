# PVP-r1 — Arena no celular: Desafiar antes da defesa (TELAS-r1, item 2)

Data: 2026-12-01 · aprovado pelo dono ("recomendações aprovadas")

## Mudança (`web/src/pages/PvpPage.jsx`, `web/src/play.css`)
- Até 768 px a ordem passa a ser: patente, **Desafiar**, resultado da partida, Sua defesa, Ranking (via `order`;
  o par patente/defesa usa `display: contents`). Acima de 768 px nada muda (patente e defesa lado a lado).
- Texto da defesa encurtado para uma frase: "O deck que outros jogadores desafiam. Fica congelado como está agora e
  não gasta durabilidade." (o resto está no Manual, pelo "?" da tela). O texto do modo playtester não muda.

## Medição a 360 px (`generated/pvp-r1/depois-*.png`)
| | antes | depois |
|---|---|---|
| Desafiar | 677 px | **316 px** |
| Sua defesa | 317 px | 484 px |
| 1440 px | Desafiar em 398, defesa em 128 | igual |

`ui_checks pvp @360/@1440`: 0 transbordo, 0 alvos < 40 px, 0 contraste abaixo da meta, foco sem falhas.
`test:guide`, `test:manual` e `vite build` ok.
