# B-001 · Trocas, Leilão e Chat

Data: 04/12/2026. Base conferida: `59c1405`. Escopo executado: especificação e simulação de cenários, sob PLAN-DOTA86-054 r3. Regras finais de piloto e esboços por largura estão na [SPEC-DOTA86-054](../specs/SPEC-DOTA86-054/spec.md).

## Simulação de preços e saldos

Usados os valores de [economy.py](../../engine/dota86/economy.py): 30 Pontos por vitória base, 10 por derrota, 60 por baú comum, 30 por carta avulsa quando elegível e kit inicial de 160 Pontos. Número de partidas abaixo considera só a recompensa base, sem saldo anterior, multiplicadores ou redução após o limite. Trata-se de teste de cenário e de consistência de saldos. A demanda real e a concentração dos lances ficam para o piloto.

| Piso | Taxa inteira | Líquido | Vitórias base | Derrotas base |
| ---: | ---: | ---: | ---: | ---: |
| 40 | 2 | 38 | 2 | 4 |
| 60 | 3 | 57 | 2 | 6 |
| 120 | 6 | 114 | 4 | 12 |
| 270 | 14 | 256 | 9 | 27 |

- O piso comum fica 10 Pontos acima da avulsa elegível. Para uma Comum disponível na Loja, o jogador pode optar pela Loja. O leilão tem mais potencial para exemplares sem disponibilidade direta. Com o kit de 160 Pontos, o jogador consegue cobrir cada um dos três primeiros pisos individualmente. A Lendária exige Pontos adicionais.
- Taxa inteira usa `floor((5 × preço + 99) / 100)`. A 41 Pontos, resulta em taxa 3 e líquido 38. A 79, resulta em taxa 4 e líquido 75. A 81, resulta em taxa 5 e líquido 76. A taxa efetiva supera 5% quando o percentual resulta em uma fração de Ponto que precisa ser arredondada. Mostrar o líquido na interface.
- Simulação de cobertura e liquidação: A e B começam com 100 Pontos cada, e o vendedor começa com 10. A lança 40 e fica com 60 disponíveis. B cobre com 41, fica com 59 disponíveis e A volta a 100. Ao liquidar, o vendedor fica com 48. A soma disponível mais a reserva é 210 até a liquidação e 207 após a taxa de 3.
- Simulação de prazo: leilão com fim inicial no minuto 1.440. Um lance no minuto 1.439 leva o fim ao minuto 1.441. Lances sucessivos de duas contas atingem o teto no minuto 1.450. Um lance posterior pode entrar até antes desse teto, sem prorrogá-lo.
- Valor de equivalência em Trocas usa `DISMANTLE` como referência relativa. Três Comuns somam 30 e satisfazem a equivalência para pedir uma Rara. Duas Comuns somam 20 e ficam abaixo. O cálculo independe do saldo das contas.

## Estado de aceite

- Escopo documental do B-001 concluído, com moderação privada proposta conforme [DEPLOY.md](../../DEPLOY.md). Acesso no piloto depende da implementação e conferência com o dono.
- O playtest M1.4 segue sem execução registrada no [HANDOFF](../HANDOFF.md). B-002 e B-003 dependem desse playtest, além da aprovação do respectivo lote. B-004 depende da validação do núcleo e da economia.
