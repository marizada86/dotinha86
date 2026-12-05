---
id: PLAN-DOTA86-059
spec_id: SPEC-DOTA86-059
revision: 1
status: in-progress
origin: planned
approval:
  mode: per-plan
  checkpoint: B-004-R2
  status: approved
  approved_by: usuário
  approved_at: "2026-12-05"
  covers: [B-004a, B-004b, B-004c, B-004d]
---

# Plano de voo — completar povoamento da carreira

## Recomendação

Executar uma aprovação única do escopo inteiro e trabalhar em quatro lotes internos, com gates de qualidade entre eles. Isso mantém a sequência segura sem pedir novas aprovações por lote. O reset global fica por último, depois de catálogo validado e backup restaurável.

## Etapas

| ID | Atividade | Entrada | Saída e checks |
|---|---|---|---|
| B-004a | Concluir pesquisa dos 26 times atuais em 2026, Tier 1–4 e abertas/qualifiers verificáveis; fechar aliases e lacunas | Ledgers L-001–L-055 e fila L-041 | Manifesto por evento e roster; deduplicação, cobertura por trilha/tier/time, fontes e gaps revisados |
| B-004b | Povoar jogadores, snapshots e cartas event-scoped dos rosters confirmados | Manifesto B-004a | Dados atualizados; IDs existentes preservados; novos IDs únicos; validação de relações e catálogo |
| B-004c | Auditar integração e escopo | Diff de B-004b, catálogos e mapeamentos | Checks existentes de integridade, migrações e testes focados; relatório de diferenças e evidência |
| B-004d | Resetar toda progressão de contas segundo a matriz aprovada | Catálogo B-004c aprovado; backup restaurável; contagem agregada | Nova geração por conta, defaults documentados, ativos reiniciados, identidades/entitlements e Ledger preservados; reconciliação pós-reset |

## Gates de execução

1. Uma aprovação explícita de `PLAN-DOTA86-059 r1 / B-004-R2` autoriza todas as quatro etapas dentro do escopo, inclusive a alteração destrutiva de progresso em todas as contas.
2. B-004b inicia quando B-004a fecha com gaps identificados e cobertura mensurável. B-004c inicia após povoamento.
3. B-004d só inicia se B-004c passar, backup e restauração em cópia forem comprovados, e todos os campos afetados estiverem classificados. Falha em qualquer gate suspende somente o passo dependente; não amplia escopo.
4. Não calibrar ou mexer em poder, recompensas, economia, seeds ou balanceamento nesta revisão.

## Recuperação

Manter snapshots/diffs locais antes das mudanças de catálogo. Para reset, manter backup recuperável protegido, provar restauração fora dos dados ativos e registrar geração/deltas. Em falha pós-reset, interromper escrita, restaurar o backup e reconciliar os totais antes de retomar.

## Evidências de encerramento

Atualizar `.atena/evidence/CARREIRA-B004-INVENTARIO.md`; produzir evidências novas de povoamento/auditoria e reset com contagens agregadas. Reconciliar este plano e seu estado operacional após cada lote, preservando a aprovação única e o progresso real.
