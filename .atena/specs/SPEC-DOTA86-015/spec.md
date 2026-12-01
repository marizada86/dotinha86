---
id: SPEC-DOTA86-015
title: Execução da durabilidade com faixa aleatória (PLAN-DOTA86-017)
plan: PLAN-DOTA86-017 (APROVADO r1, Q1–Q7 como recomendado)
status: EM EXECUÇÃO (2026-12-01: DUR0 7443de2, DUR1 4d0480c, DUR2 feita (DUR-r2); próxima DUR3)
---

# SPEC-DOTA86-015: Durabilidade com faixa aleatória por raridade

Executa o PLAN-DOTA86-017. Cada etapa fecha com evidência `.atena/evidence/DUR-rN.md`, testes e pedido de commit.

## Etapas

| Etapa | Conteúdo | Critérios |
|---|---|---|
| DUR0 Motor | `rules.py`: `RARITY_DURABILITY_RANGE` (2–4/3–5/4–6/5–7), `DURABILITY_ROLL_WEIGHTS` (25/50/25), `RARITY_DURABILITY` passa a ser o **meio** da faixa; `durability.roll_max(rarity, rng, floor=None)` e `mid_max(rarity)`; `ItemInstance.max_durability` (padrão = meio); `durability.py`/`catalog.py` usam o máximo da carta; retrato **v2** (`[id, raridade, atual, máximo]`) lendo v1; export/Manual com as faixas | DR1–DR4 |
| DUR1 API | `Card.durability_max` + migração com backfill pelo meio da faixa; `_new_card` sorteia (baú, pacote, avulsa) ou usa o meio (Forja, kit, tutorial); `fuse` com piso; `burn`, reparo, reparo automático, `views` e montagem do lineup usam o campo; extrato registra o máximo sorteado | DR5–DR7 |
| DUR2 UI | Dica com "máxima N (Raridade: a–b)", selo de topo da faixa, máximo na revelação do baú, sandbox com máximo editável (retrato v2); Manual (`web/src/guide/manual.js`: seção "Cartas > Itens: durabilidade" e glossário "Durabilidade" passam a citar `rarity_durability_range`; `tools/manual_fixture.py` + `npm run test:manual`); barra de 7 segmentos na carta pequena | DR8 |
| DUR3 Evidência | `economy_sim`/`pve_sim` sorteando o máximo; `ECON-r7` comparado ao ECON-r6 | DR9 |

## Critérios

- **DR1 (faixa e pesos)**: com seed fixa e 30 000 sorteios por raridade, todo valor cai na faixa e as frequências
  ficam a ±2 p.p. de 25/50/25; a média fica a ±0,05 do meio.
- **DR2 (piso)**: `roll_max(..., floor=f)` nunca devolve menos que `min(f, topo)` e nunca sai da faixa.
- **DR3 (regras iguais)**: desgaste, queima e validação do catálogo usam o máximo da carta; queima não passa dele.
- **DR4 (retrato)**: v2 faz ida e volta idêntica; um retrato v1 salvo continua lendo (máximo = meio) e a partida
  pela seed é a mesma.
- **DR5 (cartas antigas)**: depois da migração, toda carta de item tem `durability_max` = valor antigo da raridade.
- **DR6 (origem)**: baú/pacote/avulsa sorteiam; Forja, kit e tutorial ficam no meio; fusão ≥ maior máximo das duas.
- **DR7 (reparo)**: custo = (máximo da carta − atual) × preço por ponto; reparo e reparo automático enchem até ele.
- **DR8 (tela)**: barra correta de 2 a 7 segmentos em 360 e 1440; selo só no topo; `check_sandbox.mjs` verde.
- **DR9 (economia)**: custo médio de reparo por partida e Fragmentos/semana a ±5% do ECON-r6.

## Fora

Re-sorteio de cartas existentes (Q5); desmontar pelo máximo (Q6); selo para o fundo da faixa (Q7).
