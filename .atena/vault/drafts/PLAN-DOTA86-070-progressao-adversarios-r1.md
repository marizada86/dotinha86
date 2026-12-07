# PLAN-DOTA86-070 r1: progressão dos adversários da Carreira

status: SUBSTITUÍDA pela r2 (2026-12-07). Nada implementado.

## Pedido do dono

"faltou colocar os leveis das cartas na progressão. Até as classificatórias, os times vão upandos uas cartas. A partir das classificatórias, todas as cartas e time são level máximo." / "no início os times fazerem build só em alguns heróis, e irem aumentando a quantidade de itens comprados"

## Como está hoje (motor local)

| Etapas | Nível do pro | Raridade | Itens |
|---|---|---|---|
| Pro Net 1 a 30 | 1 | Comum | nenhum |
| Pro Net 31 a 40 | 1 | Comum | os cinco heróis juntos: inicial no 31, +Mid no 34, +Late no 37 |
| Amador 1 a 5 | 1 | Comum | os cinco heróis, de 5 a 25 itens |
| Trilhas e finais | 1 a 20, sobe e desce | Comum a Épica, sobe e desce | 0 a 25, sobe e desce |

O sobe e desce das trilhas vem do arquivo de balanceamento, que escolhe nível, raridade e itens para acertar um poder alvo.

## Termos

- Nível (1 a 20) só existe no pro. Herói e carta de time têm raridade. "Level máximo" = pro nível 20; pro, herói e carta de time na raridade que dá 100% de potencial.
- "A partir das classificatórias" = trilhas regionais e finais (nas trilhas WEU/EEU, que são convites, vale o mesmo).

## Proposta

Nível do pro do adversário:

| Etapas | Nível |
|---|---|
| Pro Net 1 a 10 | 1 |
| Pro Net 11 a 20 | 2 a 4 |
| Pro Net 21 a 30 | 5 a 9 |
| Pro Net 31 a 40 | 9 a 13 |
| Amador 1 a 5 | 14, 15, 16, 18, 19 |
| Trilhas e finais | 20 |

A raridade do pro do adversário sobe quando o nível pedir (Comum abaixo do requisito para no 15).

Itens:

| Etapas | Heróis com build | Itens por herói com build |
|---|---|---|
| Pro Net 1 a 30 | nenhum | 0 |
| Pro Net 31-32 / 33-34 / 35-36 / 37-38 / 39-40 | 1 / 2 / 3 / 4 / 5 | 1 inicial; +1 Mid a partir do 35; +1 Late a partir do 38 |
| Amador 1 a 5 | 5 | de 2 a 3 |
| Trilhas | 5 | cresce de 2 na primeira etapa a 4 na última |
| Finais | 5 | cresce de 4 a 6 |

Os primeiros heróis com build são os de farm (posições 1, 2, 3), depois 4 e 5. Dentro de uma trilha a quantidade nunca diminui.

## Efeito no poder (estimativa)

Trilhas com tudo no máximo: de cerca de 890 a 1.140 sem itens e 1.050 a 1.380 com 2 itens por herói. Hoje começam entre 735 e 825 e terminam entre 865 e 1.071. As finais chegam a cerca de 1.900 com 6 itens (hoje 1.261).

Risco: um salto grande entre o fim do Amador e o começo das trilhas. Pro Comum do jogador não sobe de nível; para acompanhar ele precisa de cartas Raras ou melhores. Sem calibração agora, por decisão anterior do dono; conferir no playtest.

## Trabalho

1. Motor: nível, raridade e itens por etapa no Pro Net, Amador, trilhas e finais.
2. Substituir o poder alvo de `career_balance.json` pela regra acima e ajustar o validador (poder não decrescente dentro da trilha).
3. Tela mostra o nível do adversário; Manual.
4. Testes e evidência. Entra antes da publicação (Lote D do PLAN-069).

## Decisões do dono

- D1: as faixas de nível acima. Recomendação: aprovar.
- D2: itens no Pro Net só a partir do 31, mantendo os blocos já aprovados, ou já desde o começo. Recomendação: a partir do 31.
- D3: entra antes de publicar. Recomendação: sim, porque muda a dificuldade que os jogadores vão encontrar.
