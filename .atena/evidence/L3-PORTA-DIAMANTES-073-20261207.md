# L3 · Porta de entrada dos Diamantes (PLAN-DOTA86-073) · 2026-12-07

Autorização do dono: "Autorizo o L3" (construção) e "Sim, autorizo" (commit e pacote, com a suíte passando).
Sem push, publicação, migração ou dependência nova.

## O que mudou

- `api/game/diamond_gate.py`: porta aberta só com `DOTA86_DIAMOND_SOURCE=marizetes` **e** Loja VIP ligada (trava
  acrescentada nesta construção, para ninguém converter sem ter onde gastar). `DOTA86_DIAMOND_ACCEPT_TEST` (padrão
  desligado) aceita o atestado `sandbox`; `paid` sempre.
- `wallet.py`: fim da restrição a `LOCAL`; crédito na carteira que a Loja VIP lê; porta fechada não cobra, mas entrega o
  que já foi cobrado; `invalid_product` da Central vira "conversão indisponível".
- Métricas: `conversion_intents`, `conversion_delivered`, `conversion_void` (anuladas e estornadas),
  `conversion_diamonds`; as três antigas deixam de contar conversões.
- `manage.py diamond_export`: saldos, lançamentos e recibos, sem dados de conta.
- Tela: bloco "Converter Marizetes em Diamantes" (adiantado do L4) e atalhos na Loja VIP.
- Correção de erro anterior: a tela Dotinha+ ficava em branco com a Loja VIP ligada (`data.products` vazio). Teria
  aparecido na onda 6.
- `.env.central.example` (fora do git, só neste computador): as duas variáveis.

## Verificado

- Módulos afetados da API: 107 testes OK, 1 pulado; sem migração pendente. Suíte completa: 705 testes, OK, 1 pulado.
- Web: build e os `npm run test:*` sem falhas.
- Ensaio no navegador contra o `provedor-ensaio.mjs` do site (dados sintéticos), com delegação simulada:
  converter 7 (100 → 93, 7 Diamantes); falta de saldo na Loja VIP leva a "Converter Marizetes"; resposta perdida depois
  da cobrança de 2 e retomada (um só débito, 9 Diamantes); Central com a conversão desligada mostra "Nada foi cobrado".
  Exportação: saldo 9, igual aos lançamentos.

## Não testado

- Login real e a Central publicada; ambiente `paid`; o worker em separado (coberto por teste de `reconcile`).
- Compra efetivada na Loja VIP com Diamantes convertidos (coberta pelos testes, não pelo navegador).

## Antes de publicar ou ligar

- Conferir na VPS se o worker recebe `DOTA86_DIAMOND_ACCEPT_TEST` (mesmo `secrets/api.env` da API).
- Não ligar a conversão na Central antes da Loja VIP completa e ligada (L1, ondas 5 e 6).
- Textos do Manual e nota de atualização ficam para o L4 / ativação: com a porta fechada o jogador não vê o bloco.

## Playtest do dono

Pendente.

## Central ligada antes da hora (aviso do site, 2026-12-07 21:43 UTC)

`MZ_DOTA86_DIAMONDS=1` na Central, antes do passo 4. Conferido no código publicado (`a9d9077`, `wallet.py`): a conversão
é recusada fora de `LOCAL` antes de qualquer chamada à Central, e a fila também a recusa. Sem efeito para o jogador.
Recomendação: desligar até a Loja VIP estar publicada e ligada. Decisão do dono: pendente.
