---
id: SPEC-DOTA86-038
title: B-008c2 · calibração dos bots da escada de 25 etapas
status: APPROVED (2026-12-03, "Sim, aprovo e libero")
base: CANON-DOTA86-B008c2-alvos-da-escada, SPEC-DOTA86-033, PVE-r8
---

# Calibração dos bots

**Dentro:** `tools/pve_sim.py --calibrate --apply` (com `--jobs`, mesmo resultado em paralelo); nível e itens do bot
nas etapas em que a troca de semente não alcança o alvo (E5-3), cada mudança registrada; `data/seed/pve_bots.json`;
medição P1–P4 (PVE-r9) e testes.

**Fora:** alvos, economia, regras do motor, escala do índice, ranking, faixas, defesas, nota de patch, pacote,
publicação e commit (parar antes).

**Aceite:** P1, P2 e P4 passam; P3 a ±10 p.p. dos alvos ou desvio registrado com a causa; testes do motor passam.
