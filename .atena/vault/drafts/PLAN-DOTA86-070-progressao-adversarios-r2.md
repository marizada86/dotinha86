# PLAN-DOTA86-070 r2: progressão fluida dos adversários

status: SUBSTITUÍDA pela r3 (2026-12-07). Substituía a r1. A aprovação dada à r1 ("Sim, implemente") foi interrompida pelo dono antes de qualquer mudança no código.

Papéis: Atena (plano) e Miyazaki (design de jogo), em sequência pelo mesmo assistente.

## Objetivo

Regras do dono: até as classificatórias os times sobem de nível; das classificatórias em diante, tudo no máximo; no começo só alguns heróis têm build e a quantidade de itens cresce. Pedido: progressão fluida.

## O que foi medido (motor local)

Simulação de 60 partidas por caso, com decks de referência de `tools/pve_sim.py` e dois times de SA.

| Adversário (nível máximo) | Jogador novo | Deck do 3º dia | Comum completo | Rara nv10 | Tudo no máximo |
|---|---|---|---|---|---|
| time fraco, sem itens | 35% | 53% | 87% | 97% | 98% |
| time fraco, 2 itens por herói | 7% | 10% | 47% | 95% | 98% |
| time forte, sem itens | 0% | 5% | 18% | 77% | 95% |
| time forte, 6 itens por herói | 0% | 0% | 0% | 5% | 38% |

1. **O número de poder não prevê vitória sozinho:** conta itens da lista que podem nem ser comprados. A curva precisa ser medida por simulação.
2. **Item é a alavanca mais forte.** Nível pesa pouco; raridade e item completo pesam muito.
3. **A diferença entre times é maior que um degrau de item.** Sem ordenar os times, não há curva fluida.
4. Tudo no máximo é vencível com um deck Comum completo contra os times fracos; contra os fortes pede cartas Raras.

## Desenho

### Regras de fluidez

- Nível, raridade e itens nunca diminuem dentro de um circuito.
- Item entra de um em um (um herói por vez), não nos cinco de uma vez.
- Em cada trilha os times são ordenados do mais fraco ao mais forte, medido por simulação.
- Bots do Pro Net: escolher, entre vários sorteios, o que cai na curva (fica gravado em arquivo, sempre igual para todos).

### Escada

"Itens" = itens completos somados no time (0 a 30). Os heróis com build começam pelas posições 1, 2 e 3.

| Etapas | Nível do pro | Raridade | Itens no time |
|---|---|---|---|
| Pro Net 1 a 10 | 1 | Comum | 0 |
| Pro Net 11 a 20 | 1 a 3 | Comum | 0 |
| Pro Net 21 a 30 | 4 a 7 | Comum | 0 |
| Pro Net 31 a 40 | 8 a 12 | Comum | 1 a 10, um a mais por etapa |
| Amador 1 a 5 | 13 a 17 | Comum, passando a Rara | 10 a 14 |
| Trilhas regionais | 20 | máxima | reinicia em 0 a 5 e cresce até 10 a 15 |
| Classificatória europeia, TI, EWC | 20 | máxima | de 10 a 20; as duas últimas do TI com até 30 |

O reinício dos itens nas trilhas compensa o salto para o nível máximo.

### Curva alvo (vitória do deck esperado naquele ponto)

| Trecho | Deck de referência | Do primeiro ao último |
|---|---|---|
| Pro Net | jogador novo | 95% a 75% |
| Amador | deck do 3º dia | 80% a 60% |
| Trilhas | Comum completo | 75% a 45% |
| Finais | Rara nv10 a tudo no máximo | 70% a 40% |

Aceite: entre etapas vizinhas a taxa não muda mais que 15 pontos e não sobe mais que 5.

## Lotes

1. **Medir o jogador:** conferir com a economia se, ao fim do Amador, um jogador tem mesmo um deck Comum completo. Se não tiver, ajustar a curva alvo antes de seguir.
2. **Pro Net e Amador:** níveis, itens um a um e sorteio na curva, nas 6 regiões.
3. **Trilhas e finais:** nível máximo, ordem dos times e itens; refazer `career_balance.json` e o validador.
4. **Tela e Manual:** mostrar nível e itens do adversário.
5. **Playtest do dono** (SA, do começo ao fim das trilhas) e então publicação (Lote D do PLAN-069).

## Fora deste plano, recomendado depois

- WEU e EEU têm 3 etapas e NA tem 4: não dá para fazer curva suave. Aumentar para 8 a 10 com times do Pro Net exige elencos com posições confirmadas. Junta-se à decisão pendente sobre a 1win.

## Decisões do dono

- D1: itens reiniciam baixo na entrada das trilhas. Recomendação: sim.
- D2: times ordenados por força dentro da trilha, mesmo que mude a ordem atual. Recomendação: sim.
- D3: trilhas curtas ficam para depois. Recomendação: sim, depois do playtest.
- D4: entra antes de publicar. Recomendação: sim.

## Limites

Amostra pequena, só dois times de SA e decks de referência gerados. As faixas são ponto de partida; a calibração por etapa sai dos lotes 2 e 3.
