---
id: SPEC-DOTA86-040
title: B-008c3 · índice de força, Ranked e defesas na escada de 25 etapas
status: APPROVED (2026-12-03, "Sim, pode fazer": I1 a I4 como recomendado)
base: SPEC-DOTA86-008, -031, -033 ("Fora (B-008c)"), -038, PVE-r10
---

# Índice e Ranked

## 1. Como é hoje
- Índice = soma das taxas de vitória contra os 25 bots, 10 partidas por etapa (0–25).
- Vitória esperada = logística da diferença de índice, escala `LOGISTIC_SCALE = 0,52` (ajustada nos duelos, PVP-r2).
  É o que a tela mostra no oponente e o que move os pontos da Ranked.
- Lista: ±1,5 abrindo até ±3,0; partida só vale ranking até ±3,0. Bots completam.

## 2. Medido em 2026-12-03 (motor de lutas, bots calibrados; 300 decks de referência, 500 pares, 20 partidas por par)
| Item | Resultado |
|---|---|
| Índice por referência (mediana) | novo 5,4 · 3º dia 7,2 · Comum 1 10,7 · Rara 10 19,9 · completo 23,2 |
| Bots (etapa 1 → 25) | 1,5 → 23,0; não é crescente (11 < 10, 16 < 15) |
| Escala 0,52 | erro quadrático 0,0276 |
| Melhor escala | **2,22**, erro 0,0076 |
| Maior índice vence | dif. 0–0,5: 60% · 0,5–1,5: 64% · 1,5–3: 71% · 3–6: 87% · 6–12: 96% |
| Vizinhos | com ±1,5, mediana de 49 em 299; nenhum deck com menos de 3 |
| Tempo | 1,4 s por índice nesta máquina; 35 s para os 25 bots |

**Consequência:** com 0,52 o jogo acha que uma diferença pequena decide quase sempre. A porcentagem mostrada fica
exagerada e os pontos ficam tortos: quem é "favorito" ganha quase nada e perde muito.

## 3. Escopo proposto
1. `LOGISTIC_SCALE` de 0,52 para **2,2**; testes e comentários que citam o número.
2. Migração `0031` (a `0030` é da conversa do Fundador): reindexar as defesas gravadas e descartar as listas de oponentes (como a `0027`).
3. Manual: tirar "cada etapa é um bot mais forte que o anterior" (deixou de ser verdade).
4. Medir de novo (script para `tools/`) e registrar evidência; testes do motor, da API e do web.

**Fora:** faixas ±1,5/±3, pisos das patentes, K, economia, MMR (B-009), número de partidas do índice, pacote e publicação.

**Aceite:** erro quadrático da vitória esperada ≤ 0,01 numa amostra com outra semente; defesas com índice igual ao
recalculado; `0031` testada num banco descartável com uma defesa antiga.

## 4. Decisões do dono
| Id | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| I1 | Escala da vitória esperada | 2,2 | manter 0,52 |
| I2 | Faixas da lista e do ranking | manter ±1,5 e ±3,0 (no limite o favorito vence ~71%) | estreitar |
| I3 | Pontos e patentes de quem já jogou | manter | zerar a Ranked no pacote |
| I4 | Tempo do índice | manter e medir no servidor depois de publicar | 5 partidas por etapa |

## 5. Não conferido
Repetibilidade do índice com outras sementes; tempo no servidor; quantas defesas e pontuações existem no dota86-dev.
Os decks da amostra são de referência, não de jogadores. `MMR_INDEX_BAND = 8,0` (ainda desligada) é larga demais para
esta escala e precisa ser revista no B-009.
