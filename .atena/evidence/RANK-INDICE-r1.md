# Índice de força e Ranked na escada de 25 etapas (SPEC-DOTA86-040, 2026-12-03)

Feito pelo mesmo assistente que mudou o código (não é revisão independente). Sem commit.

## Mudou
- `LOGISTIC_SCALE`: 0,52 → 2,2.
- Migração `0031_reindex_ladder_25`, depois da `0030_player_founder_reported` (da conversa do Fundador).
- Manual: sai "cada etapa é um bot mais forte que o anterior".
- Nova ferramenta `tools/index_sim.py`.

## Verificado
- Amostra nova (`index_sim.py --seed 1234`, 300 decks, 500 pares × 20): erro 0,0069 (limite 0,01); 2,2 é também a
  melhor escala dessa amostra. Maior índice vence: dif. 0,5–1,5: 64% · 1,5–3: 74% · 3–6: 86%.
- `0031` em banco descartável: defesa com índice antigo (99) passa ao recalculado (12,1), `updated` intacto, lista de
  oponentes descartada, pontos mantidos.
- Motor 204 OK; API 386 OK (1 pulado), com o trabalho sem commit da conversa do Fundador na árvore; `test:manual`,
  `test:guide`, `test:report`, `test:trace` OK.

## Não coberto
Telas da Ranked não vistas no navegador; tempo no servidor; `0031` com muitas defesas; decks de jogadores reais.

## Commit
A `0031` só pode ir junto com ou depois da `0030` do Fundador.
