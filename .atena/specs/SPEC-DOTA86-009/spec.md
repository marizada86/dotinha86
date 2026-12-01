---
id: SPEC-DOTA86-009
title: Execução do plano de UI/UX (PLAN-DOTA86-008) com a bíblia visual (VISUAL-DOTA86-001)
status: FEITA (fases 0–7; a 7 em 2026-12-01, UI-r7). Pendente fora do escopo: leitor de tela real (NVDA)
date: 2026-11-30
---

# SPEC-DOTA86-009: UI/UX do site

Executa o PLAN-DOTA86-008 (aprovado) seguindo a VISUAL-DOTA86-001 (aprovada). Cada fase fecha com capturas em
`.atena/evidence/UI-rN.md` e os critérios U1–U7 do plano que se aplicam a ela.

## Fases

| Fase | Estado | Evidência |
|---|---|---|
| 0. Ver e corrigir o óbvio | **feita** (2026-11-30) | [UI-r0](../../evidence/UI-r0.md) |
| 1. Fundação da bíblia (tokens, fontes, ícones, componentes, moldura de carta, navegação, `#/biblia`) | **feita** (2026-11-30; a carta pela SPEC-010 C2) | [UI-r1](../../evidence/UI-r1.md) · [CARD-r2](../../evidence/CARD-r2.md) |
| 2. Decks (lanes, seletor de carta, linha do tempo de build, `POST /api/decks/preview`) | **feita** (2026-11-30) | [UI-r2](../../evidence/UI-r2.md) |
| 3. Jogar (trilha, confronto, fim de partida, replay "placar de trunfo", eventos estruturados) | **feita** (2026-11-30) | [UI-r3](../../evidence/UI-r3.md) |
| 4. Coleção (álbum empilhado, descobertas, detalhe, modo desmontar) | **feita** (2026-11-30; fecha a C4 da SPEC-010) | [UI-r4](../../evidence/UI-r4.md) |
| 5. Lojas (abertura de baú, Oficina em abas) | **feita** (2026-11-30) | [UI-r5](../../evidence/UI-r5.md) |
| 6. Início, Partidas, DOTA86+ | **feita** (2026-11-30) | [UI-r6](../../evidence/UI-r6.md) |
| 7. Celular e acessibilidade (fecha o PT5 da SPEC-007) | **feita** (2026-12-01): F1–F9 corrigidas, F7 adotada (D10 do COORD-001), bíblia r5 | [UI-r7](../../evidence/UI-r7.md) |

## Fase 0: escopo

1. Capturas do site atual (computador 1440 px e celular 390 px) com `tools/ui_shots.py` (Playwright, só
   desenvolvimento; dependência aprovada na Q7, fora de `api/requirements.txt` e de `web/package.json`).
2. Correções:
   - texto do baú lê `chest_cards` e as chances da API (era "5 cartas", o motor dá 7);
   - mensagens de erro em português no lugar dos códigos da API (mapa único no front);
   - `:focus-visible` em tudo; carta clicável acessível por teclado;
   - toast com `aria-live`;
   - carregamento sem "nenhuma carta" piscando;
   - `prefers-reduced-motion` nas animações existentes;
   - aviso de fan game na entrada e na navegação;
   - topo quebra linha no celular.

## Fora da fase 0
Tudo que muda a aparência (tokens, fontes, moldura) espera a fase 1, para não refazer duas vezes.
