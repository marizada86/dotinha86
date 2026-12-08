# PLAN-DOTA86-073 · onda 7a (Roleta paga Diamantes) · preparação

Data: 2026-12-08. Pedido do dono: "Sim, prepare a 7a". **Preparada; nada ligado.**

## Comando
`.atena/generated/reset-dev/roleta-diamantes-dota86-dev.sh` (ver|on|off), sha256
`76b6961a4b2bdead99efea860732a538170abe46461c4acb60041cc37abf72bb`.
Muda só `DOTA86_WHEEL_DIAMONDS` em `secrets/api.env`, com cópia antes, e recria só a api. Recusa se: versão sem L2,
Loja VIP ou Roleta desligada, modo de teste da loja ligado ou porta dos Diamantes aberta.

## Ensaio
- Consultas do script rodadas no ensaio local (código real): todas responderam.
- Com Docker falso: ver, ligar, ligar de novo, desligar; falha após mudar (volta a cópia); recusas sem loja, sem
  Roleta, porta aberta e versão antiga. Nenhum segredo impresso.

## Efeito (plano, tabela das ondas)
3 Diamantes na roda no lugar de 1 mês de Dotinha+; até ~12 por jogador por ano. Depois de ligada, a Loja VIP não
deve ser desligada. `off` volta o mês de Dotinha+; Diamantes ganhos ficam.

## Leitura na VPS (pelo dono, 10:35 UTC)
`PASS leitura`: api em `fa4e6f51f24c`, Loja VIP, Patrocínio e Roleta ligados, porta dos Diamantes fechada,
0 lançamentos e compras de Diamante, Roleta paga Diamantes: False.

## Ligada (pelo dono, 10:36 UTC)
`PASS Roleta em Diamantes on`: `DOTA86_WHEEL_DIAMONDS=1`, demais interruptores iguais, só a api recriada; cópia
`secrets/api.env.pre-roleta-diamantes-20261208T103629Z`. A partir de agora a Loja VIP não deve ser desligada.

Observação: `loja-vip-dota86-dev.sh` (onda 6) agora recusa inclusive `ver`, porque a Roleta em Diamantes está ligada.
Para ler o estado, usar `roleta-diamantes-dota86-dev.sh ver`.

Telas conferidas pelo dono: "Sim, tudo certo".
