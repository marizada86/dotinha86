---
id: SPEC-DOTA86-061
title: "Arte fan-made fiel para cartas de jogadores, itens e personagens"
status: draft
origin: planned
implementation_preceded_spec: false
created: 2026-12-05
canonical_refs:
  - VISUAL-DOTA86-001
  - PLAN-DOTA86-015
  - PLAN-DOTA86-018
---

# Arte fã-made fiel para cartas de jogadores, itens e personagens

## Objetivo

Preparar prompts e imagens candidatas de arte fã-made fiéis às identidades visuais dos jogadores, itens e personagens representados nas cartas do Dota86. Começar pelos jogadores dos times Tier 1, definidos e aprovados em lote inicial.

## Contexto e evidência

- A bíblia visual CANON `VISUAL-DOTA86-001` está na revisão r13.
- `PLAN-DOTA86-015` define fotos originais de pro-players somente durante testes e imagens de time sob a chave de arte oficial.
- `PLAN-DOTA86-018` define prompts de arte própria, estilo v1 e restrições contra figuras de jogadores/personagens e referências nominais a jogos, heróis e marcas.
- O catálogo atual classifica equipes com níveis como `ti` e `regional`; não fornece uma lista explícita chamada Tier 1. Elencos e fontes existentes precisam de revisão na execução de B-001.
- O usuário definiu a intenção de produzir versões fã-made fiéis e começar pelos times Tier 1. Isso orienta esta proposta DRAFT e não promove revisão CANON.

## Escopo

- Definir, com fontes e data, quais equipes atendem ao critério Tier 1 e quais jogadores/edições entram no primeiro lote.
- Propor uma revisão DRAFT do contrato visual para prompts de retratos fiéis de jogadores e ilustrações fiéis de itens e personagens.
- Preparar uma arquitetura de prompts versionada, exemplos piloto e registros de referência/proveniência.
- Gerar e revisar candidatos apenas após os checkpoints por lote e os gates independentes descritos no plano.
- Guardar brutos em `art/raw/<ID>/` fora do Git e registrar selecionadas em `art/prompts/<ID>.md`; integração no jogo fica fora deste escopo.

## Fora do escopo

- Alterar ou promover a bíblia visual CANON sem aprovação explícita da revisão concreta.
- Substituir, remover ou desativar arte oficial já usada nas cartas.
- Gerar logos de equipes, copiar molduras/interface oficiais ou colocar texto/logos dentro da imagem gerada.
- Integrar imagens ao front-end, mudar o catálogo/seed, instalar dependências, escolher ou pagar um gerador, publicar, fazer commit ou compartilhar arquivos externamente.
- Tratar a expressão “fã-made” como autorização de terceiros ou garantia de uso/distribuição.

## Decisões

| Decisão | Escolha | Evidência / razão | Estado |
|---|---|---|---|
| Direção | Versões fã-made fiéis a jogadores, itens e personagens | Instrução do usuário nesta conversa | DRAFT; revisão CANON requer aprovação explícita |
| Ordem | Jogadores de equipes Tier 1 primeiro; depois itens e personagens | Instrução do usuário | Decidido; lista Tier 1 depende de B-001 |
| Identidade de equipes | Usar equipes para agrupar os jogadores; logos de equipe não serão gerados neste escopo | Limitar a mudança ao pedido de retratos/arte das cartas | Proposta a confirmar no checkpoint B-001 |
| Estilo | Criar versão nova, preservando `_estilo.md` v1 como histórico | PLAN-DOTA86-018 exige versionamento ao mudar estilo | Recomendação |
| Referências externas | Não enviar imagens a provedores até selecionar o gerador e aprovar explicitamente o envio | Gate de contexto remoto e dependências/permissões do projeto | Obrigatório |

## Lacunas

### BLOCKING

- Para iniciar B-001, falta autorização específica desse lote. Nenhuma pesquisa ou curadoria Tier 1 foi feita ainda.
- Para qualquer geração de retratos/figuras, falta aprovação explícita de uma revisão visual que resolva o conflito com as restrições CANON atuais, além de validação da origem e uso das referências. B-003 e lotes posteriores não podem começar sem esses gates.

### RESOLVABLE

- Critério e lista de equipes Tier 1: produzir proposta baseada em fontes datadas; a seleção final será confirmada pelo usuário antes do lote de prompts.
- Forma exata e sintaxe do prompt dependerão do gerador escolhido; os prompts podem permanecer neutros até então.
- Tamanho final e enquadramento serão derivados do slot de arte das cartas já existente durante o piloto, sem mudar o layout.

### DEFERRED

- Integração no site e substituição de qualquer arte ativa.
- Qualquer liberação pública/comercial das imagens, pendente de revisão própria de direitos e condições do gerador.

## Critérios de aceite

- [ ] A seleção Tier 1 e os elencos do primeiro lote têm fonte, data e aprovação do usuário.
- [ ] Cada prompt liga uma carta a referências e atributos visuais específicos, identifica a revisão de estilo e evita texto, marcas ou reprodução direta de imagem oficial.
- [ ] Imagens candidatas são conferidas em miniatura e no recorte real da carta; fidelidade/semelhança recebe avaliação humana explícita.
- [ ] Cada geração registra gerador/modelo, data, prompt, revisão, referências, caminhos brutos e decisão de seleção/rejeição.
- [ ] Nenhuma imagem é enviada a serviço externo, integrada ao site ou promovida a CANON sem autorização própria.

## Impacto

### Arquivos/sistemas esperados

- DRAFT: `.atena/specs/SPEC-DOTA86-061/`.
- DRAFT de proposta visual: `.atena/vault/drafts/`.
- Após aprovação de cada lote: `art/prompts/` e `art/raw/`.
- Sem alterações previstas em código, seed, interface, `web/public/art/own/` ou registros CANON nesta spec.

### Impacto canônico

Conflito a resolver com sucessora/revisão aprovada de `VISUAL-DOTA86-001` e alinhamento de `PLAN-DOTA86-015`/`PLAN-DOTA86-018`. Esta spec não altera esses registros.

## Riscos

- Referências de pessoa real podem não autorizar o uso pretendido; guardar a fonte e não presumir permissão de distribuição.
- Referências de personagens e itens podem induzir reprodução próxima da arte oficial; comparar os candidatos com as fontes e rejeitar cópia literal.
- Elencos e classificação Tier 1 podem mudar; congelar cada lote por equipe, edição e data.
- Provedores de geração podem reter ou usar imagens de referência; não fazer upload sem aprovação específica e verificação dos termos aplicáveis.

## Reconciliação post-hoc

Não aplicável; implementação não precedeu esta spec.
