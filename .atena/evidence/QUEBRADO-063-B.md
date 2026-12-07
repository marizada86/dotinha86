# PLAN-DOTA86-063 · Lote B (telas e Manual): item quebrado

Aprovação: "Aprovo o Lote B" (2026-12-06). Implementação local, sem commit e sem publicação. O Lote C (playtest do dono) é o que falta.

## O que muda nas telas

- **Loja e seletor** (Preparar desafio): item cujas cópias livres estão todas quebradas aparece **indisponível**, com "Quebrado: conserte na Oficina · some em 23 h 59 min". Se há cópia boa e cópia quebrada, a loja entrega a boa e conta só as boas. O seletor antigo do editor de Decks deixou de listar item quebrado. O aviso "Quebrado" que permitia escolher saiu (substitui a decisão 3 do B-018).
- **Resultado da partida** (`MatchOutcome`): quando um item quebra, aparece "Quebrou: Phase Boots. O item saiu do deck e tem 24 h para ser consertado na Oficina; depois disso desaparece." (também ao rever a partida; o aviso vem de `rewards.broken`, que agora traz o nome do item).
- **Carta, Coleção e Oficina**: "quebrado · some em 14 h 22 min: repare na Oficina" na carta; "durabilidade 0/4 · some em …" por cópia na Coleção; na Oficina cada linha mostra "quebrado, some em …". A Oficina ordena os quebrados primeiro, o que some antes vem antes, depois os de deck e os mais gastos.
- **Manual** ("Itens: durabilidade" e "Ouro e lojas da partida"): não equipa, sai do deck, vinte e quatro horas para consertar, o prazo aparece nas telas, não vai ao Mercado nem a trocas, pode ser desmontado.
- **Código**: `web/src/brokenItem.js` (prazo e formato, sem React). O servidor continua sendo a autoridade do prazo (`broken_until`).

## Conferências

- `npm run test:broken` (novo): formato do prazo, item sem prazo do servidor, prazo inválido, ordem da Oficina. `test:shop` ganhou: só quebrado = indisponível com o prazo; prazo "some em 3 h"; cópia boa antes da quebrada; seletor antigo não lista quebrado. `test:workshop` foi atualizado para a ordem nova.
- Passam também `test:manual`, `test:guide`, `test:lock`, `test:battle`, `test:opening`, `test:collection`, `test:cards`, `test:account`, `test:trace`, `test:report`, `test:weekly`, `test:achievements` e `test:wheel`, e o build.
- **Falha que já existia, não minha**: `test:sandbox` ("lendário: itens"). Ele espera a durabilidade do meio da faixa antiga; as faixas de durabilidade do diretório de trabalho mudaram (migração `0053_durability_ranges` e `rules.py` alterados fora deste lote). Não mexi nessas regras.
- Navegador com a API real (ambiente isolado, porta 5191, `qa-b017-ana`, migrações 0052 e 0053 aplicadas):
  - A migração de dados rodou com linhas reais: os itens que já estavam quebrados ganharam o prazo de 24 h e saíram dos decks.
  - Oficina: em "Resto da coleção", os quebrados aparecem por prazo ("some em 30 min", "some em 18 h 50 min", "some em 24 h").
  - Loja Secreta: itens só com cópias quebradas indisponíveis, com o prazo; itens com cópia boa seguem selecionáveis, com "Desgaste n/m".
  - Partida na Carreira com a Phase Boots (durabilidade 1) na fila do Início: ela quebrou, saiu do deck (confirmado no servidor) e o resultado mostrou o aviso.
- Não exercitados: 390 px, teclado ponta a ponta, o resultado de uma partida com vários itens quebrando (o texto tem plural, coberto só por leitura), a Coleção em modo detalhe na tela (o prazo vai no mesmo texto da Oficina) e o Decks (o servidor já tira os quebrados dos decks).

## Aceite (Lote C)

Playtest do dono em 2026-12-06 (Oficina, loja, item que quebra na partida, equipar quebrado e sumiço em 24 h): "Tudo passou". Aceito sem ajustes.

## Roteiro do playtest

1. Ambiente em [127.0.0.1:5191](http://127.0.0.1:5191), entrar como `qa-b017-ana`. Os itens quebrados dessa conta têm prazos entre 30 min e 24 h; o prazo de 24 h é o da migração.
2. Oficina → "Resto da coleção": conferir prazo e ordem. Reparar um quebrado: ele volta ao normal e o prazo some.
3. Preparar desafio → Abrir Loja Secreta: quebrados indisponíveis com prazo.
4. Para ver sumir: `docker exec dotinha86-b016-qa-api-1 python manage.py shell -c "from datetime import timedelta; from django.utils import timezone; from game.models import Card; Card.objects.filter(pk=92).update(broken_at=timezone.now()-timedelta(hours=25))"`, abrir a Coleção e conferir que a carta 92 (Null Talisman) sumiu.
5. Para ver quebrar numa partida: pôr um item com 1 de durabilidade na fila de um herói e jogar uma partida; conferir o aviso e que o item saiu do deck.
