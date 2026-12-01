# COL-r1 — Coleção: filtros atrás de um botão

Data: 2026-12-01 · pedido do dono: "deve haver um botão de filtro para aparecer as opções. Está preenchendo demais a
tela de Coleção" (captura a 1672 px, com o painel de filtros ocupando cerca de 270 px antes das cartas).

## Mudança (`web/src/pages/Collection.jsx`, `web/src/styles.css`)
- Uma barra só: busca, botão **Filtros**, "Limpar" (só com filtro ligado), ordem e "Desmontar cartas".
- O botão Filtros abre e fecha o painel com os chips (Raridade, Atributo, Posição, Estado). Começa fechado, usa
  `aria-expanded`/`aria-controls`, mostra quantos filtros estão ligados e fica realçado (ouro) quando há algum.
- Filtro ligado continua valendo com o painel fechado; o número no botão avisa.

## Medição (`generated/col-r1/`)
| | painel fechado | painel aberto, filtro Rara |
|---|---|---|
| 1440 px: topo das cartas | 270 px | 442 px |
| 360 px: topo das cartas | 412 px | 716 px |

`ui_checks colecao @360/@1440`: 0 transbordo, 0 alvos < 40 px, 0 contraste abaixo da meta, foco sem falhas.
`test:guide` ok (nenhuma marca do Guia aponta para os chips); `vite build` ok.
