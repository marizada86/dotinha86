# PLAN-DOTA86-075 · Adendo E2: pressão em várias trilhas e torres do ancient · r1 (RASCUNHO)

Estende o lote E (barracas) do [PLAN-075 r4](PLAN-DOTA86-075-combate-itens-barracas-fases-r4.md). Pedido do dono (2026-12-08).
Tudo atrás de `COMBAT_V2`; números **provisórios, sem calibrar**. Nada aqui foi implementado.
Estado: **D1 a D8 aprovadas pelo dono em 2026-12-08 ("Recomendações aprovadas", todas as ★)**. Os lotes E2-a a E2-d
ainda **não foram liberados**: cada um pede "Libera o lote ...", e este adendo só começa depois do commit do lote E.

## 1. O que você pediu

1. O atacante não pode só derrubar uma barraca e ir direto ao trono: precisa pressionar outras trilhas.
2. Duas torres no ancient, que também são high-ground para a defesa. Elas dão dano nos heróis inimigos que lutam perto delas,
   um por vez, com dano alto enquanto têm high-ground. Os mega creeps tiram o high-ground dessas torres, e por isso a melhor
   decisão é levar as três barracas.

## 2. Como o código funciona hoje (conferido em `fights.py`)

- Cada confronto sorteia uma trilha. Quem tem mais vivos empurra: com 3 ou mais de vantagem, ou com o time inimigo morto
  ("ace"), o ataque vai para `open_lane`, a trilha em que o inimigo tem menos vida de torre e barraca.
- Resultado: depois da primeira barraca, o ataque continua na trilha já aberta. O trono só exige a barraca **dessa** trilha
  (`push`). Por isso os mega creeps nunca aparecem (0 em 4.000 partidas, evidência do lote E).
- `NEXT_BARRACKS_CHANCE = 0,5` já tenta desviar o ataque, mas o trono nunca deixa de aceitar a trilha aberta, e a defesa
  não tem incentivo nem custo para isso.
- High-ground atual (adendo do lote E): barraca de pé com torres caídas, dano 0,75 e peso 1,15 na luta. Não há nada no ancient.

## 3. Proposta (resumo)

```
 T1 → T2 → T3 → BARRACA (1 por trilha)  ┐
 (3 trilhas)                            ├─►  TORRES DO ANCIENT (2, compartilhadas)  →  TRONO
                                        ┘
 High-ground da defesa no ancient: ATIVO enquanto sobrar ao menos 1 barraca do defensor
 Mega creeps (3 barracas caídas): high-ground INATIVO, torres fracas e vulneráveis
```

### 3.1 Estados do high-ground do ancient

| Estado | Condição | Torres do ancient | Peso na luta de quem defende | Dano que as torres sofrem |
|---|---|---|---|---|
| **Alto** | defensor tem 1 ou 2 barracas de pé | atiram forte | 1,15 | ×0,5 |
| **Baixo (mega)** | as três barracas caídas | atiram fraco | 1,0 | ×1,0 |

Assim, com uma ou duas barracas caídas o ancient continua uma fortaleza. Só os mega creeps a abrem. O caminho
mais curto para vencer passa pelas **três** barracas, mas ainda é possível vencer com menos, a um custo alto.

### 3.2 Torres do ancient

- Duas por lado, com vida própria (chute: 6 cada, como a T3), compartilhadas pelas três trilhas.
- Elas só levam dano depois que **alguma** barraca do defensor cair (o mesmo requisito de hoje para o trono).
- O trono exige as **duas** torres caídas, além de uma barraca caída (ou o time inimigo morto no mid, como já é).
- Quando uma torre cai, sai do replay como estrutura (`A1`, `A2`), com ouro pelo abate igual ao de uma torre (a definir no D7).

### 3.3 O tiro das torres ("1 por vez")

Num confronto em que **quem ataca** está perto do ancient, cada torre viva do defensor dá **um tiro por rodada de abate**,
em **um** herói atacante (sorteado com peso inverso ao poder, como a vítima de um abate). Cada tiro tem uma chance de abater:

| Estado | Chance de abate por tiro (chute) |
|---|---|
| Alto (D4) | 35% |
| Baixo, mega | 10% |

Duas torres vivas dão até dois tiros por rodada, em alvos diferentes. Uma torre caída não atira. O abate da torre conta
como morte para o atacante (respawn normal), não dá abate nem ouro de herói a ninguém, e entra na lista de abates como "Torre".

**Quando um confronto é "perto do ancient":** quando o defensor já perdeu a barraca da trilha do confronto, ou quando o
ataque vem do push grande ao ancient. Antes disso, vale só o high-ground da barraca (adendo do lote E).

### 3.4 Atacar outras trilhas

| Regra | O que muda |
|---|---|
| M1 | Cada barraca caída deixa o trono ainda **protegido**: o dano que o ataque faz no ancient (torres e trono) é multiplicado por **n/3**, em que n é o número de barracas inimigas caídas (1 → 0,33, 2 → 0,67, 3 → 1,0). |
| M2 | O push grande (vantagem ≥ 3 ou ace) com alguma barraca caída vai **sempre** para a trilha com barraca ainda de pé, escolhendo a mais fraca. O sorteio de 50% sai. |
| M3 | Quando as três barracas caíram, o push vai ao ancient e ao trono, com +25% (como o mega de hoje). |
| M4 | Super creeps (1 ou 2 barracas): a onda bate nas torres do ancient, não direto no trono, e só quando o atacante não tem menos vivos. Mega creeps: batem no ancient sem condição. |

Efeito: ficar numa trilha só é lento (×0,33). Para o ancient cair rápido o time precisa tomar as outras duas barracas,
e durante isso a defesa tem a chance de virar com o high-ground e as torres.

## 4. Exemplo prático (minuto 38)

1. O time A derruba a barraca de cima. O ancient de B continua em **alto**. As torres atiram forte e o dano em B vale ×0,33.
2. Em vez de insistir, o motor manda o push grande para o meio ou para baixo (M2). A luta na trilha com barraca de pé tem
   high-ground de B (peso 1,15, dano na barraca ×0,75).
3. Cai a segunda barraca. O dano no ancient passa a ×0,67, mas as torres ainda atiram forte. Cada confronto perto delas custa mortes a A.
4. Cai a terceira barraca, e os mega creeps começam: as torres passam a atirar fraco (10%), o dano vira ×1,0 e o push +25%.
   As torres e o trono caem rápido. A teria derrubado o trono antes se tivesse ido direto às três barracas.

## 5. Decisões (você escolhe; ★ = recomendada)

| # | Decisão | Opções | Recomendação |
|---|---|---|---|
| D1 | Como forçar as outras trilhas | ★ multiplicador n/3 no ancient + push sempre na trilha com barraca de pé (M1+M2) · só M2 · exigir 2 barracas para o trono | ★ M1+M2: mexe pouco, sem regra de bloqueio e com efeito mensurável |
| D2 | Torres do ancient | ★ 2 torres compartilhadas, 6 de vida · 2 por trilha (6 no total) | ★ 2 compartilhadas, como você pediu |
| D3 | O trono exige | ★ as duas torres caídas · só uma | ★ as duas |
| D4 | Como é o "dano alto" das torres | ★ tiro com chance de abate (35% / 10%) · dano em pontos de vida do herói (usa `hero_hp`) | ★ chance de abate: encaixa no motor atual, que não tem vida de herói por luta |
| D5 | Quem a torre atinge | ★ 1 herói por tiro, sorteado pelo menor poder · o mais forte | ★ menor poder, igual às vítimas de hoje; o carry forte não some em um tiro |
| D6 | O que os mega creeps tiram | ★ high-ground inteiro (tiro 10%, peso 1,0, dano ×1,0) · só o tiro | ★ inteiro, como você pediu |
| D7 | Ouro e XP das torres do ancient | ★ ouro de torre (225 por herói, como a barraca) · nenhum | ★ pagar, para a defesa ter o que perder |
| D8 | Mega creeps com trono na mira | ★ o push passa a ir ao ancient com +25% · também reduzir a vida do trono | ★ só o +25% já existente |

## 6. Lotes (cada um com playtest curto seu e commit só com a sua autorização)

| Lote | Entrega | Prova |
|---|---|---|
| **E2-a** Ancient e multitrilha | estrutura das duas torres, trono exige as duas, M1 a M4, replay e `swap_sides` | testes por regra; toda partida termina; replay antigo abre |
| **E2-b** High-ground e tiro | estado alto/baixo, tiro das torres no confronto, mega tira o high-ground | um teste por regra, inclusive com a chave desligada igual ao commit anterior |
| **E2-c** Telas | minimapa, log, frase do confronto, resumo (torres do ancient, tiro, high-ground, E14 do lote E) | `test:battle` e playtest |
| **E2-d** Medição | 1.500 partidas: mediana, p95, máximo, quantas chegam aos mega creeps, quem vence, termina no super-late | relatório de evidência, **sem calibrar** |

Ordem: E2-a, E2-b, E2-c, E2-d. O lote F (counters) continua depois, com a lista de counters corrigida por você.

## 7. Riscos

- **Partidas mais longas.** O máximo já subiu de 65 para 72 min com o high-ground da barraca. Medir no E2-d. Se passar
  de ~75 min, o relógio de escalada (`FIGHT_ESCALATE_AT`) e o `FIGHT_FORCE_AT` já seguram, mas é preciso conferir que toda
  partida termina (E9).
- **Defesa forte demais.** Tiro + peso 1,15 + dano ×0,5 empilham. Se o atacante nunca vencer, relaxar um dos três, e isso
  fica para depois da medição (sem calibrar agora).
- **Mega creeps raros mesmo assim.** Se o M2 não bastar, o próximo passo é obrigar a escolha de alvo por pontuação (D1, 3ª opção).
- **Formato do replay.** Nova estrutura `A1`/`A2` e evento de tiro mexem em `replay_view.py`, `timeline.js`, `BattleMap.jsx`,
  `MatchStats.jsx` e `check_battle.mjs`. Esses arquivos já têm edição local não commitada do lote E, então este adendo deve vir
  **depois do commit do lote E**.
- **Interação com o PLAN-074** (outra conversa, telas de combate): conferir antes de editar os mesmos arquivos.
- A chance de vitória estimada (lote J) não conhece ancient nem tiro.

## 8. Fora do escopo

Calibração, buyback, deny, Roshan, backdoor, habilidades de herói, publicação.

## 9. Próximo passo recomendado

1. Você responde D1 a D8 (ou diz "recomendações aprovadas").
2. Você faz o playtest do lote E (com o high-ground da barraca) e autoriza o commit dele.
3. Eu escrevo a spec do E2-a e implemento.
