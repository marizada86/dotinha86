# L4 do PLAN-DOTA86-073: fim das Marizetes como compra (07/12/2026)

Autorização do dono: "Sim, autorizo" (commit dos registros das ondas 4 e 6 e início do L4). Estado: construído e ensaiado
no computador. Sem commit, sem publicação, sem migração, sem dependência nova. Playtest do dono aprovado em 08/12/2026: "Passou, aprovado".

## O que mudou

Tudo depende da porta dos Diamantes (`DOTA86_DIAMOND_SOURCE`, com a Loja VIP). Fechada: como hoje.

- Venda: já saía pela porta desde o L1 e o L3 (servidor e Bancada); agora há teste cobrindo todas as Melhorias e planos.
- Tela: título "Dotinha+"; a carteira Marizverso passa para dentro do bloco "Converter Marizetes em Diamantes".
- Manual: sem venda em Marizetes (Bancada, confirmações e seção Dotinha+).
- Nota de atualização `2026-12-07.10`, visível só com a porta aberta.
- `README.md` e `DEPLOY.md` (variáveis da Loja VIP e dos Diamantes). `.env.central.example` já as tinha.
- Rascunho de canon: `.atena/vault/drafts/CANON-diamante-moeda-paga-r1.md` (não aprovado).

## Sem mudança, de propósito

- Links "Dotinha+" no cartão da conta, Perfil e resultado da partida: já apontam para a mesma tela.
- Aviso semanal de renovação: só aparece enquanto o site renovar saldos; some sozinho quando ele parar.
- Mensagens de erro com "Marizetes": passam a aparecer só na conversão e em compras antigas.

## Verificação

- `game/test_diamond_end.py` (2 testes): porta aberta tira toda venda em Marizetes; fechada, os dois meios voltam.
- Módulos afetados: 34 testes OK. Web: build e todos os `test:*` OK (Manual com a porta aberta e fechada).
- Bateria completa da API: 722 testes OK (1 pulado), nenhuma migração pendente.
- Navegador (`127.0.0.1:5195`, dados sintéticos, porta aberta contra o provedor de ensaio): tela Dotinha+, Bancada sem
  Marizete e nota no Início.

## Antes da onda 8

Confirmar que a API **e o worker** recebem `DOTA86_DIAMOND_ACCEPT_TEST`, e que a Central cota por quantidade.
