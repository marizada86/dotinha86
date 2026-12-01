# UI-r8 — ui_checks mede a tela pronta; passada completa depois do TELAS-r1

Data: 2026-12-01 · aprovado pelo dono ("recomendações aprovadas")

## Defeito no ui_checks
`goto` esperava `networkidle` + 700 ms. A troca de tela é por hash (`#/colecao`), então `networkidle` já estava
satisfeito antes de a tela pedir os dados. Resultado: telas medidas em "Carregando".
Ex.: Coleção a 360 com 4 elementos de contraste e 4 paradas de foco (pronta: 1 409 e 217); Oficina a 1440 com 29
(pronta: 108). As medições de 360 px do COL-r1, DECKS-r1, PVP-r1 e VIP-r1, e as de 1440 das mesmas rodadas, valem
pouco por isso; as capturas e medidas próprias dessas rodadas continuam valendo.

## Correção (`tools/ui_checks.py`)
- `_track_api`: conta as chamadas `/api/` em andamento (eventos `request`/`requestfinished`/`requestfailed`).
- `wait_ready`: a tela está pronta quando não há chamada `/api/` pendente, nem esqueleto (`.sk`, `.skel`,
  `aria-busy`) no main, e o texto do main fica igual em 2 leituras seguidas (limite de 10 s).
- `goto` usa os dois. Checagem: a Oficina a 1440 deu 108/29 em duas rodadas seguidas.

## Passada completa (`generated/ui-r8-360`, `generated/ui-r8-1440`)
Telas: início, coleção, loja, oficina, decks, PvE, Arena, partidas, conquistas, DOTA86+, bíblia, mais a entrada.
Checagens: transbordo, alvos (360), contraste, foco, diálogos.

| | 360 | 1440 |
|---|---|---|
| Transbordo | 0 | 0 |
| Alvos < 40 px | 0 | — |
| Contraste abaixo da meta | 0 em 2 983 medidos | 0 em 3 274 medidos |
| Foco (sem contorno, fora da tela, sem papel, fora do Tab) | 0 | 0 |
| Diálogos (menu do celular, detalhe da carta, seletor, modal) | foco preso, Esc fecha, foco devolvido | idem |
