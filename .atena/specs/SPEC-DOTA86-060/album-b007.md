# B-007 · Álbum expansível e detalhe das cartas

Na aba Coleções, cada conjunto inicia recolhido e exibe o nome e o progresso. Ao expandir, aparece uma grade com uma carta por membro, incluindo as que faltam. O progresso usa as identidades únicas retornadas pela API. Itens descobertos continuam contando quando o jogador fica sem uma cópia. O resgate fica no conjunto aberto.

A grade abre o detalhe existente de jogadores, heróis, itens e times. Ela representa cada membro pela pilha de maior raridade disponível. As cartas sem cópia exibem os dados de catálogo na raridade-base. Voltar, Escape e clique no fundo fecham o detalhe. O conjunto permanece aberto e o foco retorna à carta sem pedido de rolagem.

## Verificação

- Passaram os 13 testes de coleções em SQLite. Um teste verifica que três cópias em duas raridades contam como um único membro. Duas expectativas que ainda exigiam 51 conjuntos passaram a conferir o catálogo corrente, que tem 83 conjuntos nesta versão.
- Passaram o build web e os checks de Coleção, dados das cartas, Guia e Manual.
- O ensaio em navegador fica pendente. Em desktop e celular, abrir um conjunto, rolar até uma carta, consultar os detalhes e fechar. Conferir se a mesma grade e posição continuam visíveis. No desktop, testar também Enter e Escape e confirmar que o foco volta à carta.
- O usuário aprovou a entrega local. O aceite registra o retorno do usuário, sem medição independente do ensaio em navegador. A publicação está pendente.
