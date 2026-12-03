---
id: SPEC-DOTA86-032
title: B-008a, times e pro-players sul-americanos no catálogo (R3c)
status: APROVADA em 2026-12-02 pelo dono ("Liberar B-008a")
origem: PLAN-DOTA86-032 B-008, PLAN-DOTA86-025 §10 a §12, R0b a R0e
---

# SPEC-DOTA86-032

## Escopo
**Dentro:** R0f (conferir no rdy.gg os elencos que faltam, só nicks e posições); times e pro-players das etapas 6 a 15
em `data/seed`, por script idempotente; monograma para quem não tem foto; testes.

**Fora:** escada de 25 etapas, nomes e migração (B-008b); calibração, ranking, faixas e economia (B-008c); baixar fotos;
publicar e gerar pacote.

**Premissas (recomendações E1 a E3 do chat; o dono liberou o lote sem contestá-las):**
- Só os times da escada: Rebeldes, New Growth, Rising Rage, Lindorfitos, Red Hot Chilli Pibble, Hokori, Amaru Gaming,
  Estar Backs, PlayTime, x5Gaming; cada um com quem jogou.
- New Growth sem elenco de partida confirmado: trocar por Team DK.
- Posição faltando: "Reserva" anônima só no deck do bot (B-008b); não se desloca jogador.

**Preservar:** os bots atuais da Carreira (os times novos não entram no sorteio dos bots antes do B-008b).

## Aceite
- Catálogo carrega; um pro por nick; ids novos sem colisão; nenhum nome civil.
- Os 20 bots atuais saem idênticos aos de antes.
- Testes do motor, da API e `npm run test:*` passam.
- Commit só com autorização.
