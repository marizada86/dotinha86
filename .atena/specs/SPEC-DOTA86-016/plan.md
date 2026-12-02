---
id: "PLAN-DOTA86-019"
spec_id: "SPEC-DOTA86-016"
status: "completed"
approval:
  mode: "per-batch"
---

# Plan of flight — SPEC-DOTA86-016

Revision: 2. Intenção em `.atena/vault/canon/PLAN-DOTA86-019-adaptar-regras-cartinha.md` (APROVADO r2). Este documento
é só a sequência executável do escopo aprovado: B-001 a B-004 e B-007. B-005 (perfil e vitrine) e B-006 (especificação
do M3) ficam fora deste voo até depois do playtest M1.4 e voltam como revisão do plano.

## Plan mode

- Origin: `planned`
- Reconstruction: `false`

## Recommended approach

Menor risco primeiro: ferramentas da coleção sem mexer na economia (B-001), depois a garantia de raridade com
simulação (B-002), coleções completas (B-003), simulação das mecânicas candidatas incluindo o **Patrocínio** (B-004) e,
por último, o sistema de **Pedir personagem** (B-007), que começa por uma especificação para o dono aprovar.

## Reuse

Motor em `engine/dota86` (regras só em `rules.py`, economia só em `economy.py`), `services.py` com Ledger, conquistas
em `achievements.py`, Manual do Guia, `economy_sim.py` e a Coleção em `Collection.jsx`.

## Implementation sequence

1. `S-001` — Filtros "Dá para fundir" e "Repetidos" na Coleção; conferir G5 no código
2. `S-002` — Fundir por lote (valida tudo antes de cobrar; um só lançamento)
3. `S-003` — Trava de segurança por carta (migração 0016)
4. `S-004` — Manual: 4 passos, Filtros e Privacidade; testes do lote
5. `S-005` — Sorte acumulada no motor e contadores por conta (migração 0017)
6. `S-006` — Simulador com a garantia, critérios E8 e evidência ECON-r8
7. `S-007` — Contador na Loja e no Manual; teste "nunca no meio do baú"
8. `S-008` — Conjuntos de catálogo e valor da carta (`sets.py`)
9. `S-009` — Conquistas e títulos de coleção
10. `S-010` — Tela de coleções no álbum
11. `S-011` — Simulação de Patrocínio, Coringa e Girar (sem código de produção)
12. `S-012` — Evidência ECON-r10 e decisão do dono (o ECON-r9 ficou com as coleções completas do B-003)
13. `S-018` — Especificação do Pedir personagem (DRAFT, D10–D12)
14. `S-019` — Modelo e API de pedidos (migração 0019)
15. `S-020` — Fila de aprovação no admin e lista para a temporada de catálogo
16. `S-021` — Tela Pedir personagem e item no Manual
17. `S-022` — Conquista "Olheiro", títulos e testes

Estado da execução: `.atena/state/conversations/local-3f224626-ab48-461f-b27c-7c40a4d19159/plan.yaml`.

## Approval checkpoints

Modo **por lote**. Cada lote é um checkpoint; a execução para antes de cada um que estiver pendente.

```yaml
mode: "per-batch"
checkpoints:
  - id: "B-001"
    steps:
      - "S-001"
      - "S-002"
      - "S-003"
      - "S-004"
  - id: "B-002"
    steps:
      - "S-005"
      - "S-006"
      - "S-007"
  - id: "B-003"
    steps:
      - "S-008"
      - "S-009"
      - "S-010"
  - id: "B-004"
    steps:
      - "S-011"
      - "S-012"
  - id: "B-007"
    steps:
      - "S-018"
      - "S-019"
      - "S-020"
      - "S-021"
      - "S-022"
```

## Expected changes

Ver PLAN-DOTA86-019 §5 (arquivos por etapa) e SPEC-DOTA86-016 (critérios C1, C2, T1 do B-001).

## Validation

- `python -B -m unittest discover -s tests` — motor verde.
- `docker compose run --rm api python manage.py test game` — API verde.
- `npm run test:manual` e `npm run test:guide` em `web/` — front verde; build de checagem no contêiner.
- `node .atena/methodology/0.5.0/tools/validate-add-state.cjs --conversation <chave> --require-executable` — estado.

## Limits

- Max retries: 3 por etapa.
- Orçamento de arquivos: o do PLAN-019 §5; o excedente vai ao relatório do lote.
- Sem nova dependência, sem commit e sem push sem autorização explícita do dono (add.yaml).

## Recovery

Migrações só aditivas (0016, 0017, 0018, 0019); desfazer por migração inversa e `git revert` do commit do lote
(quando houver); `data/seed/` copiado para o scratchpad antes de qualquer reescrita.

## Mandatory gates

Commit, merge, publicação, dependência nova, migração fora do banco de desenvolvimento, cobrança em Marizetes e
qualquer mudança de canon além do já aprovado.

## Approval record

```yaml
mode: "per-batch"
checkpoints:
  - id: "B-001"
    status: approved
    approved_at: "2026-12-01T18:37:47-03:00"
    approved_by: "dono, no chat (\"recomendações aprovadas\"); horário é o do registro"
    scope_revision: 2
    steps:
      - "S-001"
      - "S-002"
      - "S-003"
      - "S-004"
  - id: "B-002"
    status: approved
    approved_at: "2026-12-01T18:50:58-03:00"
    approved_by: "dono, no chat (\"Aprovar B-002\"); horário é o do registro"
    scope_revision: 2
    steps:
      - "S-005"
      - "S-006"
      - "S-007"
  - id: "B-003"
    status: approved
    approved_at: "2026-12-01T19:23:01-03:00"
    approved_by: "dono, no chat (\"aprovar b-003\"); horário é o do registro"
    scope_revision: 2
    steps:
      - "S-008"
      - "S-009"
      - "S-010"
  - id: "B-004"
    status: approved
    approved_at: "2026-12-01T20:14:52-03:00"
    approved_by: "dono, no chat (\"Aprovar B-004\"); horário é o do registro"
    scope_revision: 2
    steps:
      - "S-011"
      - "S-012"
  - id: "B-007"
    status: approved
    approved_at: "2026-12-01T21:40:37-03:00"
    approved_by: "dono, no chat (\"Aprovar B-007\"); horário é o do registro"
    scope_revision: 2
    steps:
      - "S-018"
      - "S-019"
      - "S-020"
      - "S-021"
      - "S-022"
```
