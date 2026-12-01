---
id: MAN-r1
spec: SPEC-DOTA86-014 (MAN1: aba Manual na lateral do Guia)
date: 2026-12-01
tools: percurso Playwright com as medidas do tools/ui_checks.py (script de rodada, fora do git), tools/guide_shots.py, npm run test:manual
images: fora do git (scratchpad da rodada)
---

# MAN1: Manual na lateral do Guia

## Peças

| Peça | Arquivo |
|---|---|
| Conteúdo: 9 seções (A partida, O duelo passo a passo, Cartas, Montar o deck, Moedas e lojas, Oficina, Progressão, Arena PvP, DOTA86+ e Marizetes) e glossário com 22 termos; 129 números citados por marcador (`{chest_price}`, `{rarity_odds.common\|pct}`, `{syn_signature\|delta}`, `{tactic.balanced.mult.early\|x}`); exemplo do duelo calculado a partir dos números do motor | `web/src/guide/manual.js` |
| Tela: índice, busca sem acento, seções com "Ver na tela" (fecha a lateral abaixo de 1600 px), glossário que leva à seção; título da seção recebe o foco | `web/src/guide/Manual.jsx`, `web/src/guide/manual.css` |
| Abas **Tarefas** e **Manual** no topo da lateral | `web/src/pages/GuidePage.jsx` |
| `#/guia/manual/<seção>` abre a lateral no Manual, já na seção; `ctx.openManual(seção)` para o "?" das telas (MAN2) | `web/src/main.jsx` |
| Checagem | `web/scripts/check_manual.mjs` (`npm run test:manual`) |

## Resultado

| Critério | Resultado |
|---|---|
| MN2 sem número solto | `test:manual`: todos os 129 marcadores têm número no fixture do motor; nenhum algarismo escrito à mão fora das exceções (posições, 3v3/5v5, "1ª", "n+1", DOTA86). Durante a rodada a checagem pegou dois casos reais ("com 2 pros…", "render 100%") e eles viraram texto ou marcador |
| MN3 cobertura | as nove seções e o glossário; todo termo aponta para uma seção que existe; glossário em ordem alfabética |
| MN4 busca | "Forja", "trono", "potencial", "limite", "fusao", "tática"/"tatica", "patente", "marizetes", "etapa" acham a seção certa; busca vazia mostra tudo; "zzzz" mostra "Nada com…". No navegador: "fusao" mostra Oficina |
| MN5 uso (percurso 1440 × 900, 390 × 844 e 360 × 780: 34/34, sem erros no console) | abas Tarefas/Manual; 9 seções + glossário; texto com os números do motor e sem marcador sobrando; índice e glossário levam à seção e dão foco ao título; "Ver na tela" fecha a lateral e abre a Loja; `#/guia/manual/duelo` abre na seção O duelo; aba Tarefas intacta (15 tarefas, 15 "Mostrar como"); sem transbordo. Medidas do `ui_checks` com o Manual aberto: contraste, foco e papéis sem achados; os termos curtos do glossário tinham 31–39 px de largura no celular e passaram a 44 px. Único alvo pequeno: a pílula do saldo no topo (PLAN-014) |
| Regressão do Guia | `guide_shots` com conta nova: 156 passos, 0 falhas, erros de console só os 401 do login; passos com alvo desativado são os da Oficina sem cartas repetidas (conta nova); `test:guide` ok |
| Build | ok |

## Observação

Quando `rules.py` ou `economy.py` mudar: rodar `python -B tools/manual_fixture.py` (o teste do motor avisa), depois
`npm run test:manual`, e reler as seções afetadas (os números mudam sozinhos; o texto em volta pode precisar de ajuste).
