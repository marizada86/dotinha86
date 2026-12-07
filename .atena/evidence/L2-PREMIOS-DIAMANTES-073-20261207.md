# L2 do PLAN-DOTA86-073: prêmios em Diamantes (07/12/2026)

Autorização do dono: "Sim, autorizo o L2". Estado: construído e ensaiado no computador. Sem commit, sem publicação, sem
migração, sem dependência nova. Playtest do dono aprovado em 07/12/2026: "Passou, aprovado".

## O que mudou

- Roleta: com `DOTA86_WHEEL_DIAMONDS=1` **e** a Loja VIP ligada, o prêmio que era um mês de Dotinha+ paga 3 Diamantes.
  Mesma chance (5%), mesma espera de 90 dias, mesma exigência do Campeonato Regional. A espera de quem já ganhou o mês
  continua valendo.
- Prêmio mensal: com a Loja VIP ligada, 3 Diamantes, creditados na hora e sem exigir conta Marizverso. Registro antigo
  em Marizetes que ainda aparece no painel pode ser trocado por 3 Diamantes uma vez.
- Métricas: Dotinha+ comprado na Loja VIP conta como "pago".
- Exclusão de conta: Diamante comprado (porta de entrada, fora do teste) conta como registro financeiro. Diamante ganho
  no jogo não conta.
- Telas, Manual e duas notas de atualização: `2026-12-07.8` (Loja VIP, aparece com a loja) e `2026-12-07.9` (Roleta em
  Diamantes, aparece com os dois interruptores).

## Com tudo desligado

Sem a Loja VIP: Roleta dá o mês, prêmio mensal fica como registro em Marizetes, notas escondidas.

## Verificação

- `game/test_diamond_prizes.py` (8 testes): paga uma vez no giro repetido; chances iguais com e sem o interruptor;
  desligado mantém o mês; notas seguem os interruptores; prêmio mensal paga uma vez; registro antigo paga uma vez;
  exclusão de conta; métrica.
- Um teste antigo (`test_missions`, virada do ciclo) passou a esperar o novo comportamento com a Loja VIP ligada.
- Módulos afetados: 122 testes OK (1 pulado). Motor: 269 OK. Web: compilação e todos os `test:*` OK.
- Bateria completa da API: 718 testes OK (1 pulado), nenhuma migração pendente.
- Navegador (dados sintéticos, `127.0.0.1:5195`): roda e tabela com "3 Diamantes" a 5%; um giro forçado no ensaio levou
  o saldo de 8 para 11; depois, aviso de espera até 07/03; Manual e painel de missões com o texto novo. O giro forçado
  foi removido.

## Limites

- Registro mensal antigo fora do mês atual e do anterior não aparece no painel e não é creditado sozinho. O plano espera
  nenhum; conferir `mensal_pendente` na VPS antes de ligar.
- A métrica "pago" não separa Diamante comprado de ganho: quem comprar Dotinha+ só com prêmios também conta.
- O resgate do prêmio mensal em Diamantes só foi testado por teste automático, não no navegador (dezembro é mês de
  transição).
