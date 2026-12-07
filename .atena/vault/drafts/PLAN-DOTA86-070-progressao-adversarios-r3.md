# PLAN-DOTA86-070 r3: estrutura da Carreira e progressão fluida

status: SUBSTITUÍDA pela r4 (2026-12-07): o dono corrigiu a estrutura. Substituía a r2. Nada da progressão foi implementado.

## Pedidos do dono

- "as trilhas de região vão até as classificatórias de cada uma" ("para todas as trilhas").
- "quando o jogador inicia o modo carreira pela primeira vez, ele escolhe uma das regiões (mostra cada região com os times que a compõe). Depois que ele escolhe, aparecem 3 opções, ProNet, EWC e TI. EWC só libera com pelo menos uma trilha de região concluída. TI só libera com EWC concluído."
- EWC e TI são os mesmos para todos.
- Valem os pedidos anteriores de nível e itens (r2).

## Estrutura

1. Primeira entrada: escolher a região, com a **lista completa** dos times de cada uma.
2. Depois, três opções:
   - **Pro Net** (o caminho da região): 40 desafios, Circuito Amador (5) e trilha da região até a classificatória.
   - **EWC** (24): abre com pelo menos uma trilha de região concluída.
   - **TI** (16): abre com o EWC concluído.
3. A "Classificatória Europeia" deixa de ser um evento separado e se divide entre WEU e EEU.
4. A região continua podendo ser trocada, cada uma com o seu avanço.

## Europa

| Trilha | Classificatória (times da região) | Convidados, no fim | Etapas |
|---|---|---|---|
| WEU | MOUZ, NAVI, Virtus.pro, Nigma, Team Bald, VP.Prodigy | Liquid, Falcons | 8 |
| EEU | Rune Eaters, IC x Insanity, MODUS, Power Rangers, Yellow Submarine, L1, PARIVISION, Spirit, 4ikibamboni, Enjoy | Aurora, Yandex, BetBoom, 1win | 14 |

Team Bald, VP.Prodigy, 4ikibamboni e Enjoy não têm região confirmada em fonte; a divisão é recomendação (Team Bald divide jogadores com Dawn Bulls, WEU; 4ikibamboni com Kalmychata, EEU; Enjoy jogou uma aberta EEU; VP.Prodigy sem indício). A 1win vai para a trilha EEU, o que encerra a pendência anterior.

Etapas do caminho: WEU 53, EEU 59, CN 54, SEA 55, SA 57, NA 49; depois EWC 24 e TI 16 para todos.

## Progressão

Regras da r2 (nada diminui dentro de um circuito, item entra um de cada vez, times do mais fraco ao mais forte, sorteio na curva, aceite por simulação).

| Etapas | Nível do pro | Itens completos no time |
|---|---|---|
| Pro Net 1 a 30 | 1 a 7 | 0 |
| Pro Net 31 a 40 | 8 a 12 | 1 a 10 |
| Amador | 13 a 17 | 10 a 14 |
| Trilha da região | 20 (máximo) | 0 na primeira metade, subindo até 10 |
| EWC | 20 | 8 a 18 |
| TI | 20 | 18 a 30 |

Curva alvo, ajustada pela medição (`CARREIRA-070-JOGADOR.md`): o jogador chega às trilhas com poder perto de 920, 15 itens e pros Raros nível 5.

| Trecho | Vitória esperada |
|---|---|
| Pro Net e Amador | 95% a 60% |
| Começo da trilha | cerca de 60% com o deck de chegada |
| Resto da trilha | 60% a 45% com o deck já evoluído (pede repetir etapas e abrir baús) |
| EWC e TI | 65% a 35%, de deck Rara nv10 a deck completo |

## Lotes

1. Corrigir o desgaste no Amador.
2. Estrutura: classificatórias nas trilhas da Europa, EWC e TI com os novos bloqueios, tela de região e das três opções, Manual e Guia.
3. Progressão do Pro Net e Amador.
4. Progressão das trilhas, EWC e TI.
5. Playtest do dono e publicação.

## Decisões do dono

- D1: Amador e trilha ficam dentro da opção "Pro Net". Recomendação: sim.
- D2: divisão da Europa da tabela, com os convidados no fim. Recomendação: sim.
- D3: do meio da trilha em diante o jogador precisa evoluir o deck repetindo etapas. Recomendação: aceitar e conferir no playtest.

## Fora deste plano

NA continua com 4 etapas na trilha.
