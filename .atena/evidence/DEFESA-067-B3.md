# PLAN-DOTA86-067 · Lote B, parte 3: ajustes do playtest

2026-12-07. Local, sem commit. O dono jogou o roteiro de DEFESA-067-B2, pediu 4 ajustes e aprovou o resto.

## Pedidos e o que foi feito

1. Dica no **Desafiar** sem defesa: "Defina um deck de defesa antes de desafiar alguém."
2. e 4. O deck de defesa sai das opções de ataque (Ranked, Carreira, Início, duelo). Sem outro deck, a tela explica.
3. Contorno tracejado nas cartas que não lutam (`.guarding`), na Coleção, Decks e preparação do desafio.

## Critério adotado (a confirmar pelo dono)

A lista de decks devolve `defending`: o deck de origem da defesa enquanto ainda usa alguma carta dela, ou qualquer deck feito
só de cartas dela. Deck que divide só parte das cartas continua na lista, com aviso, contorno e início desativado.

## Conferências

- API, subconjunto (`test_defense_reserved`, `test_diamond_pvp`, `test_career`, `tests.PvpTests`): 59 OK.
- Web: todas as `test:*` e o build passam.
- Navegador, porta 5190, `qa-067-ana`:
  - sem defesa: os três **Desafiar** desativados, com a dica;
  - com "Ataque" na defesa: "Ataque" fora das listas de ataque da Ranked e do Pro Net;
  - deck "Misto" (parte das cartas na defesa): contorno visto na preparação, aviso com os nomes, início desativado.
- Não exercitado na tela: Início e duelo com a defesa ativa, contorno na Coleção (ela mostra a cópia livre), 390 px.

## Reteste

http://127.0.0.1:5190, conta `qa-067-ana`, sem senha, começa sem defesa. Decks: "Deck de teste", "Ataque" e "Misto"
(1 herói e 1 item do "Ataque").

1. Ranked: passar o mouse em **Desafiar**.
2. Pôr "Ataque" na defesa: ele some do deck de ataque na Ranked, no Modo Carreira e no Início.
3. Escolher "Misto" e abrir um desafio: contorno nas duas cartas e início desativado.
4. **Tirar defesa**: "Ataque" volta às listas.

## Ajuste do reteste

Pedido do dono: a dica do **Desafiar** desativado deve aparecer na hora. O `title` do navegador foi trocado por dica em CSS
(`.pvp-challenge[data-tip]:hover`). `test:defense`, `test:manual` e build passam; vista na tela (porta 5190) ao passar o mouse.
