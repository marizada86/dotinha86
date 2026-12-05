---
id: SPEC-DOTA86-059
title: "Carreira · conclusão de inventário, povoamento e preparação de contas"
revision: 1
status: DRAFT
origin: scope-change-proposal
implementation_preceded_spec: false
created: "2026-12-04"
canonical_refs:
  - SPEC-DOTA86-056
evidence_refs:
  - CARREIRA-B004-INVENTARIO
  - CARREIRA-B002-POPULACAO
  - CARREIRA-B003-IMPLEMENTACAO
  - PLAYTEST-TOOLS-S001-2026-12-04
---

# Escopo proposto

## Objetivo

Concluir a cobertura de competições de 2026 e povoar o modo Carreira com os jogadores e rosters verificáveis dos times recomendados, então preparar e executar um reset de progressão para todas as contas. Uma única aprovação por plano cobre as quatro etapas abaixo; a execução continua sequencial e só avança quando a etapa anterior passar seus critérios.

Este documento é DRAFT. Não promove conteúdo a canon nem autoriza implementação até aprovação explícita da revisão 1 deste plano. A aprovação deve citar a inclusão do reset global de progressão descrito aqui.

## Estado atual e evidência

- B-003 de SPEC-DOTA86-056 está concluído: Pro Net, trilhas e estrutura de carreira foram implementados; calibração não foi executada.
- B-004a está em andamento: há 55 ledgers de eventos; L-041 ainda tem eventos candidatos, aliases e lacunas de roster por verificar.
- B-004b não começou. A base anterior inclui 180 cartas event-scoped e 37 snapshots; preservar IDs existentes.
- A autorização anterior `per-plan` cobriu B-004a e B-004b, mas excluiu expressamente reset de contas. Ela não autoriza este escopo ampliado.
- O reset Playtester existente não equivale a um reset global. Evidência local recomenda resetar ativos e progresso de jogo, incrementar geração, preservar identidade/autenticação/entitlements e manter Ledger auditável.

## Escopo

### Incluído

1. **B-004a — fechar inventário:** concluir o manifesto verificável de eventos, participações e rosters de 2026 para os 26 times marcados como atuais entre os 35 recomendados; cobrir Tier 1–4, qualifiers regionais e abertas documentadas; resolver aliases/deduplicação; manter divergências e fontes ausentes como lacunas nomeadas.
2. **B-004b — povoar catálogo:** criar/atualizar snapshots por evento e cartas para todos os jogadores elegíveis comprovados nos rosters desses times. Preservar os IDs já publicados, usar IDs event-scoped estáveis, evitar duplicatas e manter cartas com dados não confirmados sinalizadas como incompletas em vez de inventar atributos.
3. **B-004c — auditar integração:** validar manifesto, relações de time/evento/jogador/carta, mapeamentos de carreira, referências e compatibilidade com o catálogo atual. Corrigir apenas problemas introduzidos pelo povoamento dentro deste escopo.
4. **B-004d — reset global de progressão:** após B-004c, preparar backup recuperável e relatório de contagem; aplicar a todas as contas existentes o estado inicial de jogador novo definido pela matriz de S-001. Incrementar geração para que o histórico anterior não conte na nova progressão. Preservar login, identificadores de conta, data de criação, nick/perfil, flags de Playtester e benefícios externos (subscriber/fundador). Manter registros antigos do Ledger consultáveis e auditáveis. Cartas/itens próprios, decks, partidas, descobertas, claims, progresso, carreira, economia local, pity e demais ativos/progresso reiniciam nos padrões iniciais documentados.

### Excluído

- Calibração de poder, curva de progressão, dificuldade, economia, recompensas, seeds, balanceamento ou taxas.
- Alteração das regras/conteúdo canônicos das trilhas, torneios ou fases já implementadas.
- Adicionar organizações além dos 35 times recomendados ou declarar cobertura factual quando fontes não comprovarem a informação.
- Apagar contas, credenciais, dados de login, identidade, benefícios externos ou Ledger histórico.
- Reset automático durante deploy/startup ou reset parcial sem relatório e backup verificável.

## Lacunas e tratamento

- Cobertura e volume final ainda desconhecidos até fechar L-041. É resolvível dentro de B-004a; lacunas factuais permanecem visíveis e não bloqueiam o povoamento de entradas comprovadas.
- As cinco fontes frágeis e conflitos de roster atuais devem ser confirmados por fontes primárias ou permanecer explicitamente sem preenchimento.
- Antes do reset, reconciliar o inventário de tabelas/dados da implementação atual com a matriz de S-001. Qualquer campo de conta não classificado como resetar ou preservar bloqueia apenas B-004d até ser classificado dentro dos limites aprovados; nunca presumir exclusão.
- Contas afetadas, totais e janela operacional só podem ser conhecidos por leitura imediatamente anterior ao reset; registrar esses valores na evidência, sem expor dados pessoais.

## Impactos e recuperação

- O catálogo de carreira e as migrações locais serão alterados em B-004b/c, com IDs anteriores preservados.
- B-004d altera dados de todas as contas: progresso e ativos próprios de jogo retornam ao estado inicial. É uma operação destrutiva sobre progresso; a aprovação do plano inclui expressamente esse impacto.
- Antes de B-004d, gerar backup local/recuperável, validar restauração em cópia isolada e salvar contagens agregadas. Se backup ou restauração falhar, não executar reset.
- Registrar geração e deltas no Ledger; nunca apagar o histórico. Se validação pós-reset falhar, interromper novas operações e restaurar backup antes de reabrir o serviço.

## Critérios de aceitação

- B-004a: cada participação confirmada dos 26 times tem evento, região/trilha, tier, edição e fonte; aliases são deduplicados; cobertura e lacunas são contabilizadas por time/região/tier.
- B-004b: cada jogador comprovado tem associação ao roster/evento apropriado; IDs antigos permanecem idênticos; novos IDs são únicos e estáveis; dados não confirmados ficam marcados como lacuna.
- B-004c: validador do manifesto/catálogo e checks de integridade passam; nenhum roster aponta para carta inexistente; relatório de diff confirma escopo limitado.
- B-004d: relatório de contagem e backup/restauração aprovados; universo de contas é enumerado sem PII; todas as contas recebem a nova geração e defaults; campos preservados não mudam; histórico do Ledger permanece consultável; amostras representativas e totais agregados passam a validação.
- Nenhuma calibração ou alteração fora do escopo aparece no diff.

## Validação e evidência

Usar checks existentes de validação de catálogos, migrações e testes focados indicados em `tasks.md`. Salvar manifesto e relatórios de B-004a/b/c em `.atena/evidence/`; registrar backup, contagens agregadas, geração e validação do reset em evidência separada, sem credenciais nem dados pessoais. Executar `git diff --check` ao fechar mudanças locais.

## Decisões e aprovação

- Decisão de aprovação proposta: `per-plan`; um checkpoint `B-004-R2` cobre B-004a, B-004b, B-004c e B-004d, em sequência, sem novas aprovações intermediárias.
- A aprovação explícita desta revisão autoriza a população de catálogo e o reset global de progresso nos limites escritos acima. Não autoriza calibração, publicação, deploy ou compartilhamento externo.
- Conteúdo permanece DRAFT até aprovação explícita. A revisão só passa a executável quando o usuário aprovar este escopo consolidado.
