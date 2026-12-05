---
id: "PLAN-DOTA86-058"
spec_id: "SPEC-DOTA86-058"
revision: 1
status: "draft"
approval:
  mode: "unconfigured"
  checkpoints: []
---

# Plano de voo — SPEC-DOTA86-058

## Modo e recomendação

- Origem `planned`; reconstrução `false`; estado DRAFT, não executável até escolha do modo.
- Recomendo **por lote**: as áreas têm dependências e impactos distintos, há trabalho concorrente aberto e MMR tem gate próprio. A escolha é do usuário.

## Abordagem e reuso

Primeiro conferir B-006 e os diffs compartilhados. Depois tratar apenas lacunas novas de montagem, reparo e leitura de desafio com dados/componentes existentes. MMR fica isolado e depende do gate da SPEC-019 r2. Economia, pacotes e reset global ficam para decisão própria.

- SPEC-055 r2/B-004/B-005: preparação, retratos, filas por fase e alerta de quebrados; B-006 antes de tocar nos mesmos caminhos.
- SPEC-056 r4/B-003: carreira implementada; sem reabrir catálogo ou progressão.
- SPEC-023: replay, barra de vantagem, 1×/2× e pulo.
- SPEC-019 r2/MMR-r4: regra de MMR e cinco defesas ativas.
- PLAN-DOTA86-005/007/008/012: reparo/economia/acessibilidade/baús aprovados.

## Sequência

1. `S-001` — Confirmar B-006, reler diffs e classificar cada item do áudio como coberto, lacuna ou conflito. Preparar lista de arquivos sem sobrescrever.
2. `S-002` — Filtros de posição/função, atributos e fase; sugestões da tática com cartas possuídas; sem sobrescrever deck.
3. `S-003` — Reparo por favoritos/lote/filtro, com preview de custo, confirmação e cancelamento sem mutação.
4. `S-004` — Nível qualitativo do desafio por escala existente, rótulo/ícone/cor; manter controles/resultados do replay e sem porcentagem não validada.
5. `S-005` — Integração MMR conforme SPEC-019 apenas se cinco defesas ativas forem comprovadas; caso contrário documentar adiamento.
6. `S-006` — Checks focados, navegador desktop/celular, playtest humano e reconciliação sem tocar em alterações paralelas.

## Checkpoints

- `per-plan`: checkpoint `PLAN` cobre S-001–S-006, gates independentes mantidos.
- `per-batch`: `B-001` S-001; `B-002` S-002–S-004; `B-003` S-005; `B-004` S-006.
- `per-step`: checkpoints S-001–S-006.

```yaml
mode: "unconfigured"
checkpoints: []
```

## Alterações esperadas

- `.atena/specs/SPEC-DOTA86-058/` — artefatos desta proposta.
- `.atena/evidence/AUDIO-DOTA86-2026-12-04-analise.md` — origem e reconciliação DRAFT.
- Código possível, condicionado a diff e checkpoint: UI Decks/Challenge/Collection/Oficina, regras de reparo e MMR apenas após gate.
- `.atena/state/conversations/local-dot86-audio-decisoes-20261204/plan.yaml` — ativar após escolha do modo.
- Não editar HANDOFF, estado/planos de outras conversas, nem substituir alterações locais existentes.

## Validação planejada

- Conferir filtros/sugestões com posse, posição, atributo, fase e salvar/cancelar deck.
- Conferir custo/seleção de reparo e cancelamento sem mudança.
- Conferir faixas de desafio e ausência de percentuais sem calibração.
- Regressões pertinentes a preparação B-006, Decks, coleção/Oficina, carreira e replay.
- Se MMR elegível: gates/migração/API/UI e critérios S1–S4 da SPEC-019; 10 de calibração, nunca 15 sem revisão.
- Antes de playtest, informar build/escopo, objetivo, procedimento, observações e critérios; usuário avalia sensação/dificuldade/diversão.
- Nenhum teste foi executado neste turno; validação ocorre só após checkpoints.

## Limites e recuperação

- Até 2 retentativas por falha localizada; depois registrar e parar o lote.
- Até 12 arquivos de produto nos lotes S-002–S-004; migração só com necessidade comprovada e gate específico.
- Sem dependência nova, custo pago, acesso remoto, publicação, commit, deploy, reset de dados ou promoção canônica.
- Antes de editar, examinar diff e preservar conteúdo paralelo; recuperar somente hunks introduzidos pelo lote. MMR permanece desligado se migração/integração falhar.

## Gates independentes

- Promoção CANON, preço/recompensa/pacote e alteração de regra: aprovação explícita de conteúdo/revisão.
- MMR: checkpoint e condição SPEC-019 r2.
- Reset coletivo/permissões: fora do plano, requer autorização concreta separada.
- Commit/publicação/deploy: não autorizados por este plano.

## Registro de aprovação

```yaml
mode: "unconfigured"
checkpoints: []
```

## Progresso e próxima etapa

Revisão 1 · **1/6 etapas de preparação concluída; 5 etapas de execução pendentes**. Atividade: preparar spec e checkpoint. Aprovação `PLAN` pendente, modo ainda não escolhido; nenhuma implementação executada.

| Etapa | Objetivo | Entradas | Entrega | Checks | Checkpoint/estado |
| --- | --- | --- | --- | --- | --- |
| S-001 | Reconciliar B-006/diffs | SPEC-055/056/057/019 e evidência local | matriz cobertura/lacunas | leitura/diff; sem overwrite | B-001; preflight preparado, implementação pendente |
| S-002 | Busca e sugestões | dados reais de cartas/deck | filtros sem sobrescrita | posse/fase/posição/salvar/cancelar | B-002 ou S-002; pendente |
| S-003 | Reparo seletivo | regras/custos e Oficina | seleção, preview e confirmação | custo/cancelamento | B-002 ou S-003; pendente |
| S-004 | Leitura de desafio/replay | escala e SPEC-023/056 | categorias qualitativas | legenda; sem % não calibrada | B-002 ou S-004; pendente |
| S-005 | Integração MMR condicionada | SPEC-019 r2 e gate | API/UI conforme spec | cinco defesas, S1–S4 | B-003 ou S-005; pendente/deferível |
| S-006 | Verificar/playtest | versão integrada | evidência/reconciliação | checks, viewport e feedback humano | B-004 ou S-006; pendente |

