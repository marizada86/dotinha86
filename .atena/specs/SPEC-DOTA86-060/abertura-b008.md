# B-008 · Abertura de baús e pacotes

- A animação padrão de cada baú dura cinco segundos e apresenta todos os versos do baú. O pacote mantém a animação de rasgar o envelope.
- Clique, toque, Enter ou Espaço revela a carta acionada. Os versos Raros, Épicos e Lendários têm brilho na cor da raridade e uma tremida breve.
- A fila avança quando todas as cartas do baú atual forem reveladas. O resumo final reúne as cartas da fila.
- Pular salta a animação. Abrir todos e Girar todas mostram juntos os versos das cartas da fila. No modo de movimento reduzido, os versos aparecem sem animação. A revelação de cada carta continua individual nesses fluxos.
- O servidor entrega as cartas na compra. O botão Fechar e Escape encerram a apresentação e as cartas continuam na Coleção.

## Verificação

- Passaram o teste da fila de abertura, os checks do Guia e do Manual e o build web. A renderização inicial do componente foi conferida com a animação normal, com movimento reduzido e com a fila aberta de uma vez.
- Passaram 32 testes de compra em lote, Roleta e avulsas em SQLite.
- O usuário aprovou a entrega local. O roteiro de ensaio em navegador orienta abrir dois baús, conferir os cinco segundos por baú, virar cartas com clique e teclado, testar movimento reduzido e confirmar na Coleção que fechar a janela preserva as cartas. O aceite registra o retorno do usuário. A publicação segue pendente.
