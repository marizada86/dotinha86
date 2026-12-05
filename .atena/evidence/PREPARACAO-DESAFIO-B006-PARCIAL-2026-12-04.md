# PREPARAÇÃO DO DESAFIO · B-006 · validação concluída · 04/12/2026

Referência: [SPEC-DOTA86-055 revisão 2](../specs/SPEC-DOTA86-055/revisao-2.md). A execução foi autorizada neste chat como desvio DEV-001, com retorno ao plano PLAN-DOTA86-058 em S-002. O estado do plano da conversa SPEC-DOTA86-055 não foi alterado.

## Ambiente e isolamento

- API, banco e site locais já estavam ativos; nenhum serviço foi iniciado, recriado ou limpo.
- A aba local que já estava aberta mostrava a conta `playtester_demo`; ela não foi usada para ações.
- A automação rodou no navegador de teste com a nova conta de desenvolvimento `b006_review_1440`.
- Relatórios brutos: [`checks.md`](B006-2026-12-04-ui/checks.md) e [`checks.json`](B006-2026-12-04-ui/checks.json).

## Resultado automatizado

- As cinco telas medidas — entrada, início, decks, Carreira e Ranked — não apresentaram transbordo horizontal a 1440 px.
- O pacote inicial abriu cinco baús e fechou o painel.
- A abertura de baú terminou com o conteúdo pronto.
- O fluxo de preencher e salvar deck confirmou “Deck salvo” e a conquista de primeiro deck.
- O replay da primeira etapa abriu a rota de combate e ofereceu a opção de pular.
- O passo automatizado de modo desmontar expirou ao procurar o botão esperado; esse ponto precisa de reteste dirigido.
- Foram registrados seis erros de console com resposta HTTP 401 durante a sessão automatizada. O relatório não atribui a origem nem determina se afetam os cenários do B-006.

## Validação concluída

- A conta `b006integrated_360` abriu o deck `Meu deck` no editor e o reabriu na modal de Carreira com o mesmo ID 124; previsão visível. Ver [`reopen-check.json`](B006-2026-12-04-ui/reopen-check.json).
- Em viewport 360×800, a preparação de Carreira iniciou uma partida casual de teste (HTTP 200, match 279). A previsão de Iron Branch e Tango na loja inicial e Heart of Tarrasque no Late coincidiu com os eventos do jogador. A compra não prevista no Mid também foi registrada corretamente. Ver [`career-flow.json`](B006-2026-12-04-ui/career-flow.json).
- Em viewport 1440×900, a partida casual Ranked (HTTP 200, match 278) confirmou Eye of Skadi na loja Late, como previsto. Ver [`ranked-flow.json`](B006-2026-12-04-ui/ranked-flow.json).
- Quatro testes existentes do motor passaram: ouro inicial, previsão por lojas e ordem, item quebrado e ID repetido (`tests/test_engine.py`, `4 passed`). Quatro testes Django existentes de `DeckDraftPreviewTests` passaram, incluindo validação de cartas duplicadas (`4 tests`, `OK`).
- As verificações de overflow em 360 px e 1440 px não encontraram transbordo. A medição de Carreira a 360 px registrou alturas 368/152/234 px para as três fases; essa diferença confirma o problema visual encaminhado para B-007.
- O usuário avaliou três estados da modal por capturas e pediu miniaturas dos heróis adversários, cor para Power Deck e dimensões estáveis. Essas capturas contam como feedback visual humano, sem inferir avaliação de diversão ou dificuldade.
- A automação também registrou respostas 401 antes do login de desenvolvimento; depois do login, os endpoints usados responderam 200. O passo de desmontar expirou em outro fluxo, fora dos critérios de B-006.

**Resultado:** critérios técnicos e de playtest visual de B-006 concluídos. Não houve alteração do estado da conversa proprietária de SPEC-055.

## Feedback visual recebido do jogador

Três capturas enviadas pelo usuário durante o playtest mostram a modal de preparação em estados diferentes. O usuário apontou que os heróis adversários precisam aparecer melhor com miniaturas, que o PD (Power Deck) precisa de cor e que os campos/painéis mudando de tamanho deixam a tela estranha. A leitura do código confirma que a formação de Carreira é passada como nomes em texto e que as três colunas usam `align-items: start`, fazendo a altura acompanhar o conteúdo de cada fase. Esses achados não alteram a autorização atual nem promovem uma nova decisão canônica; a proposta de correção está em DRAFT, aguardando escolha e checkpoint.

**Retorno planejado:** registrar o desvio DEV-001 como concluído e preparar B-007, aprovado pelo usuário após a recomendação de ordem: concluir B-006, corrigir a apresentação visual e retornar ao checkpoint B-002 de PLAN-DOTA86-058.
