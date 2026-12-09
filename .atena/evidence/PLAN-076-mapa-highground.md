# Evidência · PLAN-DOTA86-076 · Mapa da batalha com high-ground (lotes M1 a M4)

Aprovado pelo dono em 2026-12-09 ("Aprovado, 1 commit"), com as recomendações ★ de D1 a D8. Só front, atrás de `COMBAT_V2`
(o mapa novo aparece com replay novo e antigo; o estado de high-ground só acende com o combate novo).

## O que mudou
- `web/src/battle/mapGeometry.js` (novo): rotas, frações das torres, platôs (B = A girado 180°), rampas (0,108 / 0,892 da rota),
  degrau do ancient, mata e bolsões de farm (decoração), `fightSpot` e `ramp`.
- `BattleMap.jsx`: terreno com platô, penhasco, rampas e mata; luta sobe à rampa quando um só lado tem high-ground (defensor no
  alto, atacante na base); rampa aberta tracejada e "sem HG" quando o high-ground cai; borda acesa do platô com high-ground
  ativo; etiqueta HG/sem HG ao lado da rampa; ondas super/mega sobem a rampa quando a barraca da trilha caiu; tiro de torre
  longe demais vira só o início do tiro; `aria-label` descreve a rampa. Os círculos tracejados antigos saíram.
- `battle.css`: classes do terreno só com tokens da bíblia (sem hex solto).
- `check_battle.mjs`: testes de geometria (torre fora do platô, barraca/ancient/trono dentro, ordem T3-rampa-barraca, simetria, mata fora do platô, posição da luta).

## Verificação
| Item | Resultado |
|---|---|
| Front: todas as suítes `npm run test:*` | passaram |
| `npm run build` | ok |
| Motor (`pytest tests`) | 392 passaram (nada do motor mudou) |
| Capturas (início, com high-ground, fim) | `PLAN-076-mapa-capturas.png`, renderizadas em Edge sem cabeça com a amostra v2 |

## Pendências (não verificadas)
- Playtest do dono: ver o mapa na batalha real, em 375 px e no desktop (só vi a captura em 560 px por mapa).
- A mata e os bolsões de farm são decoração e podem ser retocados a gosto.
- Quando os dois lados têm high-ground na mesma trilha, a luta fica no meio (como antes) e as duas rampas ganham etiqueta.
- Rótulo "HG" e o mapa não foram vistos com `prefers-reduced-motion` (não há animação nova).
