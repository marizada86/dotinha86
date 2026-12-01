---
id: PVP-r3
spec: SPEC-DOTA86-008 (M2.3: front do PvP e do ranking)
date: 2026-12-01
tools: percurso Playwright (script de rodada, fora do git) e tools/ui_checks.py --pages pvp,guia,partidas
images: .atena/generated/pvp-m23 (fora do git)
---

# PVP-r3: Arena PvP no navegador

## Montagem

Contas de dev criadas com `dev_worn_account` (pvp_def_a, pvp_def_b e pvp_def_c com defesa, índices 4,45, 5,05 e
4,8, e pvp_atk como atacante, índice 3,5). Percurso em 1440 × 900 e 390 × 844: abrir a Arena, definir a defesa,
procurar oponentes, desafiar um jogador e ver o fim da partida.

## Resultado

| Medida | Resultado |
|---|---|
| Fluxo | as duas telas listaram 3 jogadores ("vale ranking") e a partida rodou com o replay de trunfo; o ranking mudou (1000 → 996, Guardião) |
| Acessibilidade (`ui_checks`, 360/768/1440, com e sem movimento reduzido) | Arena, Guia e Partidas: **nenhum** transbordo, alvo < 40 px, texto abaixo do contraste, foco sem contorno ou fora do Tab |
| Console | só os 401 de antes do login, depois de a lista vazia passar a responder `{opponents: null}` (antes, 400) |

## Observação para o dono

A chance estimada de vitória aparece baixa para quem está abaixo da faixa: com o atacante a 3,5 e os defensores
entre 4,45 e 5,05, a tela mostrou **13%, 7% e 4%**. É a vitória esperada do Elo da SPEC-008 (escala 0,52): uma
diferença de 1 ponto de índice já pesa muito, e a busca aceita até ±1,5 (abrindo até ±3). A tela só mostra o modelo
aprovado. Se incomodar, as saídas são estreitar a faixa ou mostrar a chance em palavras ("difícil", "parelho").
Vale decidir com mais gente jogando.
