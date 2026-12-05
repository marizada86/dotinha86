---
id: PLAN-DOTA86-056-B002-DRAFT
parent_plan: PLAN-DOTA86-056
revision: 3
status: DRAFT
origin: approved-batch-scope
---

# B-002 — cartas e lineups por snapshot de roster

## Autorização e escopo

O usuário aprovou “novas cartas por evento (recomendado)” em 2026-12-04, mantendo as 175 cartas/IDs existentes intactos. Este lote usa exclusivamente os 35 times recomendados e os snapshots já pesquisados em `CARREIRA-B001-TIMES-TABELA.md`. A aprovação inclui adicionar IDs de carta por evento, registrar roster→IDs e ligar os adversários já existentes da Carreira ao snapshot correto. Não inclui ampliar a pesquisa a todo o calendário anual de 2026, alterar nomes/IDs existentes, povoar trilhas novas nem calibrar.

## Entregas

1. Criar manifesto de snapshots de roster com fonte, evento/edição, `team_id`, posição e `pro_id` por jogador. Manter snapshots diferentes de LGD e L1 separados; incluir Rebeldes OQ1 somente, sem vincular o roster tardio a partidas sem confirmação.
2. Criar cartas de jogador com IDs novos por snapshot; não modificar nem remover qualquer ID das 175 cartas existentes. Reutilizar pools/arte apenas quando a identidade da pessoa estiver confirmada. Para dados não pesquisados, usar valores neutros válidos (pool vazio/sem arte) e registrar como pendência, sem inferir heróis de assinatura.
3. Fazer cada lineup-bot da Carreira que já usa um desses times referenciar os cinco IDs do snapshot escolhido. A referência do roster não altera a chave de calibração salva; nenhuma seed/calibração de poder ou taxa de vitória será executada neste lote.
4. Manter regiões atuais, salvo atribuição inequívoca já aprovada e suportada. Não converter Europa unificada em WEU/EEU; não inferir trilha a partir de convite direto.
5. Manter explícitos os limites de posição individual de Na’Vi TI1 e de associação do roster tardio de Rebeldes. A posição de Na’Vi não será usada para novo card/lineup até validação.

## Critérios de aceitação

- Cada snapshot usado por bot referencia cinco IDs distintos e as posições 1–5 sem repetição.
- Cada ID usado existe no catálogo e pertence ao time previsto; cartas e IDs existentes permanecem intactos.
- Variantes de snapshot não são misturadas em um mesmo lineup.
- A carga do catálogo e a construção dos lineups aprovados permanecem compatíveis sem executar calibração.
- O manifesto registra fonte e lacunas e não apresenta o recorte como inventário anual completo.

## Fora do lote

Pro Net, novas etapas/circuitos e trilhas regionais; migração de progresso/recompensas; mudança de raridade, assinatura ou poder para balancear; fotos/logos novos; pesquisa adicional de todos os torneios; calibração; publicação/commit.

## Plano de voo

- S-002: validar aliases/posições e materializar snapshots/IDs novos.
- S-003: ligar os bots de carreira existentes a snapshots explícitos, sem mudar parâmetros de poder.
- S-004: validar integridade do JSON/catálogo/lineups e registrar evidência/limites.

## Aprovação

B-002 aprovado pelo usuário em 2026-12-04, após revisar a auditoria e selecionar a recomendação “novas cartas por evento”. Conteúdo desta proposta permanece DRAFT e não é promovido a CANON.
