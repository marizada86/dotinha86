---
id: CARD-r1
spec: SPEC-DOTA86-010 (fase C1)
date: 2026-11-30
tool: tools/ui_shots.py (Playwright + Microsoft Edge), conta de teste e2e159567
images: .atena/generated/card-r1 (Coleção e Loja de combate, 1440 px e 390 px). Fora do git; regenerar com a ferramenta.
---

# CARD-r1: números de jogo na carta

## O que entrou

| Peça | Arquivo |
|---|---|
| Catálogo + regras exportados pelo motor (fonte única para API e fixture) | `engine/dota86/export.py`; `GET /api/catalog` passa a incluir `rules` |
| Números efetivos por carta (função pura) | `web/src/cardStats.js` |
| Faixa central por tipo e tamanho S | `web/src/Card.jsx`, `web/src/styles.css` (cores de atributo da bíblia §2.3, gema por raridade) |
| `potential`/`levelCap` do front leem as regras da API (antes eram constantes copiadas) | `web/src/api.js`, `Collection.jsx`, `Decks.jsx` |
| Fixture de paridade gerado pelo motor | `tools/card_stats_fixture.py` → `tests/fixtures/card_stats.json` |

## Critérios

| Critério | Resultado |
|---|---|
| **K1** números batem com o motor | `npm --prefix web run test:cards`: 9/9 cartas (herói no requisito, abaixo e acima; item com passiva fixa e com passiva %; pro abaixo do requisito com nível acima do teto e no requisito; time com tática favorecida e equilibrada). `tests/test_card_stats.py` falha se o fixture ficar velho em relação ao motor |
| **K2** legível em 390 px | captura `mobile-01-colecao.png`: 2 colunas, trio early/mid/late inteiro |
| **K5** atributo e raridade nunca só por cor | atributo com sigla (FOR/AGI/INT/UNI) e nome por extenso; raridade por extenso; gema do tamanho S com forma por raridade |
| Suítes | motor 71 OK · API 66 OK · build do front OK |

## Achados no navegador

| # | Achado | Estado |
|---|---|---|
| C1-1 | Pro abaixo do requisito aparecia com "potencial 70%" em vermelho, mas no motor a raridade do pro só baixa o **teto de nível** (não reduz poder) | Corrigido: pro mostra "teto 10 · Épica libera 20" em cinza (mesma regra do N4 da UI-r0) |
| C1-2 | Decimais em formato inglês ("1.1×") | Corrigido: pt-BR ("1,1×") |
| C1-3 | O `runserver` no Docker recarregou no meio da edição e ficou com a versão quebrada (montagem do Windows não avisa a segunda mudança) | Contornado com `docker compose restart api`. Sugestão para depois: polling no recarregador do Django, como o `DOTA86_WEB_POLL` do Vite |

## Fica para as próximas fases

- O tamanho S existe no `Card` (`size="s"`), mas nenhuma tela usa ainda: entra com o seletor de carta dos Decks (SPEC-009 fase 2).
- Moldura da bíblia, glifos próprios e slot de arte: C2.
