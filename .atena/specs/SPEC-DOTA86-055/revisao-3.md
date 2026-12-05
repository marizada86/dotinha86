---
id: SPEC-DOTA86-055
revision: 3
status: APPROVED · B-007 approved by user on 2026-12-04
implementation_status: implemented · checks passed on 2026-12-04
origin: new user feedback after revision 2
implementation_preceded_spec: false
approval_mode: per-batch
checkpoint: B-007
---

# Preparação do desafio · revisão 3

## Contexto e escopo

As três capturas do usuário mostram a modal de preparação com formações adversárias pouco legíveis, valor de Power Deck sem cor e painéis de Início, Mid e Late com alturas diferentes. A medição reproduzível de B-006 confirmou 368/152/234 px em 360×800.

B-007 altera somente a apresentação dos heróis adversários, do Power Deck e das três fases da preparação em Carreira e Ranked. Reutiliza catálogo, arte, tokens e componentes existentes. Não altera regras, custos, elegibilidade, previsão, dados persistidos, economia, ranking ou dependências.

## Aceitação

1. Carreira e Ranked mostram até cinco miniaturas identificáveis, com nome e posição, para os heróis adversários. Sem arte oficial, `CardArt` continua usando o fallback local; nomes permanecem em texto.
2. O Power Deck do jogador recebe a cor `--luz`; o valor de poder do oponente, quando disponível, recebe `--sombra`. Rótulos continuam visíveis e cores respeitam contraste e significado da bíblia visual.
3. No desktop, as fases compartilham a mesma altura no estado atual e a modal conserva a área de rolagem e o rodapé de ações. Conteúdo maior continua acessível por rolagem. Em telas estreitas, fases empilham sem corte horizontal e conservam seus controles.
4. Salvar, iniciar, filas, preços, previsão, acessibilidade por teclado e fallback de imagem não regridem.

## Impactos, lacunas e limites

- Caminhos limitados: `web/src/pages/Challenge.jsx`, `web/src/challenge.css`, `web/src/pages/Pve.jsx`, `web/src/pages/PvpPage.jsx` e `api/game/services.py`.
- Carreira fornece nomes de heróis; a resposta receberá `hero_ids` em paralelo, sem remover o campo atual. Ranked já fornece IDs.
- **RESOLVABLE:** conferir no navegador 1440×900, 768×900 e 360×800 e medir alinhamento/overflow após a mudança.
- **DEFERRED:** mudanças de layout fora da modal, outras telas de PD, geração/instalação de arte e revisão de propriedade intelectual.
- Sem lacunas BLOCKING para esta correção de UI.

## Plano de voo e checks

1. Acrescentar IDs dos heróis da Carreira ao payload existente, preservando nomes e consumidores atuais.
2. Reusar `CardArt` para miniaturas no cabeçalho da modal de Carreira e Ranked, com texto de posição/nome.
3. Aplicar cores de lado ao Power Deck e aos valores de poder do adversário.
4. Igualar a altura das fases em desktop e fixar a área rolável da modal, preservando empilhamento móvel.
5. Verificar compilação/checks web existentes, fluxos de Carreira e Ranked, fallback, estados vazios/curtos/cheios, teclado e viewports 1440, 768 e 360 px. Capturar evidência visual e registrar diferenças.

## Aprovação e recuperação

Modo `per-batch`; B-007 está aprovado pelo usuário: “de acordo com suas recomendações”, após a recomendação de concluir B-006, executar este lote e então retornar a B-002. Nenhuma nova autorização é necessária para este escopo.

Se a aceitação falhar, limitar a recuperação às linhas introduzidas neste lote e preservar as alterações concorrentes dos arquivos compartilhados; registrar a causa e a evidência antes de tentar de novo.

## Evidência e reconciliação

- Origem: três capturas fornecidas pelo usuário em 2026-12-04 e evidência B-006 em `../../evidence/PREPARACAO-DESAFIO-B006-PARCIAL-2026-12-04.md`.
- Proposta detalhada permanece DRAFT em `../../vault/drafts/DRAFT-DEV-002-PREPARACAO-DESAFIO-B007.md`; a aprovação do escopo não promove a bíblia visual nem esse conteúdo a CANON.
- Implementação e checks registrados em `../../evidence/PREPARACAO-DESAFIO-B007-2026-12-04.md`. Critérios de miniaturas, cor, altura, overflow e foco por teclado passaram; teste explícito de fallback de imagem ficou fora do navegador, embora o resolvedor `CardArt` existente continue sendo usado.
- O estado de plano e o checkpoint da conversa proprietária de SPEC-055 foram preservados.
