---
id: "SPEC-DOTA86-016"
title: "Execução do PLAN-DOTA86-019 (adaptar as regras do cartinha)"
plan: "PLAN-DOTA86-019"
status: "completed"
---

# SPEC-DOTA86-016: Execução do PLAN-DOTA86-019

Cada lote fecha com evidência em `.atena/evidence/`, testes e pedido de commit (sem commit sem autorização). Em cada
fronteira de lote a execução para e espera o ok do seguinte. Um só dono de `api/game/` por vez.

## B-001 — Coleção mais fácil (FEITO em 2026-12-01, sem commit; evidência `B001-019-colecao`)

| Etapa | Conteúdo | Critérios |
|---|---|---|
| S-001 | Filtros **Dá para fundir** e **Repetidos (2×)** na Coleção (`matches` em `Collection.jsx`); conferir no código o baú grátis fora do limite diário e o teto de desmontar por vez (G5) | C1 |
| S-002 | **Fundir por lote**: o serviço recebe uma lista de pares e valida tudo antes de cobrar; uma cobrança de Fragmentos por par, um só lançamento no Ledger; a API recusa o pedido inteiro se um par for inválido | C1 |
| S-003 | **Trava de segurança**: `Card.locked` (migração 0016), `POST` para travar/destravar; desmontar, fundir (par e lote) e queimar recusam carta travada; selo na carta e botão no detalhe | C2 |
| S-004 | Manual: "O jogo em 4 passos", seção Filtros e Privacidade (em `engine/dota86/manual.py` e `web/src/guide/manual.js`); `HELP_PLACES` se houver tela nova | T1 |

## B-002 — Sorte acumulada (FEITO em 2026-12-01, sem commit; evidência `B002-019-sorte-acumulada` e `ECON-r8`)

| Etapa | Conteúdo | Critérios |
|---|---|---|
| S-005 | `economy.PITY`/`pity_apply`, `Player.pity_*` (migração 0017), garantia na 1ª carta do próximo baú | E8b |
| S-006 | Simulador com a garantia, `--pity`, ECON-r8 | E8a, E8c |
| S-007 | Linha na Loja, Manual e glossário; teste "nunca no meio do baú" | E8b, T1 |

## B-003 — Coleções completas (FEITO em 2026-12-01, sem commit; evidência `B003-019-colecoes-completas` e `ECON-r9`)

| Etapa | Conteúdo | Critérios |
|---|---|---|
| S-008 | `dota86/sets.py` (28 conjuntos) e `economy.set_reward`/`card_value` | K5 |
| S-009 | `SetClaim` (migração 0018), resgate único, `GET/POST /api/collections`, 10 conquistas (só título) | K5, AC2 |
| S-010 | Aba Coleções na Coleção e Manual | T1 |

Pendência do lote: **E9a** falha só no perfil casual (5,5% contra 5%); E5 é ruído perto do piso (ver ECON-r9).

## B-004 — Simulação de Patrocínio, Coringa e Girar (FEITO em 2026-12-01, só simulação; evidência `ECON-r10`)

| Etapa | Conteúdo | Resultado |
|---|---|---|
| S-011 | Cenários `--patro`, `--joker`, `--spin` em `tools/economy_sim.py` (nada de produção) e `--e5-study N` | seis rodadas completas + estudo do E5 em 24 seeds |
| S-012 | Evidência ECON-r10 com recomendação por candidata | Patrocínio ×0,13 e Coringa ×1 passam; Girar não adotar; E5 é ruído (+0,048 real) |

## B-007 — Pedir personagem (FEITO em 2026-12-01, sem commit; evidência `B007-019-pedir-personagem`, spec `SPEC-DOTA86-017`)

| Etapa | Conteúdo | Critérios |
|---|---|---|
| S-018 | SPEC-DOTA86-017 (aprovada) | — |
| S-019 | Regras, modelos (0019), serviços e rotas | RQ1–RQ4, RQ6, RQ7 |
| S-020 | Admin e comando `catalog_requests` | RQ5 |
| S-021 | Página `#/pedidos`, aviso no Início, Manual | T1 |
| S-022 | Conquista Olheiro e testes | RQ8, RQ9 |

**Plano de voo concluído.** Ficam fora e visíveis: B-005 (perfil e vitrine) e B-006 (especificação do M3), para depois do M1.4;
Patrocínio e Coringa (planos próprios, ECON-r10); decisão do E5.

## Critérios

- **E8a / E8b / E8c**: ver PLAN-019 §7; resultado no ECON-r8 (46 e 156; só na 1ª carta; E2–E6 passam).
- **C1 (filtros e lote)**: "Dá para fundir" lista exatamente as pilhas com 2 ou mais cópias iguais da mesma raridade
  (fundíveis: não Lendária, não forjada); "Repetidos" lista as pilhas com 2 ou mais cópias. O lote funde N pares num
  só pedido; se um par falhar, nada é cobrado nem fundido.
- **C2 (trava)**: carta travada não desmonta, não funde e não queima, nem em lote; destravar a libera; a trava não
  afeta o uso no deck nem a Forja.
- **T1 (testes)**: motor (`python -B -m unittest discover -s tests`), API (`docker compose run --rm api python manage.py
  test game`) e front (`npm run test:manual`, `npm run test:guide`) verdes; build do front no contêiner.

## Lotes seguintes (detalhe no PLAN-019 §5; spec própria na hora do checkpoint)

B-002 sorte acumulada · B-003 coleções completas · B-004 simulação (Patrocínio, Coringa, Girar) · B-007 pedir personagem
(spec do S-018 antes do código).
