---
id: SPEC-DOTA86-013
title: Execução do início sem cartas e dos baús temáticos
plan: PLAN-DOTA86-012
status: FEITA (2026-12-01), salvo o que está em "Pendente"
---

# SPEC-DOTA86-013

## Peças

| Camada | Arquivo | O que faz |
|---|---|---|
| Motor | `engine/dota86/economy.py` | `STARTER_CHESTS = 5`, `STARTER_CHEST_THEMES`, `THEMED_CHESTS`, `THEMED_CHEST_PRICE = 80`, `THEMED_CHEST_CARDS = 5`, `draw_chest_slots(rng, n)`, `draw_rarity` |
| Motor | `engine/dota86/chests.py` | `starter_chest(i)` / `starter_chests`, `themed_pool`, `themed_chest`, `random_cards` |
| Motor | `tests/test_chests.py` | garantias de cada baú, E7 (200 seeds), deck do pacote vence a 1ª etapa, temáticos por tema e posição, chances normais, entradas inválidas, preço |
| API | `models.Player.starter_chests_left`, migração `0008` | pacote inicial pendente |
| API | `services.ensure_player` | conta nasce vazia com 5 baús e Ledger `starter_pack` |
| API | `services.open_chest(source="starter" \| "themed", theme, position)` | Ledger `chest_starter` / `chest_themed`; o temático valida antes de cobrar |
| API | `views.me` | `starter {left,total,next}`, `has_cards`, `prices.themed {price,cards,chests}` |
| API | `tests.py` | 8 testes novos; os antigos que contavam com cartas iniciais agora abrem o pacote (`open_pack`) |
| Front | `pages/Shop.jsx` | painel "Pacote inicial n/5" (`loja.starter`, `loja.starter-open`) e "Baús temáticos" com confirmação do custo (`loja.themed`) |
| Front | Início, Coleção, Decks, PvE | estados vazios que levam ao pacote (`inicio.starter`, `colecao.starter`, `decks.no-cards`) |
| Simulações | `tools/economy_sim.py` | 5 baús no início; modo só temáticos e critério E6; `--themed-price` |
| Simulações | `tools/pve_sim.py` | `new_collection` usa o pacote novo (P5) |
| Simulações | `tools/ui_checks.py` | passo "pacote inicial" nas ações com conta nova |

## Pendente

- O guia passa pelo pacote, na Missão 1 / Capítulo 1 (SPEC-DOTA86-011 G2 e G3).
- O dono rever no navegador.
