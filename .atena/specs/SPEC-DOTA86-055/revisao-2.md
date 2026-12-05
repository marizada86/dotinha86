# PLAN-DOTA86-055 · Revisão 2 da preparação do desafio

**r2 aprovada por lote.** Revisão do [plano r1](plan.md), cuja implementação e verificação parcial estão registradas na [evidência anterior](../../evidence/PREPARACAO-DESAFIO-r1.md). O pedido muda o formato da preparação e a regra de montagem por fase. A revisão segue a [bíblia visual r13](../../vault/canon/VISUAL-DOTA86-001-biblia-visual.md) e as duas capturas enviadas neste chat em 04/12/2026. Consultas sequenciais a Miyazaki (regras e teste de jogo), Indiano (modal e contratos) e Prometeus (encaixe da arte existente).

## Diagnóstico e proposta

- A captura mostra ícones de itens invadindo textos e linhas vizinhas. No código, `Challenge.jsx` usa `CardArt` fora de `.card` ou `.thumb`, enquanto o recorte e o dimensionamento da imagem em `styles.css` dependem desses seletores. Corrigir com uma miniatura reutilizável de tamanho fixo, recorte e fallback, usando a arte já cadastrada. Conferir ícones, divisórias, alinhamento de nomes, preços e botões e alvos de toque.
- Abrir a preparação em uma modal sobre Início, Carreira ou Ranked, preservando etapa, adversário, seleção e rolagem ao sair. Usar o padrão de diálogo do projeto com conteúdo rolável e ações de fechar, salvar e iniciar acessíveis. Testar foco inicial e retorno ao botão **Desafiar**, teclado, Escape, confirmação de descarte, seletor de cartas e Guia. Em celular, o diálogo pode ocupar quase toda a tela. **Iniciar partida** mantém a confirmação e fecha a modal quando a batalha começa. Falha de salvamento ou de batalha mantém a preparação aberta.
- Em **Build por herói**, mostrar retrato, nome e posição nas cinco opções. Dar destaque ao herói selecionado e exibir sua imagem junto da build. Reusar o resolvedor de arte e o fallback atuais, com recorte local na miniatura de heróis e de itens.

## Escolha de itens por fase

| Fase | Recomendação |
| --- | --- |
| Início | **+ Item inicial** abre as cartas da coleção elegíveis para a loja inicial. Mostrar orçamento inicial de 600 de ouro. |
| Meio | **+ Item de mid game** abre as cartas elegíveis na loja do fim do Early. Usar o conjunto que já pode ser comprado nessa loja e liberar **Drum of Endurance** e **Vanguard** como primeiros itens completos elegíveis no Mid. |
| Fim | **+ Item de late game** abre o conjunto de itens completos da loja do Late. **Kaya and Sange** segue elegível a partir do Late. |

Cada fase tem sua fila e ordem de prioridade. O jogador pode atrasar um item compatível em vez de forçar sua compra cedo. Mostrar o destino escolhido mesmo quando a estimativa indica atraso ou falta de ouro. Na abertura do Mid, priorizar a fila definida para o Mid e usar o ouro restante para a fila inicial ainda pendente. Preservar as janelas de compra, preços e limite total de cartas por posição. Recomenda-se manter até seis cartas somadas entre Início e Meio e até seis no Fim. Nas builds antigas, a fila do Mid começa vazia e as compras seguem a sequência anterior até haver uma edição explícita. Se o item estiver quebrado, aplicar a regra existente de disponibilidade e exibir seu estado.

## Lotes propostos

| Lote | Entrega e critério de aceite |
| --- | --- |
| B-004 | Migrar a preparação para a modal em todos os pontos de entrada. Corrigir a sobreposição mostrada nos prints e inserir os retratos. Conferir fechamento, foco, descarte, Guia, sequência de diálogos e ausência de transbordo em 360 px e desktop. |
| B-005 | Persistir e validar as três filas, com seletores por fase e uma regra de elegibilidade compartilhada pela prévia e pelos dois motores. Atualizar Decks e caminhos que leem, copiam ou salvam builds para preservar a fila nova, incluindo defesa congelada, cálculo de força e desgaste. Verificar compatibilidade com decks, defesas e replays antigos. |
| B-006 | Validar o caminho completo com API local e navegador. Salvar e reabrir o deck pelo editor e pela modal, iniciar na Carreira e na Ranked, comparar fases previstas com os eventos de compra e testar ouro insuficiente, quebra e carta duplicada. Registrar evidência e conduzir o playtest. |

**Playtest da revisão.** Em desktop e celular, abrir o desafio, trocar entre heróis, montar uma build com uma compra prevista em cada fase, fechar e reabrir a modal, salvar e jogar. Conferir se é fácil localizar a fase e entender quando a compra pode atrasar. Usar deck antigo para comparar o primeiro uso e um deck editado para conferir a fila nova. Para recuperação, manter leitura compatível dos formatos anteriores e validar que a interface antiga preserva a fila ao salvar antes de liberar a escrita do novo campo.

**Checkpoint** · B-004 aprovado com a mensagem “aprovado” após a recomendação de aprovar por lote e começar por B-004. B-005 aprovado com “autorizado”. B-006 aguarda liberação e inclui a validação interativa pendente.

**Progresso** · B-004 implementado. Compilação, checks web e renderização inicial conferidos. Conferência interativa com a API e inspeção visual em 360 px e desktop pendentes. [Evidência B-004](../../evidence/PREPARACAO-DESAFIO-B004.md).

**Progresso** · B-005 implementado. A fila do Mid é armazenada em `Deck.slots`, que já é JSON. Retratos com itens na nova fila usam a versão 3, e retratos das versões 1 e 2 seguem legíveis. [Evidência B-005](../../evidence/PREPARACAO-DESAFIO-B005.md).
