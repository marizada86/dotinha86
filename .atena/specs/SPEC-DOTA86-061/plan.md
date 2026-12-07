---
id: PLAN-DOTA86-061
spec_id: SPEC-DOTA86-061
revision: 2
status: draft
approval:
  mode: per-batch
---

# Plano de voo — SPEC-DOTA86-061

## Modo do plano

- Origem: `planned`.
- Reconstrução: `false`.
- Revisão: 2.

## Abordagem recomendada

Preservar os ativos e estilo v1 existentes. Primeiro curar e congelar a lista de equipes Tier 1; depois preparar uma proposta visual DRAFT compatível com arte fã-made fiel. Pilotar uma equipe antes de ampliar para as demais. Produzir imagens de itens e personagens em lotes separados após validar o piloto. Separar prompts, candidatos, aprovação visual, integração e eventual publicação.

## Reuso

- Reusar `VISUAL-DOTA86-001` r13 para materiais, paleta, contraste, espaço de carta, acessibilidade e ausência de texto desenhado.
- Reusar fichas e versionamento de `art/prompts/` e manter o estilo v1 intacto.
- Consultar `data/seed/teams.json`, `data/seed/pros.json`, `data/seed/career_rosters.json` e pesquisa/evidências pertinentes; validar atualidade antes de congelar qualquer elenco.
- Reusar o registro de geração proposto por PLAN-DOTA86-018, complementando-o com proveniência e revisão humana de fidelidade.

## Sequência de implementação

1. `S-001` — Identificar fontes, data de corte e critério operacional para equipes Tier 1.
2. `S-002` — Montar lista candidata de equipes, edições e jogadores do primeiro lote, preservando fontes e lacunas.
3. `S-003` — Preparar proposta DRAFT de revisão do contrato visual e arquitetura de prompt v2, sem substituir regras CANON.
4. `S-004` — Escrever prompts piloto para os jogadores da primeira equipe aprovada, depois de aprovados os gates de identidade e referência.
5. `S-005` — Gerar e revisar candidatos do piloto, após os gates de referência e provedor.
6. `S-006` — Escrever e gerar arte de jogadores das demais equipes Tier 1 aprovadas.
7. `S-007` — Escrever e gerar arte de itens do catálogo aprovado.
8. `S-008` — Escrever e gerar arte de personagens do catálogo aprovado.

## Checkpoints por lote

- `B-001` — executar S-001 e S-002: curadoria Tier 1 com fontes datadas e lista candidata para decisão do usuário. **PENDENTE.**
- `B-002` — executar S-003: proposta de regras visuais v2 e arquitetura de prompt para revisão. Requer aprovação separada da revisão CANON antes de qualquer geração de figuras.
- `B-003` — executar S-004 e S-005: prompts e candidatos da primeira equipe Tier 1 selecionada; exige lista aprovada, referências autorizadas e decisão sobre o gerador/envio.
- `B-004` — executar S-006 para os demais jogadores das equipes Tier 1; a lista/escopo de cada lote será explicitada após o piloto.
- `B-005` — executar S-007 para itens, com cartas e conjunto de referências explicitados antes do lote.
- `B-006` — executar S-008 para personagens, com cartas e conjunto de referências explicitados antes do lote.

```yaml
mode: per-batch
checkpoints:
  - id: B-001
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-001
      - S-002
  - id: B-002
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-003
  - id: B-003
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-004
      - S-005
  - id: B-004
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-006
  - id: B-005
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-007
  - id: B-006
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-008
```

## Mudanças esperadas

- `.atena/specs/SPEC-DOTA86-061/` — plano, tarefas, aceite e estado de aprovação.
- `.atena/vault/drafts/` — proposta visual v2, sujeita a aprovação explícita.
- `art/prompts/` — fichas versionadas após autorização dos lotes correspondentes.
- `art/raw/<ID>/` — imagens brutas fora do Git, apenas após autorização de geração.
- Nenhuma mudança planejada em runtime, catálogo, integração web ou conteúdo CANON nesta execução.

## Validação

- Conferir que cada equipe/jogador tem fonte, data de corte e vínculo ao catálogo/edição.
- Comparar cada candidato em miniatura e no slot real da carta; anotar avaliação humana de fidelidade.
- Conferir metadados de prompt, versão de estilo, referência e gerador em cada ficha.
- Validar o contrato ADD e links/referências da spec ao concluir, sem repetir checks sem mudança ou falha.

## Limites

- Retentativas por geração: definir no lote piloto após conhecer limites do gerador; parar se a fidelidade exigir mudar o escopo ou custo.
- Caminhos: somente os listados nesta spec.
- Custo, serviço pago e envio de referências: aprovação específica antes de uso.

## Recuperação

Manter estilo v1 e arte atual intactos; novos prompts e candidatos são identificados por ID/revisão e podem ser retirados sem afetar cartas existentes. Não promover CANON nem conectar ativos ao jogo como efeito de rollback.

## Gates obrigatórios

- Aprovação explícita da revisão concreta da bíblia antes de gerar figuras fiéis que conflitam com as regras atuais.
- Aprovação específica antes de enviar imagens de referência a qualquer provedor externo, usar ferramenta paga, instalar dependência, integrar ao site, publicar ou compartilhar externamente.
- Direitos/condições de uso das referências e do gerador devem ser registrados; uso fã-made não equivale a autorização de terceiros.

## Registro de aprovação

```yaml
mode: per-batch
checkpoints:
  - id: B-001
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-001
      - S-002
  - id: B-002
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-003
  - id: B-003
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-004
      - S-005
  - id: B-004
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-006
  - id: B-005
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-007
  - id: B-006
    status: pending
    approved_at: null
    approved_by: null
    scope_revision: 2
    steps:
      - S-008
```

## Progresso e handoff preparado

Revisão 2 · 0 de 8 etapas concluídas · 8 etapas restantes.

| Etapa | Objetivo | Entradas | Saída | Checks/ação | Checkpoint/estado |
|---|---|---|---|---|---|
| S-001 | Definir fontes e critério Tier 1 | Catálogo e pesquisa local; fontes atuais a verificar | critério datado | registrar fonte e lacunas | B-001 pendente |
| S-002 | Propor primeira lista de equipes e elencos | critério S-001 e catálogos | lista para decisão do usuário | conferir edição e vínculos | B-001 pendente |
| S-003 | Especificar proposta visual e prompt v2 | bíblia r13, PLAN-015/018 | DRAFT para revisar | conferir conflitos e proveniência | B-002 pendente |
| S-004 | Escrever prompts piloto | lista e regras aprovadas; referências autorizadas | prompts de uma equipe | conferir identidade e proveniência | B-003 pendente |
| S-005 | Gerar/revisar piloto | prompts e provedor aprovados | candidatos revisados | inspeção humana no tamanho da carta | B-003 pendente |
| S-006 | Expandir jogadores Tier 1 | piloto aceito e listas por lote | fichas/candidatos versionados | checks de cada lote aprovado | B-004 pendente |
| S-007 | Criar arte de itens | catálogo e referências aprovados | fichas/candidatos de itens | checks de cada lote aprovado | B-005 pendente |
| S-008 | Criar arte de personagens | catálogo e referências aprovados | fichas/candidatos de personagens | checks de cada lote aprovado | B-006 pendente |

No fim de cada etapa registrar resultado real, evidência e o próximo lote, sem avançar checkpoint pendente.
