---
id: SPEC-DOTA86-025
title: Loja, lote B-003 (base das Melhorias, "Mãos extras" e Bancada)
status: IMPLEMENTADA (2026-12-02). Evidência em .atena/evidence/LOJA-B003.md; falta o dono ver (L7).
origem: PLAN-DOTA86-028 §5, §6, §7 (L4); PLAN-DOTA86-024 §1.11 (canon); PLAN-DOTA86-026 §5
---

# SPEC-DOTA86-025 — B-003: Mãos extras

- Catálogo em `engine/dota86/perks.py`, **só com `open_all`**: pede 20 baús abertos, custa 200 Fragmentos (valores de
  partida do canon; sem simulação nem calibração). Contam pacote inicial, grátis, comprados, temáticos e de circuito.
- `Player.perks` (migração); `GET /api/perks`, `POST /api/perks/buy`; `me.perks`. Lançamento `perk_buy`.
- Playtester tem todas. Contas de dev existentes: `manage.py grant_perk open_all --dev-accounts`. Conta nova não tem.
- Abertura: saem "Pular tudo" e "Ver resumo" grátis. Com a Melhoria, "Abrir todos"; sem ela, o botão travado diz onde
  liberar. O principal não muda de lugar. Vale para toda fila, inclusive a do pacote inicial. ✕ continua.
  **Confirmado pelo dono (2026-12-02):** "abrir tudo é com a melhoria", também no pacote inicial.
- Trava de conforto, não de segurança: as cartas já foram sorteadas.
- Aba "Bancada" na Oficina; Manual; texto da nota de patch como rascunho.
- Fora: Marizetes (sem carteira e produto, o botão não aparece), "resgatar todas as coleções" (F2), outras Melhorias,
  tarefa nova no Guia (F2).
