# PLAN-DOTA86-074 · Lote A (correções) · 2026-12-08

Spec: `specs/SPEC-DOTA86-074/spec-lote-a.md`. Autorização: "tudo aprovado com suas recomendações, autorizo o lote a".
Estado: **aceito pelo dono no playtest (2026-12-08: "Sim, aprovado")**, commit local autorizado em 2026-12-08, sem push e sem publicação.

## Feito

| # | Entrega | Onde |
|---|---|---|
| A1 | Baú de Itens: a carta garantida continua item | `services.py` `_pity`; Manual |
| A2 | Vitrine: arte dentro da caixa; motivo do botão desativado | `Trades.jsx`, `market.css` |
| A3 | Coleção > Combate abre em "Todos" (uma linha por carta, na melhor posição) | `CombatView.jsx` |
| A4 | Pro Comum sem barra de XP | `Card.jsx` |
| A5/A6 | Preparar desafio: nomes embaixo das fotos; "Seu time" na mesma grade do adversário | `Challenge.jsx`, `challenge.css` |
| A7 | Cor e gema de raridade em miniaturas (preparação, Decks, Combate, Vitrine, batalha) | `styles.css`, `DeckBuild.jsx`, `BattlePlayer.jsx`, `fights.py` |
| A8 | Explicação ao passar o mouse e ao tocar | `Tip.jsx`, `Card.jsx`, `Challenge.jsx` |

## Diferenças em relação à spec

- A7 tocou o motor: o replay passa a guardar a raridade de heróis e itens, só para a tela. Partidas antigas não mostram cor.
- A7 na batalha colore só o lado do jogador (bots assumem Lendária por padrão no motor, o que enganaria).
- A7 no Início: a tela não mostra carta equipada, nada a colorir.

## Verificação

- API: 724 testes, OK (1 pulado). Motor: 269 passaram. 2 testes novos em `test_item_rarity.py`.
- Web: `test:` battle, cards, guide, manual, collection, trace, report, shop, broken, sandbox, defense, unseen, lock, workshop: todos OK; build OK.
- Tela local (1280×900): Combate em "Todos", Elenco, explicação sem abrir a carta, Preparar desafio, batalha completa, Vitrine.
- Celular (375×812): só Preparar desafio. "Seu time" ocupa duas linhas e empurra a montagem para baixo.
- Não conferido em tela: Decks, Baú de Itens com a garantia (coberto por teste), explicação por toque real.
- A conferência jogou 1 partida na conta local `atena_elenco` e escolheu a região WEU.

## Ajustes após o primeiro playtest (2026-12-08)

Pedido do dono: explicação só com o mouse; Preparar desafio num campo só, com as cartas completas; lojas em janela ao tocar no
herói ou no inventário; vitória em janela; e o relato dos playtesters de uma pilha de batalhas para fechar.

| # | Ajuste | Onde |
|---|---|---|
| R1 | Explicação aparece ao passar o mouse (ou foco do teclado); clique não abre nada | `Tip.jsx`, `styles.css` |
| R2 | Campo único: adversário e seu time com cartas completas por posição; "Time e tática" no topo; pro troca ao tocar | `Challenge.jsx`, `challenge.css`; `pros_of` passa a mandar raridade |
| R3 | Tocar no herói ou no inventário abre a janela com as três lojas, Trocar herói/pro e Limpar inventário | `Challenge.jsx` |
| R4 | Resultado (vitória ou derrota) em janela sobre a batalha, com X e "Ver o resumo"; vale na Carreira e na Ranked | `BattlePlayer.jsx`, `BattleOverlay.jsx` |
| R5 | Resultado visto passa a ser marcado no servidor (`POST matches/<id>/seen`, esta e as anteriores); aviso ganha "Dispensar todas" | `services.py`, `UnseenBattles.jsx` |

**R5, causa:** a pilha **não foi reproduzida**. Causa provável lida no código: o servidor só considerava vista a batalha tocada
até o fim sozinha; pular ou abrir no resultado ficava escondido apenas no navegador, e em outro aparelho (ou navegador limpo)
voltava como "não vista", até 3. Se os playtesters viram janelas empilhadas, e não avisos em fila, falta investigar.

Verificação dos ajustes: API 726 (1 pulado), OK; motor 269; web `test:` e build OK; 2 testes novos em `test_match_once.py`. Tela local: preparação
(PC e 375 px), explicação no mouse, janela das lojas com a loja por cima e Esc em camadas, 2 partidas seguidas, um clique fecha
tudo e a lista de não vistas fica vazia.

## Cores (2º retorno do playtest, 2026-12-08)

- As frases "requer <raridade>" e "<raridade> libera N" ficam inteiras na cor da raridade (`.rar-name`).
- Ganho em verde, perda em vermelho (`.ok` / `.bad`, `tint.jsx`): poder por nível, assinatura, bônus de time, atributos, passiva e
  push de item, farm acima ou abaixo de 1×, potencial, teto estourado, durabilidade baixa, texto da tática, motivo no seletor
  de cartas, "Fora de posição" e recompensas e perdas no resultado.
- Mantidos como estavam: números sem ganho nem perda (poder por fase, Patrocínio em dourado) e as cores dos dois lados.

## Roteiro de playtest (local, PC e celular)

1. Coleção > Combate: abre em "Todos"? A ordem e o "melhor na Pos N" fazem sentido? "Usar no deck" leva à posição certa?
2. Elenco: Comum sem barra de XP; Rara ou melhor com barra.
3. Passe o mouse em "teto", "potencial", "assinatura", "durabilidade": a explicação aparece sem clicar.
4. Modo Carreira > Desafiar: as cartas completas dos dois times ajudam a comparar? Toque num herói e num inventário, monte itens,
   troque um pro, abra "Time e tática". No celular, arraste as fileiras para o lado.
4b. Vença uma partida, use "Desafiar a próxima etapa" duas vezes e feche: nada deve sobrar na fila.
5. Jogue uma partida: seus heróis e itens aparecem com a cor da raridade sem atrapalhar a leitura.
6. Trocas > Minha vitrine: nada cobre texto ou botão; com "Ninguém", o motivo aparece.
7. Decks: miniaturas com a cor certa.

Esperado de volta: passou / o que ajustar.

## Nota de atualização (rascunho, entra em `data/patch_notes.json` só na publicação, com aprovação)

- Preparar desafio mostra os dois times com as cartas completas; toque no herói ou no inventário para abrir as lojas.
- O resultado da partida aparece numa janela, e batalhas já vistas não voltam a ser cobradas.
- Cartas equipadas mostram a cor da raridade, também na batalha.
- Passe o mouse em potencial, teto, assinatura, durabilidade e Power Deck para ver o que significam.
- Coleção no modo Combate abre em "Todos".
- Baú de Itens: a sorte acumulada agora entrega um item.
- Vitrine corrigida. Pro-player Comum sem barra de XP.

## Pacote para o dota86-dev (2026-12-08)

Autorização: "Sim, publicar o lote A".

- Nota `2026-12-08.4` no commit `d82dcac`; push `f9d265d..d82dcac` feito. Varredura de segredos sem achados.
- Clone limpo de `d82dcac` (a árvore de trabalho tinha o PLAN-DOTA86-075 em andamento, fora do pacote): motor 269 OK;
  API 726 OK (1 pulado); web `test:*` e build OK.
- `Dota86-d82dcacab2d5.tar` sha256 `0017c64d86ee93413a1d4e839d5c03ebbe0819f6d296b557665ecfd48e64e9ea`.
- Arte idêntica à publicada (sha256 `22cb4dcad7e246453126c24707a9fa74d95796681e430be977628e6e2f79b7d9`).
- Contra `fa4e6f51f24c`: sem migração, Docker, compose, configuração ou dependência nova.
- Publicação: feita (abaixo).

## Publicação no dota86-dev (pelo dono, 2026-12-08, saídas coladas na conversa)

- 14:36 UTC: `PASS dota86-dev atualizado: fa4e6f51f24c -> d82dcacab2d5`; nenhuma migração aplicada; sondas públicas ok.
  Backup antes da troca: `dota86_dev-20261208T143431Z.dump` (850560 bytes, restauração conferida, 7 contas, cópia externa ok).
- 14:38 UTC: `PASS sobreposições reaplicadas`; cinco serviços da aplicação em `d82dcacab2d5`, banco saudável.
- 14:38 UTC, leitura da porta dos Diamantes: aberta na API e no worker, venda antiga encerrada na Central,
  0 pendências, 1 conversão `delivered` (16).
- Pendente: conferência das telas pelo dono, no computador e no celular.

## 3º ajuste: miniaturas, times lado a lado (2026-12-08)

Pedido do dono: "vamos refazer com miniatura das cartas, para caberem os 2 times lado a lado". Substitui R2.

- Uma linha por posição: seu pro, herói e inventário à esquerda; herói e pro do adversário à direita (`Challenge.jsx`,
  `MiniCard.jsx` novo, `challenge.css`, frase do Manual). A carta completa aparece ao passar o mouse; no toque, não.
- Verificado numa cópia isolada (HEAD + estes arquivos, sem o PLAN-DOTA86-075 em andamento): build e `test:*` OK.
  Tela: 1280×900 mostra as 5 posições sem rolar; prévia no mouse; toque no herói abre as lojas; 375×812 sem rolagem lateral.
- Não conferido: Ranked, formação com vaga vazia, aparelho de toque real, partida iniciada a partir desta tela.
- Sem commit e sem publicação. Pendente: playtest do dono.

## 4º ajuste (2026-12-08, pedidos durante a conferência)

Pedidos do dono: "ao clicar no herói, mostra os outros heróis para trocar. Escolher time deve estar em evidência"; "na tela do
computador padrão, o jogador não tenha que scrollar"; "retire os botões Trocar herói e Trocar pro-player [no inventário]. Cada
inventário deve ter 3 slots em cima e 3 em baixo"; "ao clicar para fechar a tela [...] deve ter o botão verde Salvar".

- Tocar no herói abre a lista de heróis; só o inventário abre as lojas, sem os botões de troca.
- Time e tática sempre à vista, num quadro dourado, com o bônus de pro-players do time; "+ Escolher time" quando vazio.
- Em tela com até 920 px de altura as miniaturas ficam deitadas; inventário sempre 3 × 2.
- Fechar com alterações: Cancelar, Descartar alterações e Salvar (verde); `ui.jsx` ganhou `saveLabel` opcional.
  A formação sorteada do treino não é salvável e continua sem o Salvar.
- Verificado na cópia isolada: build e `test:*` OK; sem rolagem em 1366×650 (com 3×2), e antes do 3×2 também em 1280×650,
  1536×730 e 1920×950; Salvar ao fechar grava e fecha (conta local, tática restaurada).
- Não conferido: lista com outros heróis (a conta de teste só tem os 5 em uso), quadro sem time, Ranked, toque real,
  celular depois do 3×2.
- Sem commit e sem publicação.

**Aceite do dono (2026-12-08):** "abriu, está aprovado", na versão compilada local (porta 5190) com os 3º e 4º ajustes.
Commit local autorizado ("autorizado"), sem push; publicação é outra autorização.

## Pacote das miniaturas (2026-12-08)

Autorização: "Sim, preparar pacote".

- Branch local `publicacao/074-miniaturas` (não enviada): `d82dcac` (no ar) + `1f38c81` (cherry-pick de `1bbf261`) +
  `cfabfa5` (nota `2026-12-08.5`). Sem o PLAN-DOTA86-075. A nota ainda não está na `main`.
- Na cópia: motor 269 OK; API 726 OK (1 pulado); web `test:*` e build OK.
- `Dota86-cfabfa594b4f.tar` sha256 `c52d68c64ae30249673c55f74c991c940594856848c98c58c21cbc9d7248f7cd`.
- Arte idêntica à publicada. Sem migração, Docker ou dependência nova. Sem push.
- Publicação: feita (abaixo).

## Publicação das miniaturas no dota86-dev (pelo dono, 2026-12-08)

- 16:08 UTC: `PASS sobreposições reaplicadas`; os cinco serviços da aplicação em `cfabfa594b4f`, banco saudável, última
  migração `0059`. A saída do atualizador (backup e sondas públicas) não foi colada.
- 16:08 UTC, porta dos Diamantes: aberta na API e no worker, 0 pendências, 1 conversão `delivered` (16).
- Nota `2026-12-08.5` levada à `main` (commit local autorizado, sem push).
- Pendente: conferência das telas pelo dono.

## Pacote do lote B e descarte do lote E (2026-12-08)

- Lote E descartado pelo dono ("lote e pode descartar, não gostei, vou deixar como estar"); cópia fora do git em
  `.atena/generated/descartados/lote-e-074/`.
- Pacote do lote B autorizado ("Sim, preparar o pacote"). Branch local `publicacao/074-lote-b`: `cfabfa5` + `053de75`
  (cherry-pick de `9c53335`) + `e67083a` (nota `2026-12-08.7`). Sem o PLAN-DOTA86-075.
- Na cópia: motor 269 OK; API 727 OK (1 pulado); web `test:*` (22) e build OK.
- `Dota86-e67083ae97d3.tar` sha256 `1d7b9514c23a8cce305b51302e0f8e21b923403010f9d18e3079964691c4a4ec`; arte igual;
  sem migração, Docker ou dependência nova.
- Atenção: o pacote B-006 (`8acd868a8606`, outra frente, nota `2026-12-08.6`) parte da mesma base; quem publicar depois
  precisa ser refeito por cima do primeiro.
- Publicação: feita (abaixo). Merge do lote B na `main`: pendente (`Pve.jsx` sem commit do PLAN-075).
- Nota `2026-12-08.7` levada à `main` e registros commitados (commit local autorizado, sem push).

## Publicação do lote B no dota86-dev (pelo dono, 2026-12-08)

- 21:09 UTC: `PASS dota86-dev atualizado: cfabfa594b4f -> e67083ae97d3`; backup restaurado e enviado ao Drive, sem
  migração aplicada, sondas públicas ok (arte oficial incluída).
- 21:10 UTC: `PASS sobreposições reaplicadas`; os cinco serviços da aplicação em `e67083ae97d3`, banco saudável,
  Comunidade, Mural, Mercado, Roleta, Fundador e carteira ligados, última migração `0059`.
- 21:13 UTC: `PASS ver` da porta dos Diamantes: aberta na API e no worker, 0 pendências, 1 conversão `delivered` (16).
- O B-006 não estava no ar (a base era `cfabfa594b4f`): o pacote `8acd868a8606` não deve ser publicado e precisa ser
  refeito por cima de `e67083ae97d3`.
- Pendente: conferência das telas pelo dono (roteiro em `LOTE-B-074.md`, na branch do lote B).
