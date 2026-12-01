# DUR-r2 — SPEC-DOTA86-015 DUR2 (tela)

Data: 2026-12-01

## Entregue
- `web/src/sandbox.js`: retrato **v2** (lê v1 e v2, grava v2: `[id, raridade, atual, máximo]`); carta virtual traz
  `durability_max` e `durability_range`; `retune(..., { durabilityMax })` limita à faixa e deixa o item cheio.
  **Corrige regressão da DUR0**: o servidor passou a devolver retrato v2 e o sandbox só aceitava v1 (abrir deck real
  ou bot no Playtester dava "Versão de deck desconhecida").
- `Playtest.jsx`: seletor do máximo por item, só com os valores da faixa da raridade.
- `Card.jsx`: dica da barra "Durabilidade máxima N (Raridade: a–b)"; selo **resistente** só no topo da faixa (Q7);
  no tamanho L, linha de regra com o máximo sorteado e a faixa. `styles.css`: `.dur-top`.
- `Bible.jsx`: 1ª cópia de item no topo da faixa, para mostrar o selo.
- Manual (`web/src/guide/manual.js`): "Cartas > Itens: durabilidade" cita as faixas por marcador
  (`rarity_durability_range.*`), o meio mais comum, o selo, a Forja no meio e o piso da fusão; reparo "até o máximo
  daquela carta"; glossário "Durabilidade" revisto e termo novo "Resistente".

## Critério DR8
| Item | Resultado |
|---|---|
| Barra de 2 a 7 segmentos | 7 segmentos na carta M: 17,1 px cada a 360, 20,8 px a 1440 (`generated/dur-r2/barra7-*.png`); Oficina (80 px) ≈ 9,7 px |
| Selo só no topo | `isTopDurability` exige faixa com mais de um valor e máximo = topo; `generated/dur-r2/selo-*.png` |
| 360 e 1440 sem transbordo, contraste | `ui_checks` biblia/colecao/combate: 0 transbordo, 0 contraste abaixo da meta (`generated/dur-r2/checks.md`). Único alvo < 40 px: a pílula do saldo no topo (pendência já conhecida, fora deste plano) |
| `check_sandbox.mjs` | ok: v1 → v2, ida e volta v2, versão 3 recusada, máximo limitado à faixa |

## Suítes
- `test:sandbox`, `test:manual` (134 números do motor, 23 termos), `test:cards`, `test:guide` ok; `vite build` ok.
