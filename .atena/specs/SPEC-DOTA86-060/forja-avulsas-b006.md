# B-006 · Forja, avulsas e favoritos

O usuário aceitou o B-005 e autorizou seguir com o B-006. Depois, pediu favoritos na Forja e no Reparo e o botão Forjar Favoritas.

- A raridade-base do item define a elegibilidade da Forja. Itens de base Comum, inclusive iniciais, ficam fora. Itens de base Rara elegíveis continuam produzindo cópias Comuns e exigindo que o jogador possua uma cópia autêntica.
- Uma conta pode comprar até cinco cartas avulsas por janela de oito horas. Cada par tipo e ID só pode ser comprado uma vez por janela. O histórico existente da janela entra nessa regra. O bloqueio por conta impede cobrança e concessão duplicada em concorrência.
- O favorito é uma preferência por tipo de item, compartilhada entre Forja e Reparo. Marcar um item afeta todas as cópias na Oficina. Forjar Favoritas usa a cota diária disponível para fabricar uma cópia por tipo elegível, na ordem em que foram marcados. A aba Reparo permite filtrar favoritos e usa as regras de reparo e custos existentes.
- Reparar favoritas está disponível sem a melhoria Bancada de reparo. O pedido repara apenas as cópias favoritas elegíveis que o jogador confirmou e usa o custo normal em Fragmentos.

## Validação local

- A migração `0047_player_favorite_items` foi aplicada em um banco SQLite de teste. O Django confirmou que não há migrações faltando.
- Passaram 28 testes focados em Forja, Reparo e Loja no SQLite. A compra simultânea da mesma avulsa foi pulada porque requer bloqueio de linha no PostgreSQL.
- Passaram 25 testes do Colecionador e do Manual no motor. O build web e os checks de Guia, Manual e Oficina passaram.
- A suíte geral do motor registrou os mesmos nove erros de asserção do commit de referência `18dc1c3`. A rodada ampla da API tem uma divergência preexistente entre o teste do preço do Dotinha+ e o preço vigente de três Marizetes.
- Em 05/12/2026, a execução do usuário no projeto Compose `dotinha86-b006-check`, a partir do repositório de desenvolvimento, aplicou a migração `0047_player_favorite_items` no PostgreSQL e passou os 19 testes selecionados. O cenário `test_concurrent_purchase_of_same_card_charges_once` confirmou uma única carta e uma única cobrança.
- Após liberar Reparar favoritas sem a melhoria, passaram os nove testes de reparo em SQLite, incluindo o cenário de conta sem Bancada de reparo.
- O usuário aprovou o lote após o ajuste de Reparar favoritas. O aceite registra o retorno do usuário. A publicação e a simulação econômica conjunta com B-004 e B-009 ainda não ocorreram.
