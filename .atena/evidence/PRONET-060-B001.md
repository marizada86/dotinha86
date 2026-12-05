# Pro Net · PLAN-DOTA86-060 r2 · B-001

Autorização registrada nesta conversa em 05/12/2026. Implementação local com verificação técnica e playtest humano pendente.

## Entrega

- Início e Carreira oferecem a primeira partida antes da abertura dos baús e do salvamento de um deck. A preparação sorteia cinco pares editáveis, aproveita as cartas próprias e usa cartas Comuns emprestadas para cobrir lacunas.
- O empréstimo existe só na requisição do Pro Net. O servidor valida os IDs, a etapa, as cinco posições e a posse das cartas reais. As cartas temporárias não entram na coleção, em decks salvos, na Ranked ou no mercado. Somente pros próprios recebem XP.
- Os 40 desafios mantêm os cursores e agora ensinam formação misturada, aptidão de heróis, posições dos pros e itens nas lojas Inicial, Mid e Late. Os três primeiros bots usam pros e heróis deslocados sempre que o sorteio oferece uma opção válida.
- Na primeira vitória contra o último adversário, se a conta ainda não tem deck, o serviço reaproveita as cartas próprias, usa as escolhas da formação para preencher lacunas e salva o primeiro deck com itens iniciais. As concessões têm registro no Ledger e usam a transação do primeiro clear.
- A conquista de primeiro deck continua disponível. O gate de desbloqueio da Ranked foi preservado. O Manual e o Guia explicam a nova entrada no Pro Net.

## Verificação

- Django em SQLite isolado: 34 testes passaram após a alteração final, incluindo Carreira, PvE, PvP, Guia e prévia de deck. Os cenários novos testam conta zerada, edição, partida real no motor, bloqueio de cartas temporárias em deck salvo e Amador, XP de carta própria, formatura única e gate da Ranked.
- Validador do manifesto: 67 bots válidos, dos quais 40 do Pro Net. Vite compilou. Check do Guia e do Manual passou. A fixture do Manual foi regenerada porque ainda não incluía os marcadores de Pro Net e trilhas já produzidos pelo motor.
- Amostra com seed 86, 60 formações comuns sorteadas sem itens contra os três primeiros bots: 40 vitórias. A razão média entre o poder do jogador e do oponente foi 1,08. É uma estimativa inicial para a entrada, sem aceite de dificuldade da campanha inteira.
- Suíte geral do motor: 211 testes passaram, oito falharam e dois subtestes passaram. Repeti os oito com o gerador de bots do Pro Net substituído em memória por uma função que falharia se chamada. Todos reproduziram as mesmas falhas de piso do baú inicial, contagem e escalações do catálogo, progressão da escada legada, recompensas de conjuntos e fixture de replay.
- O navegador local não concluiu a execução automatizada no ambiente atual. A entrega foi verificada pelo build e pela API. Nenhuma publicação foi feita.

## Playtest pendente

Com uma conta nova na build local, entrar em Início e clicar em **Jogar Pro Net** antes de abrir os baús. Trocar uma carta na preparação, iniciar a partida e observar se o empréstimo, a troca de posição e o resultado ficam claros. Repetir pela página Carreira. Ao testar os blocos seguintes, observar quando a composição aleatória deixa de funcionar e se o jogo explica a próxima melhoria. A dificuldade percebida e o ritmo ainda precisam de avaliação humana.
