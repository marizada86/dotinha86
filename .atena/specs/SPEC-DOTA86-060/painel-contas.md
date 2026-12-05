# Painel do Dotinha86 · Tipos de conta

Pedido direto para admins gerenciarem tipos de outras contas pelo painel. Administração, Moderação e Operação são acessos locais acumuláveis. Jogador é a conta sem acessos locais selecionados. O Playtest de contas federadas continua sob gestão da Central. A edição de Playtest local segue a regra existente para contas de desenvolvimento.

A página oferece busca por nick ou ID, seleção de acessos, motivo obrigatório e histórico. O servidor usa `game.manage_panel_accounts`, protege a própria conta e os superusuários e altera somente os grupos geridos por esta tela. Concessões externas são identificadas separadamente. A alteração é transacional, rejeita formulário desatualizado e registra o operador autenticado.

A migração `0046_accountrolechange` prepara os grupos locais. O grupo `Dotinha86 · Admin` pode gerir contas e tem acesso às áreas de moderação e operação. O Compose isolado prepara `adminpilototeste` para validar `/#/painel/contas`. As concessões feitas no painel persistem na reinicialização do piloto.

Validação em 05/12/2026. Os 16 testes de Contas, Moderação, Operação e Chat passaram em SQLite isolado. O teste de permissões confirmou que uma sessão já aberta perde acesso à API depois da revogação. Também passaram o build web, a checagem de migrações, a configuração Compose e a preparação de contas de teste.

Ensaio no navegador com PostgreSQL do piloto. A conta `operadorteste` teve o acesso à gestão de contas negado. Com `adminpilototeste`, foi possível buscar `PilotoFora` pelo nick, conceder Operador com motivo e revogar o acesso em seguida. O histórico exibiu as duas mudanças e seus motivos. A conta voltou ao estado de Jogador. Em largura de 390 px, as duas seções ficaram empilhadas e a área principal não teve rolagem horizontal. A primeira troca de sessão exigiu recarregar a página e entrar novamente após a busca retornar login necessário.
