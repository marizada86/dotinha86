# VIP-r1 — DOTA86+ no celular: comparação numa tabela só (TELAS-r1, item 3)

Data: 2026-12-01 · aprovado pelo dono ("recomendações aprovadas")

## Mudança (`web/src/pages/Marizetes.jsx`, `web/src/home.css`)
- Até 640 px os dois cartões empilhados (Gratuito, DOTA86+) dão lugar a uma tabela de 3 colunas (regra, Gratuito,
  DOTA86+), com `th scope` em linhas e colunas e o selo "seu plano" na coluna certa. Os números são os mesmos `ROWS`
  dos cartões (vindos do motor). Acima de 640 px nada muda.

## Medição (`generated/vip-r1/depois-*.png`)
| Largura | Comparação antes → depois | Painel seguinte |
|---|---|---|
| 360 | ≈ 870 → **585** px | 1 017 → **730** px (a comparação inteira cabe na 1ª dobra de 740) |
| 640 | → 452 px | 645 px |
| 1440 | 441 px (igual) | 585 px (igual) |

`ui_checks marizetes @360/@1440`: 0 transbordo, 0 alvos < 40 px, foco sem falhas, 0 contraste abaixo da meta.
Ressalva: a 360 o `ui_checks` mediu só 4 elementos de contraste (mede cedo nessa largura, como nas outras telas desta
rodada). As cores da tabela são as mesmas dos cartões (`--texto-2` nos rótulos, `--ouro` no DOTA86+).
`test:manual` e `vite build` ok.
