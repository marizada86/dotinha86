# B-018 · Loja por fase em Preparar desafio

Implementação local do PLAN-DOTA86-060 r6 (S-018). Aprovação do lote: "Aprovado, segue B-018" (2026-12-06, depois do aceite do B-017 e das suas decisões). Sem commit e sem publicação.

## O que muda

- **Botões por fila.** Em Preparar desafio, a fila de Início e a de Mid mostram **Abrir Loja**, e a do Late mostra **Abrir Loja Secreta**, no lugar do antigo "+ Item …". O editor de Decks (fora da preparação) não muda.
- **Loja.** Abre ao lado, já na fila de origem, lembrando o herói e a posição ("Safe · Juggernaut · fila Mid"). Tem busca pelo nome, categorias (Força, Agilidade, Inteligência, Universal) e uma grade de ícones agrupada por categoria. As abas **Início / Mid / Late · Secreta** trocam de fase sem fechar. O X ("Fechar a loja e voltar ao herói"), Esc e o clique fora fecham sem mudar nada.
- **Cada item mostra** nome, custo em ouro de partida, cópias livres e a condição de uso: quebrado, desgaste (n/máx), abaixo do potencial (raridade abaixo da exigida), passa do ouro inicial livre (compra no Mid) e "combina com o herói". A cópia entregue é a que funciona, menos gasta, depois a mais rara.
- **Resumo da fila.** "Fila Mid: 0 de 2 (Início e Mid dividem o limite)" e, no Início, o ouro inicial livre. Com a fila cheia, todos os itens ficam desabilitados com o aviso.
- **Escolher** põe a carta no fim da fila de origem (a ordem de compra vigente), fecha a loja e volta à preparação com a alteração pendente de salvar.
- **Categorias.** Só aparecem as que têm item na fase. A loja lista os itens que a conta tem; itens da fase que a conta não tem não aparecem (ver decisões).
- **Carta indisponível.** Item cujas cópias estão todas no deck ("Todas as cópias já estão no deck") ou à venda/em lance no Mercado ("À venda ou em lance no Mercado") aparece desabilitado. Para isso `GET /api/collection` passou a trazer `reserved` (carta reservada no Mercado), que o servidor já recusava em deck.
- **Manual.** Parágrafo novo em "Ouro e lojas da partida".
- **Inventário do adversário (pedido no playtest).** Em Preparar desafio, cada um dos cinco heróis do adversário ganhou seis espaços de item, com texto acessível "Sem itens" e a nota "os itens aparecem nas lojas da batalha". Os espaços ficam vazios porque a API não revela a build do adversário antes da partida; mostrar os itens planejados dos bots da Carreira é uma decisão de jogo à parte. Conferido em 800 e 390 px: 5 inventários de 6 espaços.

## Regra única de elegibilidade

`sellsIn` (web/src/deck.js) é a única regra: a fila aceita o item pela lista `build_lists` que o motor exporta (`item_fits_build_list`) e, no Início, o custo cabe no ouro inicial. O seletor antigo (`candidates`) e a loja usam a mesma função.

| Fila | Vende (catálogo atual) |
| --- | --- |
| Início | itens iniciais que custam até o ouro inicial (600): 8 de 16 |
| Mid | os 16 itens iniciais, mais Vanguard e Drum of Endurance |
| Late | os 60 completos |

## Conferências

- Motor: 234 testes (`pytest tests`), com `tests/test_shop_rules.py`: o fixture que o front lê está atual; a fila de cada item exportada é a do motor; cada fila vende o que as regras dizem; todo item do Início é comprado com o ouro inicial; e a previsão do build bate com as compras em 80 partidas controladas (Início exato, 100% dos casos; Mid e Late acima de 90%, o ouro real varia com a partida).
- API: `game.test_shop_queues` (3 testes em PostgreSQL): o servidor aceita todo item em cada fila que o motor aceita e recusa as demais (76 itens × 3 filas); carta no Mercado aparece como `reserved` e é recusada em deck; a previsão do `decks/preview` marca como compra do Início o item posto na fila inicial. Suíte completa: ver "Suíte da API".
- Web: `npm run test:shop` (novo; catálogo real de `tests/fixtures/shop_catalog.json`, gerado por `python -B tools/shop_fixture.py`): elegibilidade por fila contra a regra do motor, seletor = loja, cópias agrupadas, melhor cópia, ordem, carta no deck e no Mercado, limite compartilhado de Início e Mid, ouro inicial, avisos, busca e categoria, escolher na fila certa e recusa em fila errada. Também passam `test:manual`, `test:guide`, `test:battle`, `test:opening`, `test:workshop`, `test:collection`, `test:cards`, `test:account`, `test:sandbox`, `test:trace`, `test:report`, `test:weekly`, `test:achievements` e `test:wheel`.
- Navegador com API real (ambiente isolado, porta 5191, conta `qa-b017-ana` com cópias de teste, uma reservada e uma quebrada):
  - Mid: 14 itens, cópias agrupadas ("Iron Branch · 2 cópias"), indisponíveis marcados e no fim, categorias só as existentes.
  - Escolher Vanguard colocou o item na fila do Mid, fechou a loja e deixou "Salvar alterações" ativo.
  - Aba Late · Secreta com a fila cheia: título "Loja Secreta", aviso "Fila Late: 6 de 6 · fila cheia", todos os itens desabilitados.
  - Esc fechou só a loja; a preparação continuou aberta e sem alteração.
  - 390 px: a loja vira painel inferior, com abas, busca, categorias e grade em duas colunas sem corte.
- Não exercitados na tela: teclado ponta a ponta (Tab por tiles e Enter), a fila de Início com ouro estourado, e "Salvar → reabrir → jogar" com itens da loja (coberto pelo teste de previsão, não pelo navegador).

## Decisões que valem confirmar

1. **A loja lista só o que a conta tem.** O catálogo da fase tem muitos itens (60 no Late) e a maioria a conta não possui; mostrá-los desabilitados poluiria a grade. Se preferir ver o catálogo todo com "Você não tem", é uma mudança de lista na própria loja.
2. **Sem receitas.** O catálogo do Dotinha86 não tem componentes nem receitas de item, só itens iniciais e completos. Por isso a loja tem composição e estilo próprios (grade, categorias, abas), sem "montar a partir de componentes". A referência visual enviada não estava disponível para mim nesta sessão; a composição segue o resto da interface.
3. **Item quebrado pode ser escolhido**, com aviso, como no seletor antigo e como o servidor aceita. A compra o pula ("quebrado") na previsão.
4. **A cópia é escolhida pela loja** (funcionando, menos gasta, mais rara). Para escolher uma cópia específica, o seletor do editor de Decks continua disponível.
5. **Início só vende o que cabe em 600 de ouro**, como o seletor já fazia. Itens iniciais mais caros (por exemplo Arcane Boots) só entram pela fila do Mid. O servidor aceita nas duas filas; a previsão avisa quando o item não chega.

## Suíte da API

Suíte completa do app `game` em PostgreSQL (`DOTA86_FOUNDER_ON= docker compose run --rm api python manage.py test game`): 552 testes, 551 passam, 1 pulado de antes e 1 erro, o mesmo `game.test_achievements.PveGateTests.test_pve_needs_first_deck_and_locks_show_steps` já registrado no B-017 (o teste espera PvE trancado, `achievements.locks()` devolve PvE sempre aberto). Nenhuma falha nova; os 3 testes de `game.test_shop_queues` passam.

## Aceite

Aceito pelo dono em 2026-12-06 ("Aceito e aprovo"), com as cinco decisões acima. A decisão 3 (item quebrado selecionável) foi substituída pelo PLAN-DOTA86-063: a loja mostra o item quebrado indisponível, com o prazo.

## Playtest

1. `& 'D:\dev\marizverso\games\dota86\.atena\generated\b016-chest-qa.ps1'` (ambiente em [127.0.0.1:5191](http://127.0.0.1:5191), já com o pacote novo). Entrar sem senha.
2. `qa-b017-ana`: Carreira → Desafiar. Em cada herói, abrir **Abrir Loja** (Início e Mid) e **Abrir Loja Secreta** (Late, se houver espaço; senão remova um item antes).
3. Conferir: custo, cópias, avisos, busca, categorias, trocar de aba, escolher, cancelar e fechar com Esc.
4. Salvar, fechar e reabrir a preparação: a fila mantém os itens. Iniciar a partida e comparar a loja do replay com a previsão da fila.
5. Repetir em tela estreita e só com o teclado.
