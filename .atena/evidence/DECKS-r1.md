# DECKS-r1 — Decks no celular: nome e tática atrás de "Ajustes" (TELAS-r1, item 1)

Data: 2026-12-01 · aprovado pelo dono ("recomendações aprovadas")

## Mudança (`web/src/pages/Decks.jsx`, `web/src/styles.css`)
- Até 768 px o cabeçalho do deck mostra uma linha com o resumo ("gasto · Equilibrada") e o botão **Ajustes**, que
  abre e fecha os campos Nome e Tática (`aria-expanded`/`aria-controls`). Carta de time, Poder, "Preencher com a
  coleção" e "Salvar" ficam sempre à vista; os passos do Guia (`decks.autofill`, `decks.power`, `decks.save`) não
  mudam. Nenhum passo aponta para `decks.tactic`.
- Acima de 768 px nada muda.
- O rótulo "Preencher com a coleção" fica inteiro, porque o Manual, as dicas do colecionador e o PvE citam esse texto.

## Medição (`generated/decks-r1/`)
| Largura | Cabeçalho antes → depois | 1ª lane antes → depois |
|---|---|---|
| 360 | 354 → **246** px (aberto: 406) | 556 → **448** px |
| 768 | → 198 px (aberto: 358) | → 448 px |
| 1440 | 106 px (igual) | 311 px (igual) |

`ui_checks decks @360/@1440`: 0 transbordo, 0 alvos < 40 px, 0 contraste abaixo da meta, foco sem falhas.
`test:guide` ok; `vite build` ok.
