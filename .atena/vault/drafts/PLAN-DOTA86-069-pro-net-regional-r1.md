---
id: PLAN-DOTA86-069
title: Carreira com Pro Net regional (detalha o B-019 do PLAN-060)
status: APROVADO r1 (2026-12-07, "Aprovo, faça o Lote A", D1 a D5 como recomendado). Lote A implementado local (CARREIRA-069-A); mudança da 1win na trilha pendente de decisão. Lote B implementado local (CARREIRA-069-B), texto da nota de atualização aguardando o dono. Lotes C (playtest do dono) e D (publicação) pendentes.
base: SPEC-DOTA86-060 B-019, PLAN-DOTA86-056 (trilhas), data/seed/{teams,pros,career_manifest}.json
papéis consultados (execução sequencial no mesmo assistente): Atena, Indiano, Miyazaki
---

# PLAN-DOTA86-069 · Pro Net regional

Pedido do dono (2026-12-07): "O Pro Net já é regional. O jogador escolhe quando vai jogar o modo carreira a primeira vez qual região ele quer jogar. O Pro Net já vai ter times só com jogadores daquela região. Cada região tem um caminho a se trilhar que o jogador pode escolher ir a qualquer momento." Escolhido publicar só depois disto ("Sim, caminho 1").

## Hoje (verificado no código)

- Pro Net único, de 40 desafios, com adversários e cartas emprestadas sorteados entre todos os times de nível `tier1`/`ti` (`career_pronet_bot`, `_pronet_loan_catalog`), inclusive times históricos.
- A região só aparece depois dos 40 desafios, nas trilhas.
- Progresso em `Player.career_progress` (`pro_net_cleared` único; cursores por trilha).
- A versão no ar não tem Pro Net.

## Elenco por região (times de 2026 no catálogo)

Pessoas diferentes por posição. A região é a do time, não a nacionalidade do jogador.

| Região | Times | Pessoas por posição (1 a 5) | Situação |
|---|---|---|---|
| SA | 12 | 16, 14, 14, 16, 17 | suficiente |
| SEA | 10 | 10, 11, 10, 10, 10 | suficiente |
| CN | 9 | 10, 10, 9, 9, 10 | suficiente |
| NA | 4 | 4, 4, 4, 5, 5 | pouca variedade |
| Europa (sem divisão) | 20 | 22, 23, 21, 24, 22 | suficiente se dividida |
| WEU (só os já classificados) | 3 | 4, 3, 3, 3, 3 | pouca variedade |
| EEU (só os já classificados) | 3 | 5, 4, 4, 3, 4 | pouca variedade |

Todas as seis montam um time completo. Contar só os times `tier1`/`ti` (regra atual do sorteio) deixaria SA, SEA e NA com 2 ou 3 pessoas por posição.

**Pesquisa de 2026-12-07** ([CARREIRA-069](../../evidence/CARREIRA-069-TIMES-NA-EUROPA.md), fontes secundárias): classificatórias WEU e EEU dão sub-região a times que já estão no catálogo.

| Região | Times | Pessoas por posição |
|---|---|---|
| WEU | Liquid, Falcons, MOUZ, Nigma, NAVI, Virtus.pro | 6 a 7 |
| EEU | BetBoom, Aurora, Yandex, 1win, Power Rangers, Yellow Submarine, L1, Rune Eaters, MODUS, IC x Insanity | 11 a 12 |

1win muda de WEU (manifesto atual) para EEU. Spirit, PARIVISION, VP.Prodigy, 4ikibamboni, Team Bald, Enjoy e Level UP ficam fora por falta de fonte. NA segue com 4 times; há 3 candidatos fora do catálogo (Ignite, Stormrage, Team Slayers) sem elenco confiável.

## Regras propostas

- **R1.** Na primeira entrada na Carreira, antes de qualquer partida, o jogador escolhe WEU, EEU, CN, SEA, SA ou NA. Substitui o "só depois do deck completo" do B-019.
- **R2.** Adversários e cartas emprestadas do Pro Net saem só dos times de 2026 da região, em todos os níveis. Times históricos ficam fora.
- **R3.** Cada região guarda o próprio progresso do Pro Net e da trilha. A troca é livre, a qualquer momento, pelo nome da região no topo da Carreira.
- **R4.** Terminar o Pro Net de uma região libera o Circuito Amador e a trilha **daquela** região.
- **R5.** O prêmio de primeira vitória de cada desafio do Pro Net é pago uma vez por conta (não seis vezes).
- **R6.** O time "Meu time do Pro Net" é entregue uma vez por conta, com os jogadores da região onde o Pro Net foi concluído.
- **R7.** Contas antigas continuam com o Pro Net dispensado em todas as regiões; só escolhem a região ativa. Sem migração de progresso (o reset de contas está previsto).

## Decisões do dono

- **D1.** Ao mudar para uma região nova, ela começa no Pro Net dela? **Recomendado: sim** (R3, como no B-019).
- **D2.** O Circuito Amador (5 desafios) também vira regional? O B-019 diz que sim. **Recomendado: manter comum nesta entrega**, concluído uma vez por conta; regionalizar depois. WEU e EEU hoje não têm times de nível regional para montá-lo.
- **D3.** WEU e EEU. **Recomendado: usar a divisão da pesquisa acima** (inclui mover 1win para EEU, nos adversários do Pro Net e na trilha). Se o dono souber a sub-região de Spirit e PARIVISION, pode incluí-los.
- **D5.** NA. **Recomendado: abrir com os 4 times atuais** e incluir times novos depois, quando houver elenco confirmado (criar cartas de pro muda baús e coleção).
- **D4.** Prêmios por conta (R5 e R6). **Recomendado: aprovar.**

## Lotes

| Lote | Entrega | Aceite |
|---|---|---|
| A (motor e servidor) | região ativa e progresso por região; adversários e empréstimos por região; escolha obrigatória; prêmios sem repetição | testes: nas 6 regiões os 40 adversários e os empréstimos são só da região; SA → WEU → SA preserva os dois cursores; prêmio não se repete; conta antiga mantém o estado |
| B (telas) | seletor na primeira entrada, troca de região na Carreira, Início, Guia e Manual | conferido no navegador, computador e celular |
| C (playtest do dono) | conta nova e conta antiga | aceite do dono |
| D (publicação) | nota `2026-12-07.5` reescrita, roteiro atualizado, ensaio do banco repetido se houver migração | autorização própria |

Diferença do B-019: ele pedia piloto em SA antes de expandir. Como o elenco das seis já está no catálogo, o Lote A cobre as seis por regra única, e o playtest começa por SA.

## Fora deste plano

Calibração de dificuldade (inclusive WEU acima das demais), classificatórias e TI, temporada nova, arte.

## Riscos

- Em NA, WEU e EEU os 40 desafios repetem muito os mesmos jogadores.
- Força desigual entre regiões, sem calibração.
- A edição regional não muda o Circuito Amador (se D2 for aceita): o texto das telas precisa deixar isso claro.
