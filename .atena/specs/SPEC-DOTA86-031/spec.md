---
id: SPEC-DOTA86-031
title: B-007b, ligar a partida por lutas (sem publicar até o B-008)
status: APROVADA em 2026-12-02 pelo dono ("Sim, libero o B-007b")
origem: PLAN-DOTA86-032 B-007, LUTAS-r2
---

# SPEC-DOTA86-031

## Escopo
**Dentro:** `MATCH_ENGINE = "fights"`; índice de força nas lutas com 10 partidas por etapa; recalcular as defesas gravadas
e descartar listas de oponentes antigas (migração `0027`, só dados); nota de patch; testes.

**Fora:** publicar e gerar pacote; recalibrar bots, escala do ranking e faixas (B-008); balancear; B-007c.

**Trava:** nenhum pacote gerado da `main` vai ao ar antes do B-008.

## Aceite
- Partidas novas saem no replay 2; antigas continuam abrindo.
- Defesas gravadas passam a ter o índice novo; testes do motor, da API e `npm run test:*` passam.
- Visto no site local. Commit só com autorização.
