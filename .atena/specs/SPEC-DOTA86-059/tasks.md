---
spec_id: SPEC-DOTA86-059
revision: 1
status: DRAFT
---

# Tarefas delimitadas

## B-004a — inventário

- Retomar a fila L-041 e reconciliar candidatos por evento, região, tier, edição e time.
- Verificar fontes primárias disponíveis, resultados e rosters da edição; registrar conflitos e lacunas sem inferência não marcada.
- Emitir contagem/cobertura para 26 times atuais e congelar manifesto de entrada para povoamento.

## B-004b — povoamento

- Comparar manifesto com cartas, jogadores e snapshots já existentes.
- Criar apenas registros ausentes elegíveis; usar IDs determinísticos e manter as identidades legadas.
- Aplicar alterações ao catálogo/rosters/mapeamentos que estejam diretamente no escopo; registrar diff.

## B-004c — auditoria

- Executar validadores existentes de dados, referências, migrações e testes focados do catálogo/carreira.
- Conferir IDs, duplicatas, integridade de relacionamentos e ausência de alterações de calibração.
- Registrar resultados, limitações e aceite de B-004c.

## B-004d — reset global

- Mapear as contas existentes por identificador interno e calcular somente contagens agregadas.
- Conferir cada campo de conta contra a matriz da evidência S-001: resetar progresso/ativos e defaults; preservar identidade/login/entitlements; segmentar Ledger por nova geração sem apagar linhas históricas.
- Produzir backup recuperável e comprovar restauração em cópia isolada antes de alterar dados ativos.
- Executar uma única operação idempotente, com registro de geração/deltas, sobre o universo enumerado.
- Validar totais, defaults, campos preservados, consulta de histórico e acesso em amostras sem expor PII; produzir evidência do reset.

## Restrições

- Não executar nenhuma tarefa antes da aprovação de plano pendente.
- Não incluir contas de teste externas ou serviços remotos sem autorização própria.
- Se uma tabela/field não estiver coberto pela matriz, interromper o reset até classificar por regra dentro do escopo ou registrar bloqueio para decisão do usuário.
- Não executar calibração nesta spec.
