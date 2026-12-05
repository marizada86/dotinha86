---
status: DRAFT · escopo implementado e verificado em 2026-12-04; conteúdo ainda não promovido a CANON
request_id: DEV-002
plan: PLAN-DOTA86-055 · revisão proposta após B-006
batch: B-007
origin: feedback do usuário em 2026-12-04, acompanhado de três capturas da modal de preparação
implementation_preceded_spec: false
---

# DRAFT · DEV-002 / B-007 — legibilidade da preparação de desafio

## Pedido observado

O usuário pediu que a preparação mostre melhor os heróis do adversário com miniaturas, que o PD/Power Deck receba cor e que os campos/painéis parem de mudar de tamanho de modo visualmente estranho. As três capturas mostram a modal com diferentes quantidades de itens nas filas Início, Mid e Late.

## Escopo proposto

1. **Formação adversária:** exibir miniaturas dos heróis adversários junto de nomes e posições, tanto em Carreira quanto em Ranked. Reutilizar o catálogo e o componente de arte existente, com fallback para cartas sem imagem. Para Carreira, expor os IDs dos heróis além dos nomes que hoje chegam no payload, se a inspeção confirmar essa estrutura; sem migração de banco ou nova dependência.
2. **Power Deck:** destacar o valor do próprio deck em verde e o do adversário em vermelho, mantendo o rótulo e o valor em texto. Usar os tokens existentes da bíblia visual e preservar contraste/acessibilidade; cor não será o único sinal.
3. **Tamanho estável:** manter as três fases com larguras iguais e alinhar os painéis pela mesma altura dentro do editor; evitar que adicionar/remover itens faça a modal saltar de altura no mesmo viewport. Conteúdo longo continuará acessível por rolagem dentro da modal; em telas estreitas as fases permanecem empilhadas, sem corte horizontal.

## Aceitação proposta

- Carreira e Ranked mostram os heróis adversários em miniaturas identificáveis com nome/posição; sem imagem, um fallback não quebra a tela.
- PD próprio e adversário ficam visualmente diferenciados conforme o lado (verde/vermelho), legíveis em fundo escuro e acompanhados por rótulo textual.
- Em desktop, os três painéis de fase mantêm larguras e alinhamento iguais, e a modal não muda abruptamente de tamanho ao alterar a quantidade de itens. Em celular, os painéis empilham sem overflow e todos os controles continuam acessíveis.
- A previsão de ouro, filas, ordens, estados de item e ações existentes mantêm o comportamento atual.

## Impactos e lacunas

- Caminhos prováveis: `web/src/pages/Challenge.jsx`, `web/src/challenge.css`, `web/src/pages/Pve.jsx` e a resposta de preparação em `api/game/services.py`; Ranked já recebe IDs de herói, enquanto Carreira hoje monta `heroes` como nomes. Confirmar o contrato exato antes de implementar.
- O editor alinha hoje as colunas com `align-items: start`, causa direta das alturas diferentes quando cada fila tem conteúdo distinto. A modal usa altura máxima e rolagem interna, mas não reserva uma altura estável entre estados.
- A bíblia visual define verde para o seu lado e vermelho para o adversário; arte oficial só é exibida segundo a chave local de arte e o fallback existente.
- Sem dependências novas, alteração de banco, publicação ou mudança de regras/economia.
- **RESOLVABLE:** escolher o mínimo de altura da modal após inspeção em desktop e celular; validar contraste real dos tokens nos fundos usados.
- **DEFERRED:** qualquer alteração na regra de Power Deck, na força do oponente ou em como o ranking usa esses valores.

## Plano de voo e validação

- Implementar somente os componentes acima, após B-006 e checkpoint B-007 aprovado por lote.
- Conferir manualmente dados de Carreira/Ranked, fallback sem arte, estados com filas vazias/curtas/cheias, modal sem salto visível, teclado e viewports 1440 px, 768 px e 360 px.
- Rodar apenas os checks já previstos no projeto para os fluxos afetados, após a aprovação do lote; registrar resultados e screenshots como evidência.
- Se o resultado diferir do pedido, restaurar os arquivos alterados por este lote e manter intactos os outros trabalhos locais em andamento.

## Evidência e reconciliação

- Evidência de origem: `.atena/evidence/PREPARACAO-DESAFIO-B006-PARCIAL-2026-12-04.md` e as três capturas fornecidas pelo usuário.
- O usuário aprovou a rota recomendada com “de acordo com suas recomendações”: concluir B-006, executar este lote B-007 e retornar ao checkpoint B-002 já aprovado de PLAN-DOTA86-058. A aprovação cobre o escopo e os checks descritos acima; permanece DRAFT e não promove a bíblia visual a CANON. A especificação e a autorização estão em `SPEC-DOTA86-055/revisao-3.md`; a implementação e verificação estão em `PREPARACAO-DESAFIO-B007-2026-12-04.md`.
