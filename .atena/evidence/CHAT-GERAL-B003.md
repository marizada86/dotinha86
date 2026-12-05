# B-003 · Chat Geral e moderação

Implementado localmente em 04/12/2026 sob PLAN-DOTA86-054 r3. O piloto é fechado por convite e o botão aparece para convidados autenticados. A migração `0038_chatmoderationlog_chatmember_chatmessage_chatmention_and_more.py` adiciona as tabelas. Convites e moderação são feitos pelo comando `chat_moderation` e a fila pode ser revisada no admin Django local.

- Painel recolhível no desktop e tela inteira no celular, com Geral, alerta fixado, histórico paginado, respostas, marcações e central de atividade. Atualização incremental a cada 15 s enquanto aberto. O envio reusa a chave de repetição quando a mesma tentativa é reenviada.
- Denúncias com categoria, silêncio por canal ou jogador e bloqueio compartilhado com Amigos. Ocultação remove o conteúdo das citações e avisos. A fila registra ações, operador e motivo. O corte de leitura é de 30 dias e a limpeza remove também os metadados vencidos após 90 dias.

## Verificação

- **API, SQLite isolado.** 18 testes de chat, perfil, amigos, presença e exclusão de conta. O piloto foi exercitado com três convidados e uma conta externa. Cobertura de resposta e marcação, bloqueio, silenciamento, deduplicação, histórico, denúncias, moderação pelo comando, expurgo e anonimização. Migrações aplicadas nos testes e `makemigrations --check --dry-run` sem mudanças.
- **Web.** Vite compilou a versão isolada e compilou também a árvore atual combinada. `test:account` e `test:guide` passaram. Navegador Edge com API simulada a 1440 e 390 px: abrir, ler aviso fixado, responder, denunciar, abrir marcação e recolher com Escape, restaurando o foco no botão.
- **Abertura no dev.** Pendente aplicar a migração em PostgreSQL, configurar o expurgo diário e conferir o tratamento de uma denúncia com o dono antes de convidar jogadores. A validação PostgreSQL local esbarrou no acesso ao daemon Docker. [Operação do piloto](../specs/SPEC-DOTA86-054/spec.md#operação-do-piloto-geral).
