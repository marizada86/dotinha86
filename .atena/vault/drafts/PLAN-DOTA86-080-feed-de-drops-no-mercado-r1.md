# PLAN-DOTA86-080 — Feed de drops no Mercado (r1, DRAFT)

Status: **DRAFT, não aprovado.** Nada foi implementado. Pedido do dono (2026-12-09): um Feed no Mercado onde todos veem as cartas com raridade que
qualquer jogador de perfil público dropa, para oferecer troca nelas.

Papéis consultados (execução sequencial no mesmo assistente, sem revisão independente): **Atena** (plano e gates), **Indiano** (contratos, dados,
API), **Miyazaki** (o que o Feed faz com o jogo). Não consultei Odin, Prometeus, Stanley, Zeus nem Tolkien: não há pesquisa, arte nova nem lore.

## 1. O que já existe (lido no código, não suposto)

- **Trocas privadas** (`api/game/trades.py`, `market.py`, `market_views.py`; UI `web/src/pages/Trades.jsx`): proposta de um jogador a outro por nick,
  validade 24 h, limite de 5 pendentes e 10 por 24 h, revisão de 3 s, contraproposta, snapshot por carta, travas de jogador e carta na transação.
- **Duas permissões já separadas:** `ProfilePreference.visibility` (public/friends/private, o "perfil público") e `trade_visibility`
  (none/friends/public, "quem pode propor"). Para **pedir** uma carta de alguém, o dono dela precisa ter `trade_visibility` que permita **e** a carta
  precisa estar `trade_listed` (`_validated_cards(..., public_requested=True)`). `social.visible_to` já aplica perfil e bloqueios.
- **Elegibilidade** (`market.eligible`): só carta com `market_origin` em `shop`, `starter`, `career`; não forjada, não travada, não reservada, não em deck
  nem na defesa, item com durabilidade > 0; só raridades em `VALUES` (hoje as quatro). Valor: 10 / 30 / 90 / 270.
- **Regra de valor** na proposta: o que se oferece deve valer ao menos o que se pede (`sum(VALUES)`).
- **Interruptor e piloto:** `DOTA86_MARKET_ENABLED` e `DOTA86_MARKET_PILOT_IDS` (`market.enabled_for`).
- **Onde o drop nasce:** `services._draw_chest` → `_give` → `_new_card`, com `market_origin` ("shop", "starter", "career"). Hoje **não há registro do
  evento de drop**: só o `Card` (com `created`) e o `Ledger` do baú. Carta muda de dono, é fundida, queimada ou entra no deck depois do drop.

## 2. Recomendação em uma frase

Criar uma tabela própria `DropFeedEntry`, escrita **na mesma transação** do baú, só para drops de **Épica e Lendária** de baús de **Loja e
Carreira** de jogadores com **perfil público**; o Feed lê essa tabela, filtra por visibilidade e bloqueio e **mostra "Propor troca" só quando a
carta ainda está disponível e anunciada**. A proposta reaproveita o `trades.create` atual, sem moeda nova e sem leilão.

## 3. Decisões a aprovar (recomendada marcada)

**D1. Que raridades entram.** **DECIDIDO pelo dono (2026-12-09): entram todos os drops que não são Comum (Rara, Épica e Lendária), todos com raridade.** O filtro da tela
deixa recortar por raridade. As linhas abaixo são o raciocínio original, vencido nesta parte.
- ~~A (recomendada): Épica e Lendária por padrão; filtro para incluir Rara.~~ Um baú tem 7 cartas; com Rara o Feed vira ruído e o drop raro
  perde graça. Valor de troca fica concentrado onde há o que negociar.
- B: Rara, Épica e Lendária fixas. C: só Lendária.
- *Não medi* a frequência real por raridade nem o volume de baús por dia: **o limiar final deve sair de uma medição curta (Lote A)**, não de palpite.

**D2. Quem aparece.** O pedido é "perfil público".
- **A (recomendada): `visibility = public` e a conta ativa, sem bloqueio entre o espectador e o jogador.** Contas `friends` e `private` não geram nem
  veem entrada. Mudar o perfil para privado **esconde** as entradas na hora (a leitura filtra; nada é apagado).
- B: exigir também `trade_visibility = public`. Mais restrito, mas o Feed ficaria vazio no começo (hoje o padrão é `none`).

**D3. Drop publicado não é carta oferecida.** Ver o drop é diferente de aceitar troca por ele.
- **A (recomendada): o drop aparece com perfil público; o botão "Propor troca" só vale se a carta estiver `trade_listed` e o dono aceitar propostas
  públicas.** Quem tem `trade_visibility = public` ganha um interruptor novo "Anunciar meus drops raros automaticamente" (**desligado** por padrão);
  ligado, a carta nasce `trade_listed = True`. Sem ele, o dono continua anunciando à mão pela Vitrine atual.
- B: anunciar sempre automaticamente. **Não recomendo:** muda o estado da carta do jogador sem ele pedir.
- C: Feed só de vitrine, sem drop. Perde a ideia de "olha o que saiu".

**D4. Origem das cartas.**
- **A (recomendada): só `shop` e `career`.** O pacote inicial (`starter`) é de conta nova e inundaria o Feed; carta de Forja e fundida não nasce de drop.
- B: incluir `starter`.

**D5. Retenção.**
- **A (recomendada): 7 dias, no máximo 500 entradas por consulta (30 por página, cursor por id), poda no `market_settle` que já roda.**
- B: 24 h. C: sem limite (cresce sem fim; não recomendo).

**D6. Atualização da tela.**
- **A (recomendada): consulta ao abrir a aba e a cada 30 s com a aba visível, mais botão "Atualizar".** Sem websocket novo.
- B: push. Custo e risco sem ganho para um piloto.

**D7. Anti-spam de proposta.** Uma Lendária pode receber dezenas de propostas.
- **A (recomendada): mostrar na entrada "N propostas pendentes" (contagem sobre `TradeCard`), manter os limites atuais (5 pendentes, 10/24 h) e
  não criar fila nem prioridade.** Cada proposta é válida e o dono escolhe.
- B: uma proposta pendente por carta. Mais simples para o dono, pior para quem chega depois.

**D8. Interruptor.**
- **A (recomendada): `DOTA86_MARKET_FEED_ON`, desligado por padrão (dev vazio, prod `0`), sob `market.enabled_for`.** Sem ele não há rota, aba nem
  gravação do drop. Segue o padrão de Patrocínio e Mural.
- B: sem interruptor, atrelado ao Mercado. Não recomendo: o Mercado inteiro ainda é piloto.

## 4. Desenho (Indiano)

**Dados — migração nova (a próxima depois da `0059`; confirmar o número na hora, outras frentes também criam migrações).**
- `DropFeedEntry`: `card` (FK para `Card`, `on_delete=SET_NULL`, `null`), `owner` (FK `Player`, CASCADE), `snapshot` (JSON de `market.snapshot`),
  `rarity` (indexada), `origin`, `created` (indexada), índice `(created, id)`.
- `ProfilePreference.feed_autolist` (bool, `default=False`, `db_default=False`) — só para D3-A.

**Escrita.** Em `services._draw_chest`/`_give` (e no caminho do Carreira), depois de criar as cartas, chamar `market_feed.record(player, cards)` **dentro da
mesma transação**. Filtro na gravação: interruptor ligado, `visibility` público, `market_origin` em D4, raridade em D1. A abertura do baú **nunca falha**
por causa do Feed (erro vira log, não exceção). *Cuidado:* esse é o caminho quente do jogo; o Lote A mede o custo antes de qualquer outra coisa.

**Leitura** — `GET /api/market/feed?after=<id>&rarity=&kind=&q=` (usa o decorador `market_view`):
1. Parte de `DropFeedEntry` dos últimos 7 dias; junta com `social.visible_to(viewer, ...)` (perfil + bloqueio + conta ativa);
2. Para cada entrada devolve: nick, snapshot, quando, e **`tradable`**: o `Card` ainda existe, pertence ao `owner`, `market.eligible`, `trade_listed`, e o dono
   tem política que permite o espectador propor (`_can_propose`). Calculado **na leitura**, nunca guardado (a carta muda depois do drop);
3. Se não for `tradable`, a entrada continua no Feed **só como drop, sem botão e com o motivo ("indisponível")**; um filtro "Só negociáveis" vem
   ligado por padrão (decisão minha, recomendada);
4. Nunca devolve id de `Card` do dono para quem não pode propor; o id só viaja quando a entrada é `tradable`.

**Proposta a partir do Feed.** Botão "Propor troca" abre a tela de proposta de `Trades.jsx` já preenchida (nick + carta pedida). **Nenhuma regra de
`trades.create` muda**: `_validated_cards` continua checando posse, elegibilidade e `trade_listed` na hora, com as travas. O Feed só poupa digitar o nick.

**Privacidade.** O Feed mostra nick, carta e hora; nada de e-mail, saldo, deck ou outras cartas. Quem deixa o perfil público aceita que o drop apareça: **avisar isso
no seletor de perfil e no Manual** (texto novo, a aprovar). Pedido de remoção: apagar a conta (`account_delete`) já tem de apagar `DropFeedEntry`
(CASCADE no `owner`; testar).

## 5. Lotes (cada um com checkpoint; nada começa sem aprovação)

**Lote A — Medição e dado (sem tela, sem ligar nada).**
Medir em 5.000 baús simulados (`economy_sim`/motor) a taxa de Rara, Épica e Lendária por baú e estimar entradas/dia para N jogadores, para fechar D1/D5.
Migração + `record()` + testes de gravação (filtros D1/D2/D4, perfil privado não grava, falha do Feed não derruba o baú) + custo por baú.
Aceite: abertura de baú sem regressão de tempo mensurável; suíte do Mercado e de baús verde.

**Lote B — API de leitura.**
`GET /api/market/feed`, `tradable` na leitura, paginação por cursor, poda no `market_settle`, `feed_autolist` (D3-A).
Testes: perfil friends/private não aparece; bloqueio nos dois sentidos; carta trocada, em deck, travada, reservada, item quebrado → não `tradable`;
mudar perfil para privado esconde; conta inativa some; interruptor desligado → rota 404; concorrência com troca aceita no meio.

**Lote C — Tela e Manual.**
Aba "Feed" no Mercado (`Trades.jsx`/novo componente), filtros por raridade, tipo e busca, "Só negociáveis", botão Atualizar, atualização a cada 30 s,
estados vazio/carregando/erro, celular (360 a 420 px) e teclado/leitor de tela (lista com `aria-live` educado, sem anunciar cada entrada).
Manual e nota de patch propostas (**fora** de `data/patch_notes.json` até a publicação). Playtest do dono; evidência em `evidence/FEED-080-*.md`.

## 6. O que fica de fora (e por quê)

- Leilão a partir do Feed e preço sugerido: já há Leilão; misturar muda a economia.
- Drops de Comum, de Forja, de fusão e do pacote inicial.
- Notificação ao dono ("alguém quer sua carta"): as propostas já aparecem na tela de Trocas; avaliar depois do piloto.
- Feed de quem é só amigo (`friends`): fora por ora, pelo pedido ("perfil público").
- Moeda nova, Diamantes, qualquer cobrança.
- Calibração: seguindo o combinado, **só verifico que funciona**; os limiares de D1/D5 são medidos, não otimizados.

## 7. Riscos

1. **Caminho quente do baú.** Gravar no Feed na mesma transação pode tornar a abertura mais lenta ou falhar. Mitigação: `record()` barato, erros engolidos e logados, medição no Lote A.
2. **Exposição não esperada.** Quem deixou o perfil público há meses não sabia que o drop apareceria. Mitigação: D2-A com texto de aviso; recomendo decidir se contas
   *existentes* entram já ou só depois de reconfirmar (ver P2).
3. **Assédio por proposta** sobre cartas Lendárias. Mitigação: limites atuais, bloqueio funciona, D7-A, e o dono recusa sem custo.
4. **Mercado inteiro é piloto** (`DOTA86_MARKET_PILOT_IDS`). O Feed só mostra o que o piloto permite; com poucos jogadores ele ficará vazio. Isso não é bug.
5. **Estado do repositório.** A árvore tem trabalho de outras frentes sem commit (`winchance*`, `win_chance_fit.py`, `package-lock.json`, planos). Qualquer commit meu tem de ser só dos meus arquivos.

## 8. Perguntas abertas (não bloqueiam o plano, bloqueiam o Lote C)

- **P1.** "Cartas com raridade" quer dizer Rara+, Épica+ ou só Lendária? (recomendo D1-A e fechar com a medição.)
- **P2.** Contas que já têm perfil público entram no Feed automaticamente? **Recomendo sim, com aviso no Manual e na nota de patch**, já que o pedido é "qualquer jogador com perfil público". A alternativa é pedir um aceite explícito na primeira vez.
- **P3.** O Feed fica como aba do Mercado atual ou como página própria? Recomendo aba, ao lado de Trocas e Leilões.

## 9. Gates (ADD)

Este arquivo é **DRAFT** em `vault/drafts/`. Promoção a canon, commit, merge, push e publicação exigem aprovação explícita (`.atena/add.yaml`). Migração nova e
qualquer texto jurídico/de privacidade passam pelo dono antes da publicação. Não executei nada além de leitura do código.

## 9b. Aprovação recebida (2026-12-09)

Dono: "Entram todos os drops que não são comum" e "aprovado por plano". Leitura: D2 a D8 como recomendadas, D1 alterada para Rara+, Lotes A a C liberados
para implementar **localmente**. Commit, merge, push e publicação seguem sem autorização (`add.yaml`). P1 respondida (Rara+); P2 e P3 seguem as recomendações.

## 10. Aprovação pedida (histórico)

Recomendado: **aprovar D1-A, D2-A, D3-A, D4-A, D5-A, D6-A, D7-A, D8-A e liberar só o Lote A** (medição + dado, desligado). Os Lotes B e C ficam para depois do resultado.
