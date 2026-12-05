# Painel do Dotinha86 · Operação do piloto

Lote autorizado com “vamos lá” após a validação do painel de moderação. A entrega automatiza a liquidação de leilões e o expurgo do Chat no Compose isolado, com acompanhamento de execução, atraso, falha e leilões vencidos no painel.

O worker reaproveita as regras atuais do Mercado e do Chat. A liquidação roda a cada cinco segundos. O expurgo roda ao iniciar se estiver vencido e, depois, a cada 24 horas a partir do último sucesso. Em caso de falha, tenta novamente após um minuto. O banco guarda o último sucesso, a última falha e os totais da última execução bem-sucedida. A página de Operação exige `game.view_pilotoperation` e é de consulta.

O aceite exige verificar o processamento de um leilão vencido, a remoção de mensagens expiradas, a recuperação após falha, a proteção de acesso e o estado exibido pelo painel no ambiente isolado.

Validação em 05/12/2026. Em SQLite isolado, 19 testes passaram e um cenário antigo de concorrência foi pulado por exigir bloqueio de linha. Os testes novos verificaram a liquidação e o expurgo com dados vencidos, a cadência persistida, a reversão após falha, a recuperação e a autorização. A migração `0045_pilotoperation`, a criação idempotente das contas de ensaio, o build web e a configuração Compose foram conferidos. O build registrou o aviso de tamanho do bundle.

O usuário iniciou a nova versão do Compose com PostgreSQL. No navegador, a conta de moderação recebeu acesso negado à Operação e `operadorteste` visualizou as duas rotinas em dia. Sem recarregar, o horário da última liquidação avançou de 12:25:53 para 12:26:03. O primeiro expurgo ficou registrado às 12:24:42, horário de Brasília. A fila de leilões vencidos estava vazia e o expurgo removeu zero registros nesse ensaio ao vivo. O processamento com dados vencidos foi exercitado pelos testes. A abertura do piloto continua condicionada à confirmação dos responsáveis e do ambiente que vai receber os jogadores.
