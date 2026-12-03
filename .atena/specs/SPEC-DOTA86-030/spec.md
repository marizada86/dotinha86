---
id: SPEC-DOTA86-030
title: B-007a, preparar a partida por lutas com o motor ainda desligado
status: APROVADA em 2026-12-02 pelo dono ("libero o b-007a")
origem: PLAN-DOTA86-032 B-007, DESIGN-DOTA86-027
---

# SPEC-DOTA86-030

## Escopo
**Dentro:** medir o índice de força (tempo e previsão do vencedor nas lutas) e a vitória por etapa da Carreira nos dois
motores; testes da API que passam nos dois formatos; conquista de virada, Manual e Guia corretos conforme o motor ligado;
conferir as telas com `DOTA86_MATCH_ENGINE=fights` no local.

**Fora:** ligar a chave (B-007b); trocar o motor do índice (decisão do dono, depois da medição); balancear ou recalibrar;
regra dos Fragmentos extras; console do playtester; `replay_skip`, `replay_2x`, versão curta (B-007c); Pacote Fundador.

## Aceite
- **A1** Com a chave desligada, textos, resultados e telas ficam como antes.
- **A2** Testes do motor, da API (chave desligada e ligada) e `npm run test:*` passam.
- **A3** Com a chave ligada, Manual e Guia não descrevem duelos nem barra de push como decisão da partida.
- **A4** Medições registradas na evidência, com método e limites.
- **A5** Telas vistas no navegador a 1440 e 390 px, com o que não foi visto declarado.
- Commit, publicação e dependência nova só com autorização.
