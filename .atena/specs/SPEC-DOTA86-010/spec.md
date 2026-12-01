---
id: SPEC-DOTA86-010
title: Cartas personalizadas — números de jogo, moldura e arte por personagem (PLAN-DOTA86-009)
status: EM EXECUÇÃO (C1, C2 e C3 feitas; C4 entra com a fase 4 da SPEC-009)
date: 2026-11-30
---

# SPEC-DOTA86-010: cartas personalizadas

Executa o PLAN-DOTA86-009 (aprovado) seguindo a VISUAL-DOTA86-001 r2. Cada fase fecha com capturas em
`.atena/evidence/CARD-rN.md` e os critérios K1–K5 do plano que se aplicam a ela.

## Fases

| Fase | Estado | Evidência |
|---|---|---|
| C1. Números na carta | **feita** (2026-11-30) | [CARD-r1](../../evidence/CARD-r1.md) |
| C2. Moldura da bíblia (S, M, L) com slot de arte procedural | **feita** (2026-11-30) | [CARD-r2](../../evidence/CARD-r2.md) |
| C3. Arte oficial com chave (herói e item) | **feita** (2026-11-30) | [CARD-r3](../../evidence/CARD-r3.md) |
| C4. Detalhe L ("combina com", texto de regra) | a fazer (junto da fase 4 da SPEC-009) | UI-r4 |

## C1: números na carta

1. `web/src/cardStats.js`: função pura `cardStats(cat, card)` que devolve, por tipo:
   - **herói**: `early`, `mid`, `late` × potencial; `strong` (fase do `profile`); `positions`; `push`; `farm`.
   - **pro**: `level`, `cap`, `xp`, `position`, `signatures` (nomes do `signature_pool`), `team`, `edition`.
   - **item**: `attrs` × potencial (só os ≠ 0), `passive` em texto curto, `push`, `cost`, `tier`, durabilidade.
   - **time**: `tactic`, fase favorecida, bônus por nº de pros (de `rules.TEAM_BONUS`) × potencial, `edition`.
   - sempre: `potential` e `required` (para "70% · requer Épica").
   Os valores-regra que o front precisa (passo do potencial, bônus de time, táticas) vêm do catálogo/API,
   não copiados à mão no JS.
2. `Card.jsx` ganha a faixa central por tipo (tabela do PLAN-009 §2) e o número principal no tamanho S.
3. **Teste de paridade (K1)**: `tests/test_card_stats.py` gera os números esperados com `engine/dota86/power.py`
   para 5 cartas (1 por tipo + 1 abaixo do requisito) em `tests/fixtures/card_stats.json`; um teste do front
   (ou script `node`) confere `cardStats` contra esse arquivo.

## C2: moldura

Moldura da bíblia §6.1/§6.3/§6.4 (chanfro, gema por raridade, glifo de atributo, selos) com o slot de arte
chamando `artFor(cat, card, size)`, que nesta fase só devolve a arte procedural (§6.6). Entra no guia vivo
`#/biblia` (4 raridades × 4 tipos × 3 tamanhos).

## C3: arte oficial com chave

1. Seed: campo `art_key` em `heroes.json` (de `npc_dota_hero_<x>` → `<x>`) e `items.json` (nome interno do
   OpenDota), preenchido pelo `tools/opendota_import.py`; teste: os 60 heróis e 76 itens têm `art_key`.
2. `tools/art_fetch.py` (só stdlib): lê `/api/constants/heroes` e `/items` do OpenDota, baixa os PNGs do CDN da
   Steam para `web/public/art/official/{heroes,items}/<art_key>.png` e grava `art_manifest.json` (origem, data,
   faltantes). Idempotente; não baixa o que já existe.
3. `.gitignore`: `web/public/art/official/`.
4. Chave `DOTA86_ART` (`procedural` padrão | `official`) exposta pela API de configuração do front;
   `artFor` só devolve imagem para herói/item com a chave `official` e o arquivo listado no manifesto.
5. Tratamento visual e aviso "© Valve" (bíblia §1.2 e §6.6 r2). Pros e times seguem procedurais (K4).
6. Evidência: capturas da Coleção com a chave ligada e desligada, e com uma imagem removida (K3).

## Fora de escopo

Fotos de pros, logos de times, hotlink do CDN, arte própria encomendada.
