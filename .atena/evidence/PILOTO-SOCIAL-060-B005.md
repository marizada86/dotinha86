# B-005 · Validação local do piloto social

Data de execução 05/12/2026. Autorização registrada no S-005 do PLAN-DOTA86-060. O ensaio usou contas sintéticas e um banco isolado.

| Aceite | Resultado |
| --- | --- |
| Acesso e moderação do Chat Geral | As três contas convidadas tiveram acesso. A conta externa recebeu `403` no Chat e `404` no Mercado. Uma denúncia foi tratada por `chat_moderation` em outro processo. Os testes também cobriram bloqueio, silenciamento, pausa e expurgo. |
| Trocas | Os testes em SQLite cobriram a transferência de cartas e a invalidação de propostas. No PostgreSQL, dois aceites simultâneos pela mesma carta produziram um aceite, uma recusa e dois lançamentos contábeis, correspondentes à única troca aceita. |
| Leilão | O primeiro licitante recebeu 40 Pontos de volta. O lance de 41 teve taxa de 3 e o vendedor recebeu 38. Duas execuções de `market_settle` em processos distintos encerraram um leilão no total, transferiram a carta uma vez e liberaram a reserva. |
| Desktop e celular | As quatro contas foram usadas para conferir acesso e Chat com API real. Há [evidência anterior do Mercado e Chat](MERCADO-CHAT-B004-B006.md) com API simulada. |
| Aceite operacional | A revisão da fila isolada foi exercitada e a liquidação e o expurgo passaram no PostgreSQL de teste. Pendentes a designação dos responsáveis e a confirmação das rotinas no ambiente do piloto. |

As suítes `game.test_chat`, `game.test_market` e `game.test_social` passaram em 16 cenários. O Django pulou `MarketConcurrencyTests.test_two_acceptances_cannot_transfer_the_same_card` em SQLite. O check do Django, o build do Vite e os checks web de conta e guia passaram. O build emitiu aviso de bundle acima de 500 kB.

O executor não conseguiu conectar ao daemon Docker Desktop pelo pipe `dockerDesktopLinuxEngine`, inclusive após a tentativa de iniciá-lo. O B-004 mantém seu checkpoint de aceite financeiro na Central.

Na retomada de 05/12/2026, os contextos `desktop-linux` e `default` do Docker continuaram indisponíveis. O executor recusou a conexão HTTP de loopback com `WinError 10013`. Na tentativa com a API Django em processo, as quatro contas sintéticas foram preparadas, mas o Edge encerrou durante a inicialização pelo Playwright. O teste com sessões separadas no navegador permanece pendente.

O usuário executou `game.test_market.MarketConcurrencyTests` pelo PowerShell no projeto Compose isolado `dotinha86-b005-check`. O log registra Docker Server `29.8.2`, banco de teste `test_dota86`, migrações até `game.0044`, check do Django sem problemas e `Ran 1 test in 0.540s` com `OK`. O banco de teste foi removido pelo Django. O teste cobre a disputa pela carta em Trocas. O ensaio de reembolso e liquidação do Leilão registrado acima foi realizado em SQLite.

Para fechar o piloto, usar três contas convidadas e uma externa em desktop e celular. Conferir visibilidade do Chat, envio entre as convidadas, bloqueio e denúncia pela interface. Registrar o tratamento da denúncia pelo moderador e o aceite do responsável pela liquidação e pelo expurgo. A abertura do piloto permanece pendente.

O arquivo [`compose-b005-pilot.yml`](../generated/compose-b005-pilot.yml) preparou o ensaio local no projeto `dotinha86-b005-browser`, com frontend em `127.0.0.1:5178` e quatro contas sintéticas. A configuração passou em `docker compose config --quiet`. A preparação das contas passou duas vezes em SQLite isolado, sem repetir convites. Os três convidados tiveram acesso a Chat, Trocas e Leilão. A conta externa recebeu `403` no Chat e `404` no Mercado.

O usuário iniciou o projeto `dotinha86-b005-browser`. Com a API real e o banco isolado, o ensaio alternou as quatro sessões por login e logout. Em desktop, Ana e Bia enviaram mensagens, Caio visualizou ambas, Bia recebeu confirmação de denúncia e Caio recebeu confirmação de bloqueio. Ana, Bia e Caio tiveram os acessos de convidado. Em largura de celular, Ana enviou uma mensagem, Bia a recebeu e obteve confirmação de denúncia, e Caio abriu o Chat Geral. A conta externa ficou sem Chat, Trocas ou Leilão nas duas larguras. A abertura do Chat após troca de conta em largura estreita exigiu recolher o menu ou recarregar a página em algumas tentativas. O aceite operacional e o tratamento das denúncias geradas neste ensaio continuam pendentes.

O usuário consultou a fila com `chat_moderation queue` e confirmou as denúncias sintéticas `#1` (desktop) e `#2` (celular). Os textos são mensagens de ensaio. O fluxo de revisão segue com `dismiss` para registrar a decisão e preservar as mensagens no Chat Geral.

A fila passou a listar somente `#2`. O usuário executou `chat_moderation dismiss 2` como `operador-piloto`, recebeu `Ação registrada.` e confirmou que a consulta seguinte retornou vazia. A consulta não registra qual ação retirou `#1` da fila. O exercício de revisão da fila foi concluído no ambiente isolado.

O usuário executou mais três testes em PostgreSQL no projeto `dotinha86-b005-check`. Passaram `test_no_bid_worker_releases_card_and_closes_chat_preview`, `test_outbid_refund_extension_and_idempotent_settlement` e `test_report_moderation_and_retention`. A saída registra `Ran 3 tests in 2.013s`, `OK`, migrações até `game.0044` e remoção do banco `test_dota86`. O checkpoint técnico local está validado. Para abrir o piloto, faltam a confirmação dos responsáveis, a supervisão do `market_settle`, o expurgo diário e a autorização de abertura.
