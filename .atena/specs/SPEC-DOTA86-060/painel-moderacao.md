# Painel do Dotinha86 · Moderação

Primeiro lote aprovado na conversa com “aprovado”. Integra a revisão do B-005 ao site do Dotinha86. O lote cobre fila paginada por status, detalhe da denúncia, decisão com motivo e histórico. Operação agendada, gestão de acessos e expansão do Playtest são entregas posteriores.

O servidor usa `game.view_chatreport` para leitura e exige também `game.change_chatreport` para decisões. As permissões podem ser concedidas pelos grupos do Django. A permissão de Playtest continua vindo da Central. A interface usa a sessão existente do jogo.

As decisões usam `chat.moderate` e gravam o operador autenticado. Casos encerrados em paralelo retornam conflito e o painel recarrega o caso. Mensagens expiradas ou ocultas deixam de ser exibidas. Testar conta comum, moderador com leitura, moderador com decisão e disputa entre revisores.

O Compose do piloto local prepara o login `moderadorteste` com as permissões de leitura e revisão. Após atualizar o ambiente, abrir `/#/painel/moderacao`. As denúncias do ensaio anterior podem ser consultadas no filtro Dispensadas quando a decisão tiver sido essa. Para exercitar uma nova decisão, criar uma denúncia entre as contas sintéticas do piloto e conferir o histórico do caso depois de encerrar.

Resultado local em 05/12/2026. Os 14 testes de Moderação, Chat e Social passaram com SQLite isolado. O teste de decisões repetidas usou dois revisores distintos em sequência. O build Vite passou com aviso de tamanho do bundle. A preparação das contas foi repetida duas vezes e confirmou acesso pelo grupo para `moderadorteste` e bloqueio para contas comuns. `makemigrations --check --dry-run` não detectou alterações. O Compose validou a configuração.

Ensaio no navegador com PostgreSQL do piloto isolado. A conta comum `pilotocaio` recebeu o aviso de acesso negado ao abrir o endereço da moderação e conseguiu registrar a denúncia sintética `#3` pelo Chat. `moderadorteste` abriu o caso na fila, dispensou a denúncia com motivo, confirmou a fila de pendentes vazia e reabriu a denúncia em Dispensadas. O histórico exibiu o operador e o motivo gravado. A 390 px, os painéis ficaram empilhados e a área principal não teve rolagem horizontal. A ocultação foi coberta pelos testes da API em SQLite.
