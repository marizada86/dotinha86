---
id: FUNDADOR-r1
spec: SPEC-DOTA86-034
data: 2026-12-03
verificação: feita pelo mesmo assistente que implementou (não é revisão independente)
---

# F-001 · Pacote Fundador (desligado)

## Entregue
`api/game/founder.py`, comando `grant_founder` (e `--revoke`), migração `0028`, faixa no Início e na Loja, modal do Pix,
selo no cartão da conta e na Ranked, título, parágrafo no Manual só com o anúncio aberto, QR extraído do PDF do banco.

## Verificado
- API: testes do Fundador e do Manual, 7 OK. Rodada completa anterior à edição do B-008b: 380, com 1 falha do próprio
  lote (rota do Manual), corrigida e coberta pelos 7 acima.
- `npm run test:*` (11) OK na árvore.
- Antes do commit, na cópia exata do que foi commitado (sem o B-008b): API 380 OK (1 pulado), motor 203 OK,
  `test:manual` OK.
- Tela, site isolado: faixa a 1440 e 390 px (71 px no celular); modal sem rolagem lateral, foco dentro, QR carregado,
  `mailto` com o nick, Esc fecha; depois da liberação a faixa some e o selo aparece.

## Não coberto
- Botões de copiar (área de transferência) e QR lido por app de banco; selo na lista da Ranked; Loja a 390 px.
- Volta para imagem antiga sobre a `0028`. VPS.

## Decisões minhas a confirmar
- Vagas de deck ficam fora da "Bancada completa" (são repetíveis). Melhorias futuras não entram sozinhas.
- O título Fundador não aparece na lista de títulos das Conquistas: quem trocar não volta a ele pela tela (o selo fica).
- Antes de ligar seguem G1 a G4 do PLAN-033.

## Pix novo (2026-12-03, sem commit)
O dono mandou um código novo e o PDF do banco. Valor R$ 29,90, mesma chave e recebedor, identificador
`Dotinha86fundador`; CRC `EE9F` confere (bytes em UTF-8). Trocados o padrão de `DOTA86_FOUNDER_PIX` e o QR (extraído do
PDF). `game.test_founder`: 5 OK. **Falta** ler o QR e colar o código num app de banco; o texto do Pix tem acentos.
Conferido pelo dono no mesmo dia: "testei o qrcode e o código do pix, tudo funcionando".

## Só para playtesters na fase de teste (2026-12-03, sem commit; PLAN-033 §9)
`game.test_founder` 6 OK, `test:manual` OK. No local, ligado só para a conferência e desligado em seguida: a 390 px a
conta playtester vê a faixa (71 px) e a modal com a frase da fase de teste e o QR; sem rolagem lateral. A conta comum
foi conferida só por teste automático.

Depois, no mesmo dia: a promessa de manter o Fundador foi trocada pelo aviso de que contas playtester não recebem o
pacote (pagamento só como ajuda ao lançamento); Manual sem o parágrafo nesta fase. A modal com o texto novo **não foi
revista na tela**.

## Ligado no local (2026-12-03, "sim, aplique, e ligue o anuncio dele")
`.env` local (fora do git): `DOTA86_FOUNDER_ON=1`, `DOTA86_FOUNDER_UNTIL=2027-01-02`. Faixa vista no Início com conta
playtester e a nota 2026-12-03.1. API 386 OK (1 pulado), motor 204 OK. **Não** ligado no dota86-dev.

## Ligado no dota86-dev (2026-12-03, pelo dono)
`DOTA86_FOUNDER_ON=1` e `DOTA86_FOUNDER_UNTIL=2027-01-02` em `secrets/api.env`; `printenv` no contêiner confirma. De
fora: site e `/api/health` 200, QR publicado com 32728 bytes (o novo). **Não conferido** com conta logada: faixa, modal,
QR no app do banco a partir do site e que conta comum não vê.
