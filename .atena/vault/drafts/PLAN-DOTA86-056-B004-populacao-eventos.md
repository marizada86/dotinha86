---
id: PLAN-DOTA86-056-B004-DRAFT
parent_plan: PLAN-DOTA86-056
revision: 1
status: DRAFT
origin: scope-change-proposal
superseded_by: PLAN-DOTA86-059 r1 (proposta pendente; a autorização anterior não inclui reset global)
---

# Proposta B-004 — completar a população de eventos e rosters

## Estado e autorização

B-003 foi concluído. B-002 adicionou 37 snapshots e 180 cartas event-scoped, mas explicitamente excluiu ampliar a pesquisa a todo o calendário de 2026. Em 2026-12-04, o usuário autorizou por plano a conclusão de B-004a e B-004b, dentro dos limites abaixo. A autorização não inclui reset de contas, calibração, alteração de seeds/poder, economia ou balanceamento.

**Aprovação registrada:** `per-plan`, aprovada pelo usuário em 2026-12-04 para B-004a (inventário) e B-004b (povoamento). Evidência: “todo o resto aprovado por plano, agiliza”. B-004b permanece sequencialmente dependente da conclusão/revisão do manifesto de B-004a; não exige nova aprovação. Este arquivo continua DRAFT.

## Escopo recomendado

Completar a cobertura de 2026 dos times selecionados para a carreira. O catálogo contém **26 cartas “Atual 2026”** e **9 cartas históricas de campeões de edições anteriores**. O inventário marca as nove históricas como `not_applicable_2026` para participações de clube; seus snapshots da edição indicada permanecem preservados. A cobertura de eventos atuais se aplica às 26 cartas “Atual 2026”.

1. Inventariar cada competição verificável de 2026 em que um desses 26 times atuais participou, incluindo eventos Tier 1–4 e qualificatórias abertas/fechadas quando houver fonte e roster persistente.
2. Associar cada participação a evento, edição, datas, trilha regional quando sustentada, estado da fonte e roster de cinco jogadores. Não inferir trilha, posição ou identidade por apelido.
3. Preparar snapshots event-scoped e cartas para os jogadores dos 26 times atuais em cada roster elegível, preservando os 175 IDs anteriores e os 180 IDs event-scoped já adicionados.
4. Manter entradas não verificáveis como lacunas explícitas. Excluir showmatches/exibições sem competição verificável.

Este recorte não adiciona equipes além das 35 cartas selecionadas e não cobre os elencos de adversários fora do conjunto selecionado. Isso preserva a decisão anterior de focar a tabela recomendada; o levantamento preliminar de 2026 estima ao menos 91 eventos tierados antes de deduplicação e qualifiers. Usar corte de inventário em **2026-12-04** e manter eventos de dezembro como `in_progress` ou `scheduled` quando aplicável; não tratar roster ainda não publicado como confirmado.

## Recomendação de lotes

- **B-004a — inventário e fontes (somente leitura):** conferir eventos e participações dos 35 times, estimar volume real, mapear fontes primárias/brackets e listar rosters incompletos. Entrega: manifesto DRAFT revisável e relatório de lacunas; nenhum seed/cartão é alterado.
- **B-004b — povoamento:** depois de concluir e revisar internamente o manifesto de B-004a, gerar snapshots e cartas event-scoped para rosters elegíveis, validar compatibilidade e atualizar evidências, sob a aprovação por plano já registrada.

## Critérios de aceitação de B-004a

- Cada uma das 35 cartas de time tem uma linha de cobertura e fontes registradas; as 9 cartas históricas são explicitamente marcadas como não aplicáveis à participação de clube em 2026.
- Cada evento confirmado tem ID/edição, tier/formato, datas, estado, URL e atribuição regional sustentada ou pendente.
- Participações e rosters são separados por evento; mudanças de elenco não são colapsadas.
- Cobertura desconhecida, páginas sem roster e aliases ambíguos são contados como lacunas, não apresentados como completos.
- O manifesto permanece DRAFT e nenhum seed, carta, cursor, migration ou conta é alterado.

## Impactos, riscos e recuperação

- O volume pode ser grande: o inventário preliminar encontrou 91 linhas de eventos Tier 1–4 e não contou qualificatórias. A quantidade final de participações/cartas permanece desconhecida até B-004a.
- Alguns eventos podem não preservar registros verificáveis de qualificatórias abertas ou stacks substituídos. Esses casos podem impedir cobertura 100% factual, devendo ficar visíveis para decisão.
- B-004a é reversível e somente leitura. Em B-004b, preservar IDs existentes, adicionar IDs event-scoped e revisar o diff antes de aplicar; não resetar contas neste lote.
- Calibração, alteração de poder/seeds, taxas econômicas e balanceamento ficam fora de B-004.

## Checks e evidência

- B-004a: deduplicação de eventos, consistência de IDs/URLs, contagem por time/trilha/tier, status de verificação e auditoria de lacunas.
- B-004b: unicidade de IDs; snapshots completos ou marcados como lacuna; referências de cartas válidas; comparação para provar que IDs anteriores não mudaram; validador do manifesto/catálogo e testes de carregamento.
- Registrar evidência em `.atena/evidence/CARREIRA-B004-INVENTARIO.md` e, após aprovação separada, `.atena/evidence/CARREIRA-B004-POPULACAO.md`.

## Checkpoint solicitado

Autorização executável registrada: concluir B-004a e B-004b em sequência, cobrindo eventos/participações/rosters dos 26 times “Atual 2026” entre as 35 cartas recomendadas, Tier 1–4 e qualifiers verificáveis, com povoamento elegível conforme manifesto e preservação dos IDs existentes. Reset de contas e calibração permanecem fora deste plano e exigem escopo/aprovação próprios.
