# PLAN-DOTA86-075 · Adendo E3: farm na tela, last hits subindo e mega creeps visíveis · r1 (RASCUNHO)

Estende o PLAN-075 r4 (§4 ouro e last hits) e o adendo E2. Pedido do dono (2026-12-08). Atrás de `COMBAT_V2`;
números provisórios, sem calibrar. Nada aqui foi implementado. Estado: **aguardando D1 a D7** (★ = recomendada).

## 1. O que você pediu

Mostrar o farm na tela durante a batalha: ver os last hits (e o ouro) de cada herói subindo ao longo da partida, e ver os
mega creeps (e os super creeps) em cena. Você também pediu para implementar tudo antes e deixar o playtest para o final.

**Como li o pedido (confirme em D1):** (a) um placar vivo por herói com last hits, ouro e nível que sobem durante a
batalha; (b) o farmador de cada trilha indicado no minimapa; (c) as ondas de creeps normais, super e mega aparecendo no minimapa.

## 2. O que existe hoje (conferido no código)

- O motor já calcula o farm, mas **só no fim**: `Economy.lh` (last hits, fracionário), `xp`, `income` e `net_worth` por
  herói, e `totals()` entra em `replay.stats` uma única vez, no fim da partida (MatchStats mostra a coluna LH ali).
- Cada confronto do replay traz hoje só `levels`, abates e vida das estruturas. Durante a batalha o front não sabe o farm.
- Quem farma é um por trilha (`lane_groups`), e quem lutou fica fora da trilha por um tempo (`FARM_AWAY`). Nada disso aparece na tela.
- `super_creeps(side, i)` já corta o ouro de quem perdeu a barraca; as ondas de mega creeps que batem no ancient aparecem
  hoje só como texto na frase do confronto.

## 3. Proposta

### 3.1 Dados no replay (E3-a)

Cada confronto ganha um bloco opcional `farm`, em número inteiro (compacto) e para os dois lados:

| Campo | Conteúdo |
|---|---|
| `farm.lh` | last hits acumulados de cada posição (A e B), arredondados |
| `farm.gold` | patrimônio (ouro no bolso + itens) de cada posição |
| `farm.xp` | XP acumulada (o nível já vai em `levels`) |
| `farm.lanes` | por trilha e lado: quem está farmando (posição ou `null`) e o estado dos creeps: `normal`, `super` ou `mega` |

Replay antigo (sem `farm`) abre como hoje, sem o placar. `swap_sides` troca os lados. A partida só calcula esses números
quando a chave está ligada, e eles não mudam nenhum sorteio, então o hash da chave desligada fica igual.

### 3.2 Placar vivo e last hits subindo (E3-b)

- Painel "Farm" ao lado do minimapa, uma linha por herói dos dois times: **LH · ouro · nível**.
- Entre um confronto e o seguinte os números **sobem animados** (contagem de 0,4 a 1 s), em vez de pular. Quem está
  farmando ganha um pequeno "+N" no último golpe que o minimapa destaca na trilha dele.
- Um herói morto ou fora da trilha fica apagado, sem LH novo. É a regra de `FARM_AWAY`, agora visível.
- O resumo do fim (MatchStats) passa a mostrar LH, ouro e nível da mesma fonte, e o total confere com o último confronto.
- A tela só mostra e nunca recalcula: os números vêm do replay.

### 3.3 Creeps e mega creeps em cena (E3-c)

| Estado da trilha | O que aparece |
|---|---|
| normal | fileira pequena de pontos marchando para a barraca inimiga |
| super (barraca inimiga caída) | pontos maiores, cor de destaque, rótulo "Super" |
| mega (3 barracas caídas) | fileira grande nas três trilhas, rótulo "Mega" e aviso no log quando começa |

- Quando uma onda bate no ancient, o minimapa mostra o golpe nas torres do ancient (pendência do E2-c).
- Perto de cada trilha em que o time sofre super ou mega creeps, o painel Farm mostra o ícone do estado e o texto
  "creeps fortes: menos ouro". Sem mudar o ouro (D5).

### 3.4 Exemplo prático (minuto 40)

1. O painel mostra o carry do time A com 168 LH e 12.400 de patrimônio; o suporte 5 com 21 LH.
2. A derruba as barracas de cima e do meio de B. No minimapa, as duas trilhas passam a ter ondas de super creeps de A,
   e B mostra o ícone "creeps fortes: menos ouro" nelas. O LH do farmador de B nessas trilhas sobe mais devagar.
3. Cai a terceira barraca: aviso "Mega creeps de A", a fileira grande aparece nas três trilhas e o placar de B para de subir
   na segunda linha do ouro. O ancient de B passa a levar as ondas.

## 4. Decisões (você escolhe)

| # | Decisão | Opções | Recomendação |
|---|---|---|---|
| D1 | O que "mostrar o farm" quer dizer | ★ placar vivo + farmador no minimapa + ondas visíveis · só o placar · só as ondas | ★ os três (como li em §1) |
| D2 | Onde fica o painel | ★ ao lado do minimapa, recolhível no celular · dentro do "Agora" | ★ ao lado, recolhível |
| D3 | Granularidade dos números | ★ por confronto, com animação entre eles · contínua por segundo | ★ por confronto: o replay continua pequeno e o motor não muda |
| D4 | O que cada linha mostra | ★ LH, ouro (patrimônio) e nível · só LH | ★ os três |
| D5 | Mega creeps mexem no farm | ★ não: só aparecem e avisam (ouro de super e mega segue igual) · mega corta ainda mais o ouro | ★ não mexer: você já adiou calibração |
| D6 | Replay antigo | ★ abre sem o painel · refazer replays | ★ abre sem o painel |
| D7 | Ordem de implementação (você quer tudo antes do playtest) | ★ E2-b, E2-c, E3-a, E3-b, E3-c, com testes de cada, **um playtest só no fim** · um playtest por lote | ★ um só no fim, com um roteiro único |

## 5. Lotes

| Lote | Entrega | Prova |
|---|---|---|
| **E3-a** Dados | bloco `farm` por confronto, `swap_sides`, formato antigo abre, tamanho do replay medido | testes; soma do ouro e dos LH confere com `totals()`; hash da chave desligada igual |
| **E3-b** Placar vivo | painel Farm, animação, "+N" do último golpe, MatchStats pela mesma fonte | `test:battle` confere os números por confronto |
| **E3-c** Creeps na tela | ondas normal/super/mega, rótulos, avisos, golpe nas torres do ancient | `test:battle` e tela |

E3 vem depois do E2-b (tiro das torres) e do E2-c (telas do ancient), porque os três mexem em `BattleMap.jsx`,
`timeline.js`, `MatchStats.jsx` e `check_battle.mjs`.

## 6. Riscos

- **Replay maior.** O bloco `farm` repete 5 + 5 heróis em ~140 confrontos. Estimo menos de 60 KB por partida, a medir no E3-a.
- **Tela cheia de coisas** no celular: por isso o painel é recolhível (D2).
- **Número fracionário.** O motor guarda last hits com fração (`lh += 6 × dt`). A tela mostra o inteiro, e o total do fim bate
  com o último confronto por construção.
- **Fuga do escopo.** Fica fora: deny, last hit manual, habilidades de herói e mudar a economia (D5).
- Os mesmos arquivos de tela ainda têm o E2-c por fazer.

## 7. Próximo passo

1. Você responde D1 a D7 (ou "recomendações aprovadas").
2. Você libera os lotes: **"Libera E2-b, E2-c e E3, playtest no final"** e diz se quer **um commit por lote** ou **um só no fim**.
3. Eu implemento na ordem E2-b, E2-c, E3-a, E3-b, E3-c, medindo em cada um, e entrego um roteiro de playtest único.
