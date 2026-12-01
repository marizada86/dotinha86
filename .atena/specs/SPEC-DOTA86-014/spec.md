---
id: SPEC-DOTA86-014
title: Execução do Manual do jogo no Guia (PLAN-DOTA86-016)
plan: PLAN-DOTA86-016 (APROVADO r1, Q1–Q5 = (a))
status: EM EXECUÇÃO (2026-12-01: MAN0 feita, dc7ecd2, evidência MAN-r0; MAN1 feita, evidência MAN-r1; falta MAN2)
---

# SPEC-DOTA86-014: Manual do jogo no Guia

Executa o PLAN-DOTA86-016. Cada etapa fecha com evidência `.atena/evidence/MAN-rN.md`, testes e pedido de commit.
O Guia é da frente principal (PLAN-010, bíblia r8): o Manual mora em arquivos próprios e toca o Guia só para a aba.

## Etapas

| Etapa | Conteúdo | Critérios |
|---|---|---|
| MAN0 Dados | `engine/dota86/manual.py`: `numbers()` junta os números que o Manual cita, lidos de `rules.py` e `economy.py` (nada copiado à mão); rota `GET /api/manual` (`api/game/manual_views.py`); fixture `tests/fixtures/manual_numbers.json` gerado por `tools/manual_fixture.py` e teste do motor que falha se o fixture estiver velho | MN1 |
| MAN1 Manual | aba **Manual** na lateral do Guia (ao lado de **Tarefas**); conteúdo em `web/src/guide/manual.js` (seções da §2 do plano; texto com marcadores `{chave}` resolvidos pelos números do motor); `web/src/guide/Manual.jsx` com busca, índice e âncora por seção (`#/guia/manual/<seção>` abre a lateral na seção); `npm run test:manual` | MN2–MN5 |
| MAN2 Ligações | ícone "?" nas telas (replay da partida, Decks, Loja, Oficina, PvE, Arena, DOTA86+) que abre a seção certa; "Saiba mais" nas tarefas do Guia que têm seção; `guide_shots` e `ui_checks` | MN6 |

## Critérios

- **MN1 (números do motor)**: todo número do Manual vem de `manual.numbers()`; o teste do motor confere o fixture com
  os valores vivos de `rules.py` e `economy.py`.
- **MN2 (sem número solto)**: `test:manual` falha se um texto do Manual tiver marcador sem número no fixture, ou
  algarismo escrito à mão fora da lista curta de exceções (posições 1–5, "3 lanes", "3 fases").
- **MN3 (cobertura)**: as dez seções do plano existem; cada termo do glossário aponta para uma seção que existe.
- **MN4 (busca)**: buscar um termo ("Forja", "trono", "potencial", "limite") encontra a seção certa, com e sem acento.
- **MN5 (uso)**: lateral em 360 e 1440 sem transbordo, alvos ≥ 40 px no celular, contraste e foco como a bíblia r8;
  a aba Tarefas continua igual (`test:guide` e `guide_shots` sem regressão).
- **MN6 (ligações)**: cada "?" abre a seção certa e devolve o foco ao fechar; nenhum "?" sem seção.

## Fora

Números de bots e da calibração do circuito (só o que o jogador vê na tela); a conta completa do duelo continua só no
console do playtester (Q3).
