# B-010b · Perfil básico e ajustes do Início (SPEC-DOTA86-039, 2026-12-03)

Feito e conferido pelo mesmo assistente (não é revisão independente). Sem commit.

## B-010b
`GET /api/profile` (e-mail mascarado), página `#/perfil` (nick, título, selo, plano, e-mail, sair), o cartão da conta no
menu abre o Perfil. Perfil público, vitrine, amigos e objetivos fora (F6).
- API 394 OK (1 pulado); 11 `npm run test:*` OK.
- Tela a 1440 e 390 px com conta de teste e e-mail fictício: dados certos, troca de nick abre, sair volta ao login, sem
  rolagem lateral, alvos de 40 px.

## Pedidos do dono no mesmo dia
- Quadro "Avisos" sempre como primeiro campo abaixo do nome (muda a SPEC-039, que escondia a seção sem aviso).
- Pacote Fundador como aviso fixado dentro do quadro, sem "Entendi"; na Loja continua a faixa.
- "Entendi" à direita nos avisos e na nota de patch.
Conferido a 1440 e 390 px com conta playtester; a modal abre a partir do quadro; "Entendi" tira o aviso.
`test:guide`, `test:manual` e `test:account` repetidos depois: OK.

## Não verificado
Teclado, leitor de tela, contraste medido, conta federada de verdade, quadro de uma conta que não vê o Fundador e sem
avisos (mostra "Nenhum aviso novo.", não visto na tela).
