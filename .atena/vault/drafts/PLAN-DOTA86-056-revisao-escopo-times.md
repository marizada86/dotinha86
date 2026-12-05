---
id: PLAN-DOTA86-056-R2-PROPOSTA
parent_plan: PLAN-DOTA86-056
revision: 2
status: draft
origin: scope-change-proposal
---

# Proposta de revisão — coleta focada nos times da tabela

## Decisão solicitada

Substituir o escopo de pesquisa do B-001, antes de executá-lo, por um levantamento centrado nos times das 35 cartas já presentes em `data/seed/teams.json` e incluídas na tabela regional recomendada. Esta proposta não altera o plano vigente nem autoriza edição de catálogo.

## Recomendação

Coletar os dados antes de aplicar etiquetas. Usar fontes de competição/organizadores e páginas de brackets para registrar, por carta/time, eventos de 2026 em que participou, nome exibido/alias, escalação do evento e posições documentadas. Para cartas históricas de TI, coletar a escalação da edição indicada no próprio registro. Separar “trilha recomendada” de `Team.region`; quando WEU/EEU não forem verificáveis na competição, registrar região como pendente em vez de inferir.

## Escopo proposto para o checkpoint revisado

- Pesquisar somente as equipes que já constam na tabela de recomendação, sem descobrir/popular times adicionais do universo de eventos.
- Associar aliases de 2026 às cartas existentes apenas com evidência de roster/competição.
- Para cartas `Atual 2026`, levantar participações e snapshots de roster em competições de 2026 identificadas para esses times. Para as cartas históricas de TI, levantar o roster da edição indicada.
- Registrar jogador, posição/função no snapshot, time/alias, competição, data e URLs de evidência. Marcar claramente informações sem fonte como pendentes; não fabricar escalação nem posição.
- Produzir tabela revisável de atribuição regional e lista de cartas de jogador que faltam, sem escrever em `teams.json`, `pros.json`, bots, progressão ou carreira.
- Não calibrar bots.

## Impactos e limites

- Reduz substancialmente a cobertura do inventário original: não incluirá participantes de 2026 fora das equipes já cadastradas, em especial times de qualificatórias abertas, Tier 3/4 e novas equipes.
- O resultado deixa de sustentar a alegação de população integral de todos os eventos competitivos de 2026. Essa cobertura ficaria adiada ou removida mediante aprovação explícita.
- Regiões como WEU/EEU podem continuar pendentes onde a competição de 2026 registra somente uma qualificatória “Europa” unificada ou onde uma equipe recebeu convite direto.
- Aplicar as etiquetas ao seed será uma etapa separada, depois de revisar os dados e confirmar a compatibilidade dos valores com o modelo atual.
- A aprovação deste escopo não promove o documento a CANON nem autoriza implementação da carreira, edição de seeds ou calibração.

## Aceitação da coleta

1. Cada uma das 35 cartas da tabela tem linha no manifesto, inclusive quando a conclusão é “sem participação/roster verificável”.
2. Cada evento/roster incluído tem pelo menos uma fonte rastreável; alias não é unido sem confirmação.
3. Jogadores e posições ficam vinculados a um snapshot/evento/edição.
4. Regiões sem evidência bastante ficam como pendentes e as fontes sustentam a recomendação regional apresentada.
5. Nenhuma carta ou seed é alterada durante a pesquisa.

## Próximo checkpoint proposto

Após aprovação explícita desta revisão, substituir o escopo do B-001 pelo recorte acima, registrar o novo escopo/modo `per-batch` no estado da conversa e executar apenas a coleta. A aplicação de etiquetas será submetida como checkpoint separado, aproveitando a aprovação já dada para as recomendações, mas sem assumir que isso autoriza a escrita no catálogo.
