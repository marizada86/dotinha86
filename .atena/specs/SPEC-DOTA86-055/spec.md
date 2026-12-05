# SPEC-DOTA86-055 · Preparação do desafio

Estado **r1 aprovada para implementação por plano**. Integração por Atena. Consulta sequencial a Miyazaki (build e playtest) e Indiano (editor, API e integração).

## Objetivo e fluxo

Em Início, Carreira e Ranked, **Desafiar** abre uma tela de preparação para a etapa ou o oponente selecionado. Só **Iniciar partida** envia a requisição de combate. O atalho do Início aponta para a próxima etapa elegível; nas ações do resultado, próxima etapa e revanche voltam à preparação. As travas de acesso e a distinção entre etapa e oponente continuam sob validação do servidor.

No topo, mostrar o adversário, o contexto da partida e um seletor de decks salvos. Reaproveitar o deck já selecionado no fluxo de origem. No centro, mostrar os cinco heróis por posição como seletor, com a build da posição ativa. Em desktop, usar três colunas; em celular, empilhar as fases e manter a ação principal acessível. Usar os componentes e a identidade aprovados na bíblia visual r13, §1 e §7. As entidades são as cartas e os adversários do catálogo atual.

| Fase na tela | Compra prevista pelo motor |
| --- | --- |
| Início (Early) | Itens comprados na loja inicial. Mostrar ouro previsto gasto e disponível. |
| Meio (Mid) | Itens iniciais adquiridos na loja do fim do Early. |
| Fim (Late) | Itens completos adquiridos na loja do Late. |

Em cada posição, mostrar nome, ícone existente, custo e prioridade de compra. Permitir adicionar, remover e reordenar os itens da coleção por toque e teclado. O atalho **Editar time e tática** dá acesso à composição completa, incluindo carta de time, heróis e pro-players. Confirmação de descarte protege o rascunho ao voltar ou trocar de deck. Alterações são aplicadas ao deck selecionado com **Salvar alterações**. Com edição pendente, **Iniciar partida** pede para salvar ou descartar. Deck salvo sem edição segue direto na confirmação. Se o salvamento falhar, manter rascunho e impedir combate com dados diferentes dos exibidos. Se só o combate falhar após um salvamento confirmado, preservar o deck salvo e exibir o erro na preparação.

## Regras e fontes

- `web/src/pages/Dashboard.jsx`, `Pve.jsx` e `PvpPage.jsx` mostram os pontos de entrada atuais; Carreira e Ranked chamam o combate no clique. `Decks.jsx`, `DeckLanes.jsx`, `CardPicker.jsx` e `POST /api/decks/preview` já fornecem os componentes e a previsão.
- `engine/dota86/forecast.py` e `rules.py` são a referência para a previsão. Hoje existem duas listas ordenadas por posição (`starting`, `items`), com até seis cartas em cada uma. Mid é projeção de compra no fim do Early. A edição atua na seleção e na ordem de compra. Exibir atualização da previsão ao reordenar, alertas de item quebrado ou fora do orçamento e indicar que a compra real depende do ouro da partida.
- `api/game/services.py` valida posse, composição e itens. A preparação usa os contratos de deck existentes e reaproveita a validação final de batalha. As ações de abrir, editar e cancelar não disparam batalha, reparo, desgaste, recompensa ou atualização de ranking.
- `api/game/pvp.py` gera a lista com o deck usado na busca e recalcula o índice com o deck efetivo na batalha. Mostrar que trocar ou editar o deck pode afetar se a partida vale ranking, preservar lista e adversário ao preparar, e aproveitar a regra atual no servidor. Se o adversário sair da lista ou perder a defesa, mostrar o erro e permitir voltar à Ranked. A defesa publicada é um retrato congelado e sua atualização continua explícita na Ranked.
- A identidade visual segue [a bíblia visual aprovada r13](../../vault/canon/VISUAL-DOTA86-001-biblia-visual.md). O [registro de Decks no celular](../../evidence/DECKS-r1.md) é referência para foco, tamanho dos controles e uso a 360 px.

## Aceitação

1. A preparação abre com o alvo correto vindo do Início, da Carreira, da revanche ou da Ranked. Voltar restaura o contexto. Duplo clique ou ação repetida durante o envio não dispara duas requisições de partida.
2. A previsão por posição bate com os marcos do motor. Edições atualizam a ordem, orçamento, disponibilidade e alertas com base no rascunho atual. Usar cartas válidas da coleção. As cinco posições ficam navegáveis a 360 px e no desktop, por toque ou teclado.
3. Trocar de deck, salvar, descartar e recuperar de falhas têm efeito explícito. A batalha usa o deck confirmado. Abrir e cancelar deixam o estado da partida intacto.
4. Verificar Carreira bloqueada e desbloqueada, desgaste e reparo conforme as regras da modalidade, replay, recompensas, Ranked com bots e humanos, elegibilidade com deck alterado, modo playtester e Guia.

## Pendências

Sem lacuna bloqueante para aprovar o escopo proposto. A decisão de colocar itens manualmente em lojas separadas ou adicionar novas janelas de compra fica para uma revisão de regras se for solicitada. O modo de aprovação e os checkpoints ficam no plano.
