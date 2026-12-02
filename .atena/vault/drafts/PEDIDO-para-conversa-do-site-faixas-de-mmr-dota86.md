# Pedido para a conversa do site: faixas de ranking do Dota86 com o MMR

Rascunho para o dono colar na conversa do site (decisão D6 da SPEC-DOTA86-019). **Nada foi enviado.** O MMR ainda não está
no jogo; esta combinação precisa estar pronta antes do pacote que o ligar.

> O Dota86 vai trocar a pontuação da Ranked (Elo, começo em 1000) por um MMR (começo em 2000). As faixas atuais de
> `rating_buckets` no contrato `metrics/v1` (`lt900`, `900_999`, `1000_1099`, `1100_1199`, `gte1200`) deixam de fazer sentido.
>
> **Proposta:** acrescentar a chave `mmr_buckets` (mapa por segmento, com a mesma supressão e `_suppressed`), com as chaves
> `calibrating`, `arauto`, `guardiao`, `cruzado`, `arconte`, `lenda`, `ancestral`, `divino` e `imortal`. A partir do mesmo
> pacote, `rating_buckets` sai `null`.
>
> **Preciso saber:**
> 1. Pode ser chave nova dentro de `schema_version` 1, ou o contrato pede revisão (r2)?
> 2. `rating_buckets: null` é aceito pelo coletor?
> 3. O catálogo do painel (`catalog.md`, Dota86) precisa ser atualizado por vocês antes da janela do Dota86?
>
> Os dias antigos continuam com `rating_buckets`; não há conversão entre as duas escalas.
