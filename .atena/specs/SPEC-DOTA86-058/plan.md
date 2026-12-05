---
id: "PLAN-DOTA86-058"
spec_id: "SPEC-DOTA86-058"
revision: 2
status: "active"
approval:
  mode: "per-batch"
  checkpoints:
    - id: "B-001"
      status: "approved"
      approved_at: "2026-12-04T19:34:48Z"
      approved_by: "user (explicit approval in this conversation)"
      scope_revision: 2
      steps:
        - "S-001"
    - id: "B-002"
      status: "approved"
      approved_at: "2026-12-04T19:46:46Z"
      approved_by: "user (explicit approval in this conversation)"
      scope_revision: 2
      steps:
        - "S-002"
        - "S-003"
        - "S-004"
    - id: "B-003"
      status: "pending"
      approved_at: null
      approved_by: null
      scope_revision: 2
      steps:
        - "S-005"
        - "S-006"
        - "S-007"
    - id: "B-004"
      status: "pending"
      approved_at: null
      approved_by: null
      scope_revision: 2
      steps:
        - "S-008"
    - id: "B-005"
      status: "pending"
      approved_at: null
      approved_by: null
      scope_revision: 2
      steps:
        - "S-009"
---

# Plano de voo — SPEC-DOTA86-058

## Modo e recomendação

- Origem `planned`; reconstrução `false`; revisão 2 ativa. B-001 e B-002 foram concluídos; B-003 está pendente e bloqueia S-005.
- Modo escolhido pelo usuário: **por lote**. Isso define a cadência; não aprova automaticamente nenhum lote.

## Abordagem e reuso

Primeiro conferir B-006, diffs e a cobertura das duas gravações. Tratar apenas lacunas comprovadas de deck, coleção, detalhes de carta/pro-player e leitura do desafio, reutilizando dados/componentes existentes. Baú limita-se a avaliar interação visual, mantendo as recompensas atuais. Economia, regras de lanes e reset coletivo ficam para decisões próprias.

- SPEC-055 r2/B-004/B-005: preparação, retratos, filas por fase e alerta de quebrados; confirmar B-006 antes de tocar nos mesmos caminhos.
- SPEC-056 r4/B-003: carreira implementada; reconciliar progressão gradual com estado existente, sem reabrir catálogo/conteúdo ou calibração já concluídos.
- SPEC-023: replay, barra de vantagem, 1×/2× e pulo; preservar.
- SPEC-019/revisao-r2.md e MMR-r4: última decisão do dono (bot conta numa das dez calibrações, sem dobro; mínimo cinco defesas para construir M5.2–M5.4). A base `spec.md` está desatualizada nessa regra; resolver a divergência antes de integrar. Última coleta conhecida: duas defesas ativas.
- PLAN-DOTA86-005/007/008/012/023/024: reparo, economia, acessibilidade, baús e preço vigentes; não alterar por esta revisão.
- Evidência: as duas gravações e suas análises DRAFT em `.atena/evidence/`.

## Sequência e entregas

1. `S-001` — Confirmar B-006, reler diffs e classificar ambas gravações como cobertas, lacunas, hipóteses ou conflitos; preparar lista de arquivos sem sobrescrever. **Concluído em B-001; ver evidência de reconciliação.**
2. `S-002` — Filtros de posição/função, atributos e fase; sugestões de tática com cartas possuídas e escolha/salvamento explícitos.
3. `S-003` — Reparo por favoritos/lote/filtro, preview de custo, confirmação e cancelamento sem mutação. Excluir cartas comuns é experimento opcional e não regra até a economia ser avaliada.
4. `S-004` — Nível qualitativo do desafio pela escala existente, com rótulo/ícone/cor; preservar replay/densidade atual até playtest.
5. `S-005` — Confirmar lacuna e campos existentes para navegação contínua/categorizada da coleção, imagens e detalhe contextual de carta.
6. `S-006` — Perfil do pro-player com heróis de assinatura por posição e informações existentes; documentar campos ausentes, sem completar catálogo por inferência.
7. `S-007` — Avaliar cartas viradas, revelar todas e sinal acessível de raridade no baú; contagem e prêmios ficam iguais, sem skip pago.
8. `S-008` — MMR conforme a decisão de `SPEC-DOTA86-019/revisao-r2.md` somente se cinco defesas ativas forem comprovadas e a divergência da spec base for resolvida; caso contrário registrar adiamento.
9. `S-009` — Checks focados, viewport desktop/celular, playtest humano e reconciliação sem tocar em alterações paralelas.

## Checkpoints

- `per-plan`: `PLAN` cobre S-001–S-009; gates independentes continuam aplicáveis.
- `per-batch`: `B-001` S-001; `B-002` S-002–S-004; `B-003` S-005–S-007; `B-004` S-008; `B-005` S-009.
- `per-step`: checkpoints S-001–S-009.

**B-001:** approved by the user on 2026-12-04. Scope: execute S-001 only.
**B-002:** approved by the user on 2026-12-04. Scope: S-002–S-004. Ready to execute after the completed B-006 and the approved/implemented B-007 preparation UI deviation.

```yaml
mode: "per-batch"
checkpoints:
  - id: "B-001"
    status: approved
    approved_at: "2026-12-04T19:34:48Z"
    approved_by: "user (explicit approval in this conversation)"
    scope_revision: 2
    steps:
      - "S-001"
  - id: "B-002"
    status: approved
    approved_at: "2026-12-04T19:46:46Z"
    approved_by: "user (explicit approval in this conversation)"
    scope_revision: 2
    steps:
      - "S-002"
      - "S-003"
      - "S-004"
  - id: "B-003"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - "S-005"
      - "S-006"
      - "S-007"
  - id: "B-004"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - "S-008"
  - id: "B-005"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - "S-009"
```

## Arquivos e impacto esperado

- Artefatos desta proposta: `.atena/specs/SPEC-DOTA86-058/` e análises/transcrições das duas gravações em `.atena/evidence/`.
- `.atena/evidence/AUDIO-DOTA86-B001-RECONCILIACAO-2026-12-04.md` — resultado e matriz de B-001.
- Código possível, após checkpoint e diff: UI Decks/Collection/Oficina/Challenge e componentes de carta/perfil/baú. Os caminhos concretos serão inventariados em S-001.
- Regras de reparo/combate/MMR ou migração somente quando aprovadas pela spec correspondente e seus gates.
- `.atena/state/conversations/local-dot86-audio-decisoes-20261204/plan.yaml` registra plano ativo e o próximo checkpoint pendente desta conversa.
- Não editar HANDOFF, estados/planos de outras conversas ou substituir alterações locais existentes.

## Validação planejada

- Conferir filtros/sugestões com posse, posição, atributo, fase e salvar/cancelar deck.
- Conferir preview, custo, seleção de reparo e cancelamento sem mudança.
- Conferir faixas de desafio e ausência de percentuais sem calibração.
- Conferir navegação/contexto, detalhes baseados em catálogo e perfil de pro-player; lacunas ficam explícitas.
- Avaliar baú sem alterar contagem/prêmio nem exigir espera/pagamento; validar acessibilidade de raridade.
- Regressões pertinentes a preparação B-006, Decks, coleção/Oficina, carreira e replay.
- MMR elegível: gates/API/UI e critérios S1–S4 da SPEC-019; dez calibrações com bots conforme a revisão r2, não quinze sem revisão.
- Antes do playtest, registrar build, escopo, objetivo e roteiro; recolher feedback humano sobre clareza, dificuldade e diversão.
- Nenhum teste foi executado nesta etapa de planejamento.

## Limites, recuperação e gates independentes

- Até 2 retentativas por falha localizada; depois registrar e parar o lote.
- Até 12 arquivos de produto nos lotes S-002–S-007; migração só com necessidade comprovada e gate específico.
- Sem dependência nova, custo pago, acesso remoto, publicação, commit, deploy, reset de dados ou promoção canônica.
- Antes de editar, examinar diffs e preservar conteúdo paralelo; recuperar só hunks introduzidos pelo lote. MMR permanece desligado se seu gate falhar.
- Promoção CANON, alteração de preço/recompensa/pacote e mudança de regra requer aprovação explícita própria.
- Regras por lane/solo kills, durabilidade, desgaste, grind, limite diário, monetização, animação/skip de baú e reset coletivo não entram nesta execução. Pedidos novos exigem revisão/decisão apropriada.

## Approval record

```yaml
mode: "per-batch"
checkpoints:
  - id: "B-001"
    status: approved
    approved_at: "2026-12-04T19:34:48Z"
    approved_by: "user (explicit approval in this conversation)"
    scope_revision: 2
    steps:
      - "S-001"
  - id: "B-002"
    status: approved
    approved_at: "2026-12-04T19:46:46Z"
    approved_by: "user (explicit approval in this conversation)"
    scope_revision: 2
    steps:
      - "S-002"
      - "S-003"
      - "S-004"
  - id: "B-003"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - "S-005"
      - "S-006"
      - "S-007"
  - id: "B-004"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - "S-008"
  - id: "B-005"
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - "S-009"
```

## Progresso e próxima etapa

Revisão 2 · **4/9 etapas concluídas; S-005 é a próxima etapa, com 4 etapas depois dela**. S-001/B-001 concluiu a reconciliação e registrou a [matriz de cobertura e lacunas](../../evidence/AUDIO-DOTA86-B001-RECONCILIACAO-2026-12-04.md). A dependência B-006 e o desvio visual DEV-002/B-007 foram concluídos; S-002 concluiu filtros por posição/função, atributo e fila, e prévia tática com escolha explícita. Evidência: [S-002](../../evidence/AUDIO-DOTA86-S002-2026-12-04.md). S-003 concluiu seleção/preview/cancelamento de reparo; evidência: [S-003](../../evidence/AUDIO-DOTA86-S003-2026-12-04.md). S-004 concluiu rótulo comparativo de desafio e legenda; limiares heurísticos seguem sem calibração. Evidência: [S-004](../../evidence/AUDIO-DOTA86-S004-2026-12-04.md). B-002 (S-002–S-004) foi concluído; B-003, necessário para S-005–S-007, segue pendente.

| Etapa | Objetivo | Entradas | Entrega | Checks | Checkpoint/estado |
| --- | --- | --- | --- | --- | --- |
| S-001 | Reconciliar gravações/B-006/diffs | SPEC-055/056/057/019 e evidências | matriz cobertura/lacunas | leitura/diff; sem overwrite | B-001; concluído — evidência registrada |
| S-002 | Busca e sugestões | dados de carta/deck; resultado B-006 e diffs | filtros sem sobrescrita | posse/fase/posição/salvar/cancelar | B-002 aprovado; concluído — evidência registrada |
| S-003 | Reparo seletivo | regras/custos/Oficina | seleção, preview, confirmação | custo/cancelamento | B-002 aprovado; concluído — [evidência](../../evidence/AUDIO-DOTA86-S003-2026-12-04.md) |
| S-004 | Desafio/replay | escala e SPEC-023/056 | categoria qualitativa | legenda; sem % não calibrada | B-002 aprovado; concluído — [evidência](../../evidence/AUDIO-DOTA86-S004-2026-12-04.md) |
| S-005 | Navegação e detalhes de cartas | catálogo/UI atual | gaveta/lista e detalhe contextual | fonte/campos/contexto | B-003 pendente; próxima etapa, aguarda checkpoint |
| S-006 | Perfil de pro-player | dados de jogador atuais | detalhes e assinaturas por posição | campos rastreáveis | B-003 ou S-006; pendente |
| S-007 | Revelação de baú | UI e PLAN-012 | avaliação visual com reveal all | prêmio/contagem constantes, acessibilidade | B-003 ou S-007; pendente |
| S-008 | MMR condicional | SPEC-019 r2 e gate | integrar ou adiar | cinco defesas, S1–S4 | B-004 ou S-008; pendente/deferível |
| S-009 | Verificar/playtest | versão integrada | evidência/reconciliação | checks, viewport e feedback | B-005 ou S-009; pendente |
