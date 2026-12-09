# FEED-080 — Feed de drops do Mercado (Lotes A, B e C)

Plano: `vault/drafts/PLAN-DOTA86-080-feed-de-drops-no-mercado-r1.md` (aprovado por plano em 2026-12-09; D1 alterada pelo dono para **Rara, Épica e Lendária**).
Estado: implementado **local**, sem commit, push nem publicação. Interruptor `DOTA86_MARKET_FEED_ON` desligado por padrão (dev vazio, prod `0`).

## O que entrou
- **Dados:** `DropFeedEntry` e `ProfilePreference.feed_autolist`, migração `0060_drop_feed` (aditiva).
- **Gravação:** `market_feed.record` chamado por `services._give` e pelo bônus do baú. Só `shop` e `career`, só Rara+, só perfil público, conta ativa.
  Erro vira log; o baú não falha. Com `feed_autolist` ligado e `trade_visibility = public`, a carta nasce em `trade_listed`.
- **Leitura:** `GET /api/market/feed` (cursor `before`, filtros raridade, tipo, nome e "Só negociáveis"), `POST /api/market/feed/preferences`.
  Perfil e bloqueio por `social.visible_to`, só perfil público, piloto respeitado, os próprios drops ficam de fora. `tradable` é calculado na leitura
  (posse, vitrine, `market.eligible`, política do dono); o id da carta só viaja quando negociável.
- **Retenção:** 7 dias; poda em `settle_market`.
- **Tela:** aba "Feed de drops" no Mercado (`web/src/pages/MarketFeed.jsx`, `Trades.jsx`, `market.css`); "Propor troca" abre a proposta já com a carta marcada.
- **Manual:** seção "Feed de drops do Mercado" (só com o Feed ligado), com o aviso de privacidade; `manual_views` e `check_manual.mjs` ajustados.
- **Outros:** `me.market_feed`, `settings.DOTA86_MARKET_FEED_ON`, `docker-compose*.yml`, linha em `DEPLOY.md`.

## Verificação
- `game.test_market_feed`: 26 testes (gravação, filtros, privacidade, bloqueio, conta inativa, carta mudada/travada/em defesa/item quebrado, paginação, expiração,
  contagem de propostas, proposta pelo fluxo atual, interruptor, piloto, apagar conta, filtro por nome). Passam.
- Com Mercado, Social, Conta, Mural: 103 testes (um "erro" foi meu: citei o módulo `test_chests`, que é do motor). `makemigrations --check`: sem mudanças.
- `npm run test:manual` ok; `vite build` ok.
- Navegador (API isolada, banco `feed080`, descartados depois): aba aparece só com o Feed ligado; entradas Rara, Épica e Lendária; "Propor troca" abre a proposta com a
  carta pedida; proposta enviada (#1); o Feed passou a mostrar "1 proposta pendente"; desktop e celular (375 px) sem quebra.

## Não verificado / ficou de fora
- Suíte completa de `game` (rodada em segundo plano; resultado abaixo, se disponível).
- Custo por baú medido em tempo: não medi; a gravação é um INSERT em lote por baú, dentro de um savepoint.
- Frequência real de Rara+ por baú e volume por dia (Lote A pedia medição): não medi; sem calibração, como combinado.
- Texto de privacidade e nota de patch: texto do Manual é proposta; **nota de patch não criada** (fora de `data/patch_notes.json`).
- Leitor de tela e teclado: só a estrutura (lista, rótulos); não testei com leitor.
- Existe um limite de varredura (240 entradas por consulta): com "Só negociáveis" e muitos drops parados, a página pode vir com menos de 30 e o cursor continua.

## Ajuste pós-playtest (2026-12-09): Feed vira aba do Mercado
O dono achou ruim o Feed escondido num botão dentro de Trocas. Agora é uma **aba própria** (rota `#/feed`) ao lado de Trocas e Leilão
(`sections.js`, `pages/FeedPage.jsx`, `main.jsx`); o botão interno saiu de `Trades.jsx`. "Propor troca" vai para `#/trocas/<nick>/<id da carta>` e a proposta
abre com aquela carta marcada. `test:menu`, `test:manual` e `vite build` passam; conferido no navegador (aba, entradas, proposta pré-preenchida).
Ainda sem novo commit. Ambiente de playtest: http://localhost:5380 (`.atena/generated/feed-080.ps1`).
