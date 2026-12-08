---
id: PLAN-DOTA86-075
title: Combate: builds, economia de ouro, XP e níveis, quatro fases, counters, barracas e mecânicas de itens
status: APPROVED r4 (dono, 2026-12-08: "Aprovo, libera o lote 0"). D1 a D26 como recomendado. Só o lote 0 liberado.
approval_mode: per-batch
levantado em: 2026-12-08, HEAD `f9d265d`
participação: Atena, com os procedimentos de Miyazaki (design de jogo) e Odin (pesquisa) consultados em sequência pelo mesmo assistente. Leitura de páginas feita por subagentes de busca. Sem revisão independente.
---

# PLAN-DOTA86-075 · r4

## Exemplos práticos: como o jogo vai ficar

**Nada disto existe ainda.** As cenas são ilustrativas, montadas à mão. Os valores das mecânicas são chutes.

### Exemplo 1: o jogador monta três builds

Carry com Anti-Mage. O herói compra **na ordem**, assim que o ouro dá. Os tempos são aproximados, sem contar abates.

| Lista | O que o jogador escolheu | Quando compra |
|---|---|---|
| Iniciais | Tango, Wraith Band, Boots of Speed | na saída (600 de ouro) e nos primeiros minutos |
| Mid game | Power Treads, Battle Fury, Manta Style | Treads aos 12 min; Battle Fury (3.900) perto dos 19 |
| Late game | Abyssal Blade, Butterfly, Monkey King Bar | depois da build mid, se o farm der |

- Power Treads **substitui** a Boots of Speed: só existe uma bota no inventário.
- Escolher duas Butterfly, ou Treads e Phase Boots juntas, é recusado ao salvar o deck.
- Glimmer Cape não aparece para ele: **cada função só libera os próprios itens**.

### Exemplo 1b: botão "Sequência de compra/venda"

Antes do jogo, o jogador abre a sequência e marca onde vender. Trecho final da sequência do mesmo carry:

| Passo | Ação | Inventário depois |
|---|---|---|
| 7 | comprar Butterfly | Wraith Band, Treads, Battle Fury, Manta, Abyssal, Butterfly (cheio) |
| 8 | **vender Wraith Band** (+252) | a venda só acontece quando o ouro, somado a ela, paga o passo 9 |
| 9 | comprar Monkey King Bar (5.000) | Treads, Battle Fury, Manta, Abyssal, Butterfly, MKB |

- Com 4.748 de ouro no bolso, o herói vende a Wraith Band e compra o MKB no mesmo instante.
- **Sem o passo 8, nada é vendido:** o MKB não entra e a tela avisa, já na montagem, que falta espaço.

### Exemplo 2: ouro num abate no min 20

Seu mid abate o carry inimigo, que estava com 5 abates seguidos, tem 10.000 de patrimônio e nível 10. Dois aliados ajudam.

| Quem | Conta | Ouro |
|---|---|---|
| Quem matou: abate | 100 + 10 × 10 | 200 |
| Quem matou: fim da sequência de 5 | tabela de sequência | 150 |
| Quem matou e os 2 que ajudaram, cada um | 15 + (50 + 10.000 × 0,037) ÷ 3 | 155 |
| Quem morreu perde | 10.000 ÷ 40, só do ouro não confiável | até −250 |
| XP, para cada um dos 3 | (100 + 0,13 × 7.200 de XP da vítima) ÷ 3 | 345 XP |

**Na batalha:** "Fim da sequência! Seu mid derruba o Medusa: +505 de ouro, +345 XP."

### Exemplo 3: quem farma cada trilha

**Só um herói farma por trilha**, com prioridade para a posição de número menor.

| Momento | Rota segura | Meio | Rota do offlane |
|---|---|---|---|
| Early, todos vivos | **1** (o 5 só acompanha) | **2** | **3** (o 4 só acompanha) |
| Early, o carry morreu | **5** assume até ele voltar | 2 | 3 |
| Mid em diante, todos livres | os três livres de menor número: **1, 2 e 3**, um em cada trilha | | |
| Mid em diante, o 1 está numa luta | farmam **2, 3 e 4** | | |
| Mid em diante, 1 e 2 mortos | farmam **3, 4 e 5** | | |

| Min | Anti-Mage (carry) | Ouro acumulado, sem abates | Nível | O que aparece |
|---|---|---|---|---|
| 12 | cerca de 53 last hits | cerca de 3.900 | 6 | ultimate liberada |
| 25 | cerca de 111 last hits | cerca de 7.700 | 11 | Battle Fury já comprada |
| 40 | cerca de 171 last hits | cerca de 12.000 | 16 | build mid fechada |

- Lutando ou morto, o herói não farma, e **o próximo da fila pega a trilha**.
- Exemplo: aos 30 min o carry entra numa 5x5 e morre. Fica 3 min fora: uns 24 last hits (cerca de 1.200 de ouro) vão para o próximo livre.
- O ouro passivo continua caindo para todos.

### Exemplo 4: vantagem entre heróis

- Anti-Mage com vantagem forte contra Medusa: numa luta em que os dois estão, o lado do Anti-Mage conta com +6% de poder.
- Em dois times de força igual, a chance de cada abate passa de 50% para cerca de 56%.
- Na rota (early), quem tem a vantagem faz 10% mais last hits.
- **Na montagem:** "Atenção: a defesa adversária tem Medusa. Seu Anti-Mage tem vantagem."

### Exemplo 5: uma luta com itens

1. "Blink! Seu offlane inicia." O time passa de 50% para cerca de 71% no 1º abate.
2. "BKB! O carry inimigo ignora o Scythe of Vyse."
3. "Aeon Disk salvou o seu suporte."
4. "Nullifier: o Aeon Disk inimigo não funciona. O carry deles cai."
5. "Mjollnir: o raio pega um segundo inimigo."
6. "Você venceu a luta: 4 abates a 1."

### Exemplo 6: as quatro fases e as barracas

| Min | Fase | O que aconteceu | O que muda |
|---|---|---|---|
| 0 a 12 | Early | rotas, last hits, primeiras T1 | builds iniciais e começo da build mid |
| 12 a 25 | Mid | lutas pequenas, T1 e T2 | build mid |
| 25 | Late | começa a build late | lutas maiores; a onda já pode bater no trono |
| 31 | Late | cai a barraca inimiga do meio | **"Super creeps no meio"**; o farmador inimigo dessa trilha passa a ganhar menos |
| 40 | Super-late | quase só 5x5 | volta dos mortos mais demorada |
| 44 | Super-late | caem as outras duas barracas | **"Mega creeps"**: 1,2 por confronto no trono (0,8 + 50%) |

**Placar por fase (modelo):**

| Fase | Abates | Last hits | Torres | Ouro de vantagem | Quem ganhou |
|---|---|---|---|---|---|
| Early | 6 × 4 | 162 × 150 | 1 × 0 | +1.800 | Você |
| Mid | 9 × 12 | 220 × 232 | 2 × 4 | −3.500 | Adversário |
| Late | 11 × 6 | 215 × 190 | 3 × 1, mais 1 barraca | +4.100 | Você |
| Super-late | 5 × 2 | 70 × 55 | mais 2 barracas | +6.200 | Você |

## 0. O que mudou da r3

| Mudança sua | Onde está |
|---|---|
| Apenas um personagem farma por trilha | §4.4 |
| Prioridade pela posição: 1 antes do 2, e assim por diante | §4.4 |
| Conferir preço de compra e de venda de todos os itens com o Dota 2 atual | §6A |
| Ouro dos super e mega creeps no valor atual do jogo | §4.3 e §7 |
| XP e níveis dos heróis durante a partida | §4A |
| Item quebrado tem menos chance de ativar | §8.1A |

Como consequência, o ritmo de last hits deixa de depender da posição (quem decide é a prioridade) e os creeps neutros,
que a r3 contava dentro do ritmo, saíram.

## 1. O que foi conferido no código

| Achado | Consequência |
|---|---|
| As três listas (Início, Mid, Late) **já existem** na tela e no motor | o pedido amplia o que há, não cria do zero |
| A lista Mid só aceita iniciais, Drum e Vanguard | precisa aceitar itens completos |
| O motor e o servidor barram a mesma **carta** duas vezes, mas **não o mesmo item** em duas cópias | regra nova e decks existentes a tratar |
| Nada limita o número de botas | idem |
| O montador "com critério" já não repete item nem bota (0 em 410 heróis testados); os bots da Carreira não foram conferidos | conferir no lote A |
| Ouro cai em bloco no fim do early e do mid, só há 3 lojas e nada no late | a economia nova substitui tudo isso |
| Não há last hit, creep, nível de herói na partida nem sequência de abates | tudo novo |
| 9 itens têm passiva que nunca ativa (Armlet, Dagon, Blink, Mekansm, Battle Fury, Silver Edge, Swift, Overwhelming e Arcane Blink) | lote A: com o mid aceitando completos, as de mid voltam a valer; as de early em item completo passam para mid |

## 2. Fases

| Fase | Relógio | Confrontos | Poder usado | Regras próprias |
|---|---|---|---|---|
| Early | 0 a 12 | 4 rodadas das 3 rotas | early | só a T1 sofre dano |
| Mid | 12 a 25 | cerca de 8, a maioria 1x1 a 3x3 | mid | trono só com o time inimigo morto |
| Late | 25 a 40 | cerca de 6, lutas maiores | late | super creeps podem bater no trono |
| Super-late | 40+ | até o trono cair, quase só 5x5 | late | volta dos mortos +25%; onda dos creeps +50% |

O super-late é uma fase **da partida**, sem número de poder novo: heróis, táticas e pros usam o de late.

**Medição** (1.500 partidas, motor atual só com os tempos novos, sem economia nova nem barracas):

| Fase em que termina | Partidas |
|---|---|
| Super-late | 67% |
| Late | 32% |
| Mid | menos de 1% |

A mediana é 43 minutos. **Chegar ao super-late será o normal, não a exceção.** Se você quer que ele seja raro, as opções são
torres com menos vida ou push maior; recomendo medir de novo depois das barracas, antes de mexer.

## 3. Builds, compra e venda

- Três listas por herói: **Iniciais**, **Mid game** e **Late game**. O super-late continua a lista late.
- A ordem é a do jogador. O herói **compra assim que o ouro dá**; sem item pronto, guarda o ouro. As lojas fixas saem.
- Iniciais: só itens iniciais. Mid: iniciais e qualquer item completo da função. Late: completos da função.
- Uma lista só começa a ser comprada na sua fase; o que sobrou da anterior é comprado primeiro.
- Item quebrado é comprado como os outros e age enfraquecido (§8.1A). Depende do lote D do PLAN-074; até lá é pulado, como hoje.
- Durabilidade: gasta o que foi comprado, mesmo que vendido depois.
- Replay: cada compra e cada venda viram um evento com o minuto.

### 3.1 Botão "Sequência de compra/venda"

| Ponto | Regra |
|---|---|
| Onde | no Montador, um botão por herói: **Sequência de compra/venda** |
| O que mostra | todos os passos em ordem, separados por fase, com preço, ouro recuperado e os 6 espaços do inventário depois de cada passo |
| O que o jogador faz | reordena compras dentro da fase e insere passos de **venda** |
| Quem pode ser vendido | **só itens iniciais** |
| Valor da venda | metade do preço, arredondada para baixo |
| Quando a venda acontece | junto da compra seguinte: só quando o ouro no bolso mais as vendas marcadas paga o item |
| Sem abrir o botão | compra na ordem das três listas e **nunca vende** |
| Inventário cheio sem venda marcada | a compra não acontece; o ouro fica guardado; aviso na montagem |
| Várias vendas | podem ser marcadas antes de uma mesma compra |
| Item vendido | perde atributos, push e mecânica na hora |

- **Consumíveis** (Tango e Healing Salve): proposta de que acabem aos 12 minutos, liberando o espaço sem devolver ouro.
- **Evolução** (§6) não é venda: o item novo ocupa o lugar do antigo e o jogador paga a diferença.
- A sequência é salva no deck, vai junto na defesa da Ranked e é validada pelo servidor. Mudar as listas ajusta a sequência e avisa o que saiu.

Isto muda o PLAN-002 (farm e lojas), que é canon: aprovar este plano autoriza a revisão.

## 4. Ouro e last hits

### 4.1 De onde vêm os números

O Liquipedia e a wiki do Fandom **recusaram a leitura automática**. Usei guias de terceiros, de sites que vendem serviço
de boost, e eles se contradizem. Valve não foi lida. Trate a coluna "Dota 2" como referência aproximada, não oficial.

| Fonte | O que deu |
|---|---|
| [BoostPirate](https://boostpirate.com/guides/dota-2-gold-and-xp-guide) (diz ser do patch 7.42) | ouro passivo, abate, assistência, morte, torres e barracas |
| [TeamSmurf, creeps](https://teamsmurf.com/dota-2-lane-creeps-explained/) (7.41f) | ondas, valor dos creeps e crescimento |
| [TeamSmurf, economia](https://teamsmurf.com/economy-guide/) (sem patch) | sequência de abates e alvo de last hits |
| Busca no histórico do Liquipedia (só o resumo) | outra série de valores para a sequência |

### 4.2 Regras propostas

| Regra | Dota 2 (referência) | No Dotinha86 |
|---|---|---|
| Ouro inicial | 600 (já é o do jogo) | 600 |
| Ouro passivo | 90 por minuto | **90 por minuto**, confiável |
| Abate | 100 + 10 × nível da vítima + sequência | igual |
| Sequência (3 a 10+ abates sem morrer) | fontes divergem: 60, 90, 120 … 270 ou 60, 100, 150, 210, 280, 360, 450, 550 | **a segunda série**, que premia mais o fim da sequência |
| Primeiro abate | não achei valor confiável | **+100** (número meu) |
| Assistência | 15 + (50 + patrimônio da vítima × 0,037) ÷ heróis que participaram | igual |
| Perda ao morrer | patrimônio ÷ 40, só do ouro não confiável (outra fonte: 30 × nível) | **patrimônio ÷ 40** |
| Confiável e não confiável | passivo é confiável; abate e creep não | dois bolsos: só o passivo é protegido |
| Torre (quem bate / cada aliado) | T1 100/75, T2 125/100, T3 150/não achei | igual; T3 = 150/125 (o 125 é meu) |
| Barraca (quem bate / cada aliado) | 100 no último golpe; 125 melee e 100 ranged por herói | 100 / 225 (uma barraca vale as duas) |
| Buyback | 200 + patrimônio ÷ 13 | **fora desta versão** |

**Nível na partida:** vem da XP ganha (§4A); é o que entra na conta do abate. **Patrimônio:** ouro no bolso mais o preço
dos itens comprados. **Tática:** o bônus de ouro das táticas e o comeback passam a multiplicar o ganho por last hit.

### 4.3 Creeps

Valores de ouro e XP lidos nos [arquivos do jogo](https://raw.githubusercontent.com/SteamDatabase/GameTracking-Dota2/master/game/dota/pak01_dir/scripts/npc/npc_units.txt)
(espelho público das definições de unidades; o arquivo não informa o patch).

| Creep | Ouro no Dota 2 | XP | No Dotinha86 (ouro médio) |
|---|---|---|---|
| Melee | 34 a 39 | 57 | 36,5 |
| Ranged | 43 a 52 | 69 | 47,5 |
| **Super e mega melee** | **20 a 26** | 25 | **23** |
| **Super e mega ranged** | **19 a 25** | 22 | **22** |
| Catapulta | 80 a 94 (guia de terceiro; não li no arquivo) | 88 (idem) | 87 |

- Onda a cada 30 s: 3 melee e 1 ranged por trilha; catapulta a cada 10ª onda.
- Crescimento dos creeps normais: +1,5 (melee) e +6 (ranged) a cada 7min30, segundo guia de terceiro. Para super e mega,
  uma busca indica +1,5; as fontes divergem, então **proponho não crescer** nesta versão.
- **Correção:** a r3 citava "super creep de 120 a 155 de ouro", de um guia de terceiro. Os arquivos do jogo mostram o
  contrário: super e mega valem **menos** que o creep normal.
- Uma onda normal dá 157 de ouro e 240 de XP; uma onda super ou mega, 91 de ouro e 97 de XP.
- Deny: **fora desta versão**.

### 4.4 Last hits: um farmador por trilha

**Decidido por você:** só um herói farma cada trilha; a posição 1 tem prioridade sobre a 2, a 2 sobre a 3, e assim até a 5.

| Fase | Quem farma |
|---|---|
| Early | em cada rota, o de menor número que estiver livre: 1 antes do 5, 3 antes do 4; o meio é só do 2 |
| Mid, late e super-late | os três heróis livres de menor número, um por trilha |

"Livre" é vivo e fora de luta. Quem fica sem trilha não faz last hit. Cada time tem as suas três trilhas.

**Ritmo de quem está farmando** (proposta minha; a trilha entrega no máximo cerca de 8 creeps por minuto):

| Early | Mid | Late | Super-late |
|---|---|---|---|
| 6 | 7 | 8 | 8 |

O farm do herói (que já existe), a tática, o item de FARM e a vantagem na rota aumentam o **ouro** por last hit, sem
passar do limite de creeps da trilha. Sem creeps neutros nesta versão.

**Tempo sem farm**

| Situação | Tempo fora (proposta) |
|---|---|
| Rodada de rota no early | 0,5 min |
| Escaramuça (até 3 por lado) | 0,75 min |
| Teamfight (4 ou 5 por lado) | 1,25 min |
| Morto | todo o tempo até voltar (cresce com o relógio: 1,5 min aos 25, 2,2 aos 40) |

Quem luta e morre soma os dois. O ouro passivo não para.

**Medição** (800 partidas, motor atual com os tempos novos; farm 1,0, sem abates nem torres):

| Posição | LH aos 12 / 25 / 40 | Ouro aos 12 | Aos 25 | Aos 40 | Tempo farmando | Hoje, total |
|---|---|---|---|---|---|---|
| 1 | 53 / 111 / 171 | 3.900 | 7.700 | 12.000 | 62% | 20.500 |
| 2 | 51 / 110 / 169 | 3.800 | 7.600 | 11.900 | 61% | 17.900 |
| 3 | 52 / 111 / 167 | 3.800 | 7.700 | 11.900 | 61% | 14.300 |
| 4 | 2 / 33 / 57 | 1.800 | 4.300 | 6.900 | 19% | 11.900 |
| 5 | 2 / 21 / 37 | 1.700 | 3.800 | 5.900 | 12% | 9.100 |

A coluna "aos 40" usa só as partidas que chegaram lá.

**Dois efeitos para você avaliar:**

1. **Carry, mid e offlane ganham o mesmo.** São três trilhas e três prioridades mais altas: eles quase nunca disputam a
   mesma. A prioridade só pesa para decidir quando o 4 e o 5 entram. Se o carry deve ficar mais rico que os outros dois,
   é preciso uma vantagem própria para ele (D16).
2. **Os suportes quase não farmam no early** (cerca de 2 last hits). Vivem do ouro passivo, de assistências e de torres.

O ouro do carry aos 40 (12.000) segue bem abaixo do total de hoje (20.500): a build late quase não chega só com creeps.

## 4A. XP e níveis na partida

Hoje o herói não tem nível dentro da partida. O **nível do pro** (da carta) é outra coisa e não muda.

### 4A.1 Como é no Dota 2

| Ponto | Valor | Fonte |
|---|---|---|
| Nível máximo | 30 | OpenDota e BoostPirate |
| Ultimate | níveis 6, 12 e 18 | TeamSmurf |
| Talentos | 10, 15, 20, 25 (e 27 a 30) | BoostPirate e TeamSmurf |
| XP passiva | 50 por minuto | BoostPirate (patch 7.42) |
| XP de creep | dividida entre os heróis aliados perto, com ou sem last hit (raio de 1.500) | busca e guias |
| XP de abate | (100 + 0,13 × XP total da vítima) ÷ heróis que dividem, mais bônus de sequência | BoostPirate, citando a wiki |
| XP de torre | nenhuma citada | — |
| Tempo para voltar por nível | **não achei** | — |

Fontes: [BoostPirate](https://boostpirate.com/guides/dota-2-gold-and-xp-guide), [TeamSmurf](https://teamsmurf.com/economy-guide/),
[OpenDota](https://api.opendota.com/api/constants/xp_level). Liquipedia e Fandom recusaram a leitura.

### 4A.2 XP acumulada por nível

Tabela do patch 7.42 como o BoostPirate a publica. O OpenDota ainda mostra a anterior (nível 6 em 2.440, nível 30 em
63.900), e o próprio BoostPirate tem uma incoerência sobre os níveis 19 a 30. **Não confirmei na Valve.**

| Nível | XP | Nível | XP | Nível | XP |
|---|---|---|---|---|---|
| 1 | 0 | 11 | 8.500 | 21 | 25.800 |
| 2 | 250 | 12 | 9.875 | 22 | 28.200 |
| 3 | 650 | 13 | 11.325 | 23 | 30.800 |
| 4 | 1.200 | 14 | 12.850 | 24 | 33.600 |
| 5 | 2.000 | 15 | 14.450 | 25 | 36.600 |
| 6 | 2.850 | 16 | 16.125 | 26 | 40.600 |
| 7 | 3.775 | 17 | 17.875 | 27 | 45.600 |
| 8 | 4.825 | 18 | 19.700 | 28 | 51.600 |
| 9 | 5.975 | 19 | 21.600 | 29 | 58.600 |
| 10 | 7.200 | 20 | 23.600 | 30 | 66.600 |

### 4A.3 Como fica no Dotinha86

| Regra | Proposta |
|---|---|
| XP passiva | 50 por minuto para todos, inclusive mortos |
| XP da trilha | toda a onda conta (cerca de 500 XP por minuto), dividida entre os heróis livres na trilha |
| Quem está na trilha, early | a dupla da rota (1 e 5; 3 e 4) e o 2 sozinho no meio |
| Quem está na trilha, mid em diante | os três farmadores; os outros livres acompanham o 3º e depois o 2º farmador, preservando o carry |
| Ouro | continua só de **um** por trilha; o acompanhante divide apenas a XP |
| XP de abate | fórmula do Dota, dividida entre quem matou e quem ajudou; sem bônus de sequência (não achei o valor) |
| Super e mega creeps | quem os enfrenta ganha 97 de XP por onda em vez de 240 |
| Lutando ou morto | não ganha XP de trilha |
| Talentos, habilidades, shrines, creeps neutros | fora desta versão |

### 4A.4 O que o nível faz na luta (proposta minha)

- Poder do herói × (1 + 2% por nível + 4% por grau de ultimate, nos níveis 6, 12 e 18).
- Níveis iguais se anulam; só a diferença pesa. Um nível a mais, perto do nível 10, leva o abate de 50% para cerca de 52%.
- Chegar ao 6 antes do adversário vira um pico visível: "Seu mid chegou ao nível 6".
- Entra no replay, no placar (nível ao lado do herói) e na chance de vitória.

**Medição** (800 partidas, motor atual com os tempos novos, sem barracas):

| Posição | Nível aos 12 | Aos 25 | Aos 40 |
|---|---|---|---|
| 1 | 6 | 11 | 16 |
| 2 | 8 | 12 | 16 |
| 3 | 6 | 10 | 14 |
| 4 | 6 | 10 | 14 |
| 5 | 6 | 10 | 14 |

O mid sobe primeiro, por farmar sozinho. Aos 40 minutos os níveis ficam entre 14 e 16: **a terceira ultimate (18) quase
não aparece antes do super-late**. Como as lutas tiram muito tempo de trilha, o ritmo é mais lento que no Dota.

## 5. Vantagens e desvantagens entre heróis

### 5.1 Seu exemplo contra os dados

Consultei os confrontos do Anti-Mage no [OpenDota](https://api.opendota.com/api/heroes/1/matchups): contra Medusa,
**9 vitórias em 23 partidas (39%)**. Isso é o contrário de "Magina tem vantagem". A amostra é pequena (mediana de 23
partidas por adversário), mede a vitória do time inteiro e não confirmei de que tipo de partida ela vem.

**Recomendação: lista curada por você**, usando o jogo conhecido (o corte de mana do Anti-Mage contra a Medusa vale). Os
dados do OpenDota servem só para sugerir candidatos.

### 5.2 Como funciona

- Cada relação é "A tem vantagem sobre B", leve (+3% de poder) ou forte (+6%); o inverso é a desvantagem de B.
- Vale quando os dois estão no mesmo confronto. A soma do time fica limitada a ±12%.
- Na rota, a vantagem também dá 10% a mais de last hits a quem a tem.
- Meta de cobertura: cada um dos 60 heróis com 3 vantagens e 3 desvantagens.
- Aparece no Montador, na prévia do adversário e na batalha. Nunca fica escondida.

### 5.3 Primeiras relações (rascunho meu, para você corrigir)

| Tem vantagem | Contra | Motivo | Força |
|---|---|---|---|
| Anti-Mage | Medusa | corta a mana que sustenta o escudo (exemplo seu) | forte |
| Anti-Mage | Storm Spirit | sem mana, Storm não se move | forte |
| Axe | Phantom Assassin | puxa e devolve ataques | leve |
| Earthshaker | Terrorblade | ilusões ampliam o dano da ultimate | forte |
| Earthshaker | Chen | creeps dominados ampliam o dano | leve |
| Ancient Apparition | Io | impede a cura | forte |
| Ancient Apparition | Dazzle | impede a cura | leve |
| Rubick | Tidehunter | rouba a ultimate | leve |
| Shadow Shaman | Anti-Mage | controle que o Blink não evita a tempo | leve |
| Phantom Assassin | Drow Ranger | chega em cima da atiradora | leve |

## 6. Regras de build

| Regra | Como funciona |
|---|---|
| Sem item repetido | o mesmo item aparece uma vez só, somando as três listas do herói |
| Uma bota | no inventário há no máximo uma; a build pode ter Boots of Speed e **uma** evolução |
| Evolução substitui | comprar o item superior troca o inferior e cobra a diferença de preço |
| Itens por função | **decidido:** cada posição só vê, compra e equipa os itens da sua função (§10) |

**Botas:** Boots of Speed, Power Treads, Phase Boots, Arcane Boots, Tranquil Boots, Boots of Travel e Guardian Greaves.

**Famílias de evolução:** Boots of Speed → qualquer outra bota · Blink Dagger → Swift, Overwhelming ou Arcane Blink ·
Sange e Yasha → Sange and Yasha · Kaya e Sange → Kaya and Sange · Mekansm → Guardian Greaves · Urn → Spirit Vessel ·
Diffusal → Disperser · Vanguard → Crimson Guard.
Entre as três blinks vale uma só. Pagar a diferença não é regra de receita: continua sem receitas.

**Decks já salvos:** nada é apagado. O deck que quebra uma regra aparece marcado e pede ajuste ao salvar. Numa partida
(inclusive defesa na Ranked), o item que fere a regra é ignorado e não gasta durabilidade.

**Bots:** todos refeitos pelas mesmas regras.

## 6A. Preços de compra e venda (conferidos em 2026-12-08)

**35 dos 76 itens estão com preço diferente do Dota 2 atual** (patch 7.42, de 18/11/2026); 41 estão iguais.
O catálogo do jogo **não foi alterado**: a troca faz parte do lote 0, depois da sua aprovação.

| O que | Fonte | Alcance |
|---|---|---|
| Preço de compra | [OpenDota, itens](https://api.opendota.com/api/constants/items) e [patch](https://api.opendota.com/api/constants/patch) | os 76 itens |
| Contraprova | [Valve, datafeed oficial](https://www.dota2.com/datafeed/itemlist?language=english) | 8 itens, todos iguais ao OpenDota |
| Preço de venda | resumo de busca sobre [Liquipedia](https://liquipedia.net/dota2/Item_Selling) e [Fandom](https://dota2.fandom.com/wiki/Items/Selling) | regra geral; as páginas não foram lidas |

**Venda:** metade do preço de compra, arredondada para baixo. No Dota há também devolução integral nos primeiros 10
segundos, que não faz sentido aqui (a sequência é montada antes do jogo), e consumíveis valem pelas cargas que restam
(no jogo, Tango e Healing Salve acabam aos 12 min, D14). O arredondamento é decisão nossa; não confirmei o do Dota.

**Três casos sem resposta limpa:**

- **Poor Man's Shield:** preço 0 nos dados, sinal de item fora do jogo. Não há preço atual para copiar.
- **Necronomicon:** os dados e a Valve mostram 2.700, mas, pelo que sei, ele não é mais vendido. Não confirmei.
- **Dagon** (3.000) é o nível 1. **Boots of Travel** (2.500) já inclui as botas.

**Efeito colateral:** a raridade exigida dos itens completos foi derivada do preço. Recalcular mudaria Heaven's
Halberd, Eye of Skadi, Scythe of Vyse, Bloodstone, Dagon, Boots of Travel, Necronomicon e Guardian Greaves, e com
isso cartas que os jogadores já têm. Recomendo **não recalcular** (D21).

### Iniciais (podem ser vendidos)

| Item | Compra hoje | Compra 7.42 | Diferença | Venda hoje | Venda 7.42 |
|---|---|---|---|---|---|
| Arcane Boots | 1.400 | 1.500 | **+100** | 700 | 750 |
| Boots of Speed | 500 | 500 | igual | 250 | 250 |
| Bracer | 505 | 505 | igual | 252 | 252 |
| Healing Salve | 100 | 100 | igual | 50 | 50 |
| Iron Branch | 50 | 55 | **+5** | 25 | 27 |
| Magic Wand | 450 | 460 | **+10** | 225 | 230 |
| Null Talisman | 505 | 505 | igual | 252 | 252 |
| Orb of Corrosion | 925 | 880 | **−45** | 462 | 440 |
| Phase Boots | 1.500 | 1.450 | **−50** | 750 | 725 |
| Poor Man's Shield | 700 | sem preço | — | 350 | — |
| Power Treads | 1.400 | 1.400 | igual | 700 | 700 |
| Soul Ring | 805 | 805 | igual | 402 | 402 |
| Tango | 90 | 90 | igual | 45 | 45 |
| Tranquil Boots | 925 | 900 | **−25** | 462 | 450 |
| Urn of Shadows | 840 | 875 | **+35** | 420 | 437 |
| Wraith Band | 505 | 505 | igual | 252 | 252 |

### Completos (não são vendidos, pela D2)

| Item | Compra hoje | Compra 7.42 | Diferença | Venda hoje | Venda 7.42 |
|---|---|---|---|---|---|
| Abyssal Blade | 6.250 | 6.150 | **−100** | 3.125 | 3.075 |
| Aeon Disk | 3.000 | 3.000 | igual | 1.500 | 1.500 |
| Aether Lens | 2.275 | 2.100 | **−175** | 1.137 | 1.050 |
| Aghanim's Scepter | 4.200 | 4.200 | igual | 2.100 | 2.100 |
| Arcane Blink | 6.800 | 6.800 | igual | 3.400 | 3.400 |
| Armlet of Mordiggian | 2.500 | 2.500 | igual | 1.250 | 1.250 |
| Assault Cuirass | 5.125 | 5.125 | igual | 2.562 | 2.562 |
| Battle Fury | 4.100 | 3.900 | **−200** | 2.050 | 1.950 |
| Black King Bar | 4.050 | 4.050 | igual | 2.025 | 2.025 |
| Blade Mail | 2.100 | 2.350 | **+250** | 1.050 | 1.175 |
| Blink Dagger | 2.250 | 2.250 | igual | 1.125 | 1.125 |
| Bloodstone | 4.400 | 4.700 | **+300** | 2.200 | 2.350 |
| Bloodthorn | 6.250 | 6.250 | igual | 3.125 | 3.125 |
| Boots of Travel | 4.500 | 2.500 | **−2.000** | 2.250 | 1.250 |
| Butterfly | 4.975 | 5.000 | **+25** | 2.487 | 2.500 |
| Crimson Guard | 3.725 | 3.725 | igual | 1.862 | 1.862 |
| Daedalus | 5.150 | 5.200 | **+50** | 2.575 | 2.600 |
| Dagon | 2.700 | 3.000 | **+300** | 1.350 | 1.500 |
| Desolator | 3.500 | 3.500 | igual | 1.750 | 1.750 |
| Diffusal Blade | 2.500 | 2.500 | igual | 1.250 | 1.250 |
| Disperser | 6.100 | 6.100 | igual | 3.050 | 3.050 |
| Drum of Endurance | 1.650 | 1.625 | **−25** | 825 | 812 |
| Echo Sabre | 2.700 | 2.700 | igual | 1.350 | 1.350 |
| Ethereal Blade | 5.200 | 5.200 | igual | 2.600 | 2.600 |
| Eul's Scepter | 2.625 | 2.600 | **−25** | 1.312 | 1.300 |
| Eye of Skadi | 5.300 | 5.900 | **+600** | 2.650 | 2.950 |
| Force Staff | 2.200 | 2.200 | igual | 1.100 | 1.100 |
| Glimmer Cape | 2.150 | 2.150 | igual | 1.075 | 1.075 |
| Guardian Greaves | 5.050 | 4.350 | **−700** | 2.525 | 2.175 |
| Heart of Tarrasque | 5.000 | 5.300 | **+300** | 2.500 | 2.650 |
| Heaven's Halberd | 3.550 | 2.400 | **−1.150** | 1.775 | 1.200 |
| Helm of the Dominator | 2.550 | 2.550 | igual | 1.275 | 1.275 |
| Hurricane Pike | 4.550 | 4.550 | igual | 2.275 | 2.275 |
| Kaya | 2.050 | 2.000 | **−50** | 1.025 | 1.000 |
| Kaya and Sange | 4.000 | 4.000 | igual | 2.000 | 2.000 |
| Linken's Sphere | 4.800 | 4.800 | igual | 2.400 | 2.400 |
| Lotus Orb | 3.850 | 3.850 | igual | 1.925 | 1.925 |
| Manta Style | 4.650 | 4.550 | **−100** | 2.325 | 2.275 |
| Mekansm | 1.775 | 1.775 | igual | 887 | 887 |
| Mjollnir | 5.600 | 5.500 | **−100** | 2.800 | 2.750 |
| Monkey King Bar | 4.975 | 5.000 | **+25** | 2.487 | 2.500 |
| Necronomicon | 4.550 | 2.700 | **−1.850** | 2.275 | 1.350 |
| Nullifier | 4.350 | 4.350 | igual | 2.175 | 2.175 |
| Octarine Core | 4.800 | 5.100 | **+300** | 2.400 | 2.550 |
| Overwhelming Blink | 6.800 | 6.800 | igual | 3.400 | 3.400 |
| Pipe of Insight | 3.725 | 3.725 | igual | 1.862 | 1.862 |
| Radiance | 4.700 | 4.700 | igual | 2.350 | 2.350 |
| Refresher Orb | 5.000 | 5.000 | igual | 2.500 | 2.500 |
| Sange | 2.050 | 2.000 | **−50** | 1.025 | 1.000 |
| Sange and Yasha | 4.000 | 4.000 | igual | 2.000 | 2.000 |
| Satanic | 5.050 | 5.050 | igual | 2.525 | 2.525 |
| Scythe of Vyse | 5.675 | 5.200 | **−475** | 2.837 | 2.600 |
| Shiva's Guard | 4.850 | 4.500 | **−350** | 2.425 | 2.250 |
| Silver Edge | 5.700 | 5.700 | igual | 2.850 | 2.850 |
| Solar Crest | 2.625 | 2.575 | **−50** | 1.312 | 1.287 |
| Spirit Vessel | 2.725 | 2.725 | igual | 1.362 | 1.362 |
| Swift Blink | 6.800 | 6.800 | igual | 3.400 | 3.400 |
| Vanguard | 1.700 | 1.700 | igual | 850 | 850 |
| Vladmir's Offering | 2.450 | 2.200 | **−250** | 1.225 | 1.100 |
| Yasha | 2.050 | 2.000 | **−50** | 1.025 | 1.000 |

## 7. Barracas, super creeps e mega creeps

Uma barraca por trilha e por lado, entre a T3 e o trono.

| Estado | Condição | Efeito |
|---|---|---|
| Normal | nenhuma barraca inimiga caída | ondas normais |
| **Super creeps** | barraca de uma trilha caída | a cada confronto em que o atacante não tem menos vivos, a onda tira 0,2 do trono |
| **Mega creeps** | as três caídas | 0,8 do trono por confronto, sem condição; +25% de push |

**Ouro e XP:** quem perdeu a barraca passa a enfrentar super creeps naquela trilha (as três: mega) e ganha, por onda,
91 de ouro e 97 de XP em vez de 157 e 240. Perder barraca custa estrutura **e** economia (§4.3).

Chutes iniciais: barraca com 5 de vida; trono com 8, que exige a barraca da trilha no chão. A onda só bate no trono do
late em diante. Sem regeneração. Barraca e avisos aparecem no minimapa, no log e no resumo.

## 8. Mecânicas de itens

### 8.1 Princípios
- A mecânica **substitui** a passiva de fase atual; atributos e `push` continuam.
- Nem todo item precisa de mecânica: itens simples continuam só de atributo.
- Valor multiplicado pelo potencial da raridade. Item quebrado: ver §8.1A.
- Aura e cura de time contam **uma vez por item** no time, como no Dota.
- Efeito de "uma vez" recarrega a cada confronto.
- Cada disparo fica gravado no replay (`procs`) e aparece na batalha ("BKB!", "Aegis do Aeon Disk").

### 8.1A Item quebrado: ativa menos

**Decidido por você:** item quebrado tem menos chance de as ativas acontecerem. O quanto menos é proposta minha.

O PLAN-DOTA86-074 r3, **já aprovado** (outra conversa), diz que o item quebrado fica equipado e entrega 20% de
atributos, push e passiva. Para valer o mesmo critério:

| Tipo de efeito | Inteiro | Quebrado (proposta: 20%) |
|---|---|---|
| Ativa com chance (Aeon Disk, SALVA 50%) | 50% | 10% |
| Ativa de uma vez por luta, sempre certa (BKB) | acontece | 20% de chance de acontecer |
| Ativa com chance pequena (Glimmer Cape, CURA 20%) | 20% | 4% |
| Efeito contínuo (aura, CERCO, FARM) | valor cheio | 20% do valor |

- A conta é: chance × potencial da raridade × 0,2.
- Quando falha, nada acontece e o uso daquela luta é perdido.
- A batalha pode mostrar a falha: "BKB quebrado não ativou".
- Montador e carta avisam: "Quebrado: ativa só 1 em cada 5 vezes".
- Vender um item quebrado inicial devolve a mesma metade do preço.
- **Ordem:** o lote D do PLAN-074 precisa estar pronto antes do lote G deste plano.

### 8.2 Vocabulário

| Código | Mecânica | O que faz no Dotinha86 |
|---|---|---|
| INI | Iniciação | mais chance de o time fazer o **1º abate** da luta |
| TRAVA | Controle | o lado inimigo foge menos; pode escolher o alvo mais forte |
| LETAL | Dano | o portador pesa mais no sorteio do abate e fica com mais abates |
| TANQUE | Resistência | o portador é escolhido menos como vítima |
| SALVA | Segunda chance | 1 vez por luta, o portador pode não morrer |
| FUGA | Escape | o portador (ou o time) sai vivo em vez de morrer |
| FURA | Anti-defesa | ignora TANQUE, SALVA ou FUGA do alvo |
| IMUNE | Imunidade | ignora TRAVA, EXPLODE e ÁREA nesta luta |
| AURA | Aura | bônus para quem luta junto |
| CURA | Suporte | chance de salvar um aliado; early: menos mortes na rota |
| ÁREA | Dano em área | com 3 ou mais inimigos, chance de um 2º abate no mesmo lance |
| EXPLODE | Estouro | chance de abater o alvo mais frágil logo no começo |
| REFLETE | Devolução | quem mata o portador pode morrer junto ou perder o próximo sorteio |
| CERCO | Push | mais dano em estruturas |
| TROPA | Invocação | dano extra em estrutura e barraca mesmo sem ganhar por muitos |
| SPLIT | Mobilidade global | chance de empurrar outra trilha enquanto o time luta |
| FARM | Economia | mais ouro por last hit |
| RECARGA | Repetição | usa duas vezes uma mecânica "1 vez por luta" |
| VOLTA | Renascimento | tempo de volta menor |

### 8.3 Itens completos (60)

"Hoje": atributos Força/Agilidade/Inteligência · push · passiva. ⚠ = passiva que nunca ativa.
A coluna do Dota 2 vem do meu conhecimento do jogo (não conferi o patch atual); Necronomicon e Poor Man's Shield, ao que sei, já saíram do Dota 2.

#### Força

| Item | Ouro | Hoje | No Dota 2 | Proposta no Dotinha86 |
|---|---|---|---|---|
| Heart of Tarrasque | 5000 → 5300 | 12/0/0 · +6 late | muita vida e regeneração | TANQUE forte; VOLTA 10% |
| Black King Bar | 4050 | 10/0/2 · +8% late | imunidade a magia por alguns segundos | IMUNE (1 vez por luta) |
| Assault Cuirass | 5125 | 12/4/0 · push 2 | armadura do time, quebra armadura inimiga e das torres | AURA (TANQUE leve no time) + CERCO 20% |
| Satanic | 5050 | 12/3/0 | roubo de vida enorme no ativo | SALVA 30% depois de o portador matar |
| Abyssal Blade | 6250 → 6150 | 15/5/0 | atordoa um alvo, até em imunidade | TRAVA forte que atravessa IMUNE |
| Radiance | 4700 | 11/2/0 · push 1 | queima em área, farm e cegueira | ÁREA 20% + FARM 10% |
| Heaven's Halberd | 3550 → 2400 | 9/2/0 | desarma um inimigo | TRAVA no inimigo com mais LETAL (reduz o peso dele) |
| Crimson Guard | 3725 | 9/0/2 | bloqueio de dano para o time | AURA TANQUE contra LETAL; defende torre (CERCO inimigo −15%) |
| Blade Mail | 2100 → 2350 | 5/0/2 | devolve o dano recebido | REFLETE 20% |
| Armlet of Mordiggian | 2500 | 6/1/0 · ⚠+3 early | ganha força drenando vida | LETAL médio, mas TANQUE negativo |
| Vanguard | 1700 | 4/0/0 | bloqueio de dano | TANQUE leve, mais forte no early e mid |
| Sange | 2050 → 2000 | 5/1/0 | resistência a lentidão, roubo de vida | TANQUE leve |

#### Agilidade

| Item | Ouro | Hoje | No Dota 2 | Proposta no Dotinha86 |
|---|---|---|---|---|
| Butterfly | 4975 → 5000 | 0/12/0 | evasão e velocidade de ataque | TANQUE 35% contra ataque (MKB fura) + LETAL leve |
| Daedalus | 5150 → 5200 | 2/12/0 · +6% late | crítico | LETAL forte |
| Eye of Skadi | 5300 → 5900 | 4/13/4 | atributos e lentidão com redução de cura | TRAVA leve; anula CURA e SALVA por roubo de vida |
| Manta Style | 4650 → 4550 | 2/11/1 | cria ilusões e dissipa efeitos | FUGA 20% (dissipa TRAVA) + CERCO 10% |
| Desolator | 3500 | 0/8/0 · push 2 | reduz armadura, inclusive de torres | CERCO 25% + LETAL leve |
| Monkey King Bar | 4975 → 5000 | 1/12/0 | acerto certeiro contra evasão | FURA evasão + LETAL |
| Battle Fury | 4100 → 3900 | 2/10/0 · push 1 · ⚠+3 mid | farm rápido e dano em área | FARM 20%; ÁREA leve |
| Mjollnir | 5600 → 5500 | 0/13/1 | corrente de raios, velocidade de ataque | ÁREA 25% + CERCO 10% |
| Diffusal Blade | 2500 | 0/6/2 | queima mana e deixa lento | TRAVA leve; −50% de SALVA/RECARGA no alvo |
| Yasha | 2050 → 2000 | 1/5/0 | velocidade | FUGA leve |
| Disperser | 6100 | 0/15/6 | queima mana, dissipa e acelera ou freia | FUGA 25% para si ou um aliado + TRAVA leve |
| Swift Blink | 6800 | 0/16/0 · ⚠+2 early | salto e agilidade | INI forte; depois do salto, LETAL |
| Nullifier | 4350 | 1/10/0 | dissipa e impede itens defensivos | FURA SALVA e FUGA (Aeon, Eul, Glimmer) |
| Hurricane Pike | 4550 | 2/11/2 | empurra a si ou o inimigo e ataca à distância | FUGA 30% |
| Ethereal Blade | 5200 | 0/7/7 | deixa etéreo e causa dano mágico | EXPLODE 20% |
| Silver Edge | 5700 | 6/9/0 · ⚠+2 mid | invisibilidade e quebra de passivas | INI + FURA TANQUE |

#### Inteligência

| Item | Ouro | Hoje | No Dota 2 | Proposta no Dotinha86 |
|---|---|---|---|---|
| Aghanim's Scepter | 4200 | 3/3/10 | melhora a ultimate | +12% de poder em luta 3x3 ou maior |
| Refresher Orb | 5000 | 2/0/12 · +8% late | zera recargas | RECARGA |
| Scythe of Vyse | 5675 → 5200 | 0/3/14 | transforma o inimigo em porco | TRAVA forte no melhor inimigo |
| Octarine Core | 4800 → 5100 | 3/0/12 | menos recarga | RECARGA 50% + TANQUE leve |
| Bloodstone | 4400 → 4700 | 3/0/11 | cura pelo dano mágico | SALVA 20%; VOLTA 15% |
| Shiva's Guard | 4850 → 4500 | 3/0/12 · push 1 | armadura e onda que freia | ÁREA 15% + TRAVA leve em área |
| Kaya | 2050 → 2000 | 0/0/5 | amplia dano mágico | +força de EXPLODE e ÁREA do portador |
| Dagon | 2700 → 3000 | 0/0/6 · ⚠+3 early | dano mágico direto | EXPLODE 20% |
| Eul's Scepter | 2625 → 2600 | 0/1/6 | levanta a si ou o inimigo | FUGA 20% ou cancela a INI inimiga |
| Aether Lens | 2275 → 2100 | 0/0/5 | alcance de conjuração | mais chance de TRAVA/EXPLODE próprias e menos de ser vítima |
| Glimmer Cape | 2150 | 0/1/5 | invisibilidade e resistência | CURA 20% (salva aliado) |
| Force Staff | 2200 | 1/0/5 | empurra um herói | FUGA 20% para si ou aliado |
| Bloodthorn | 6250 | 0/2/15 | silêncio com críticos no alvo | TRAVA no alvo + o time ganha LETAL contra ele; FURA FUGA |
| Arcane Blink | 6800 | 0/0/16 · ⚠+2 early | salto e conjuração mais rápida | INI forte + RECARGA leve |
| Kaya and Sange | 4000 | 6/0/6 | dano mágico e resistência | TANQUE leve + força de EXPLODE |

#### Universais e híbridos

| Item | Ouro | Hoje | No Dota 2 | Proposta no Dotinha86 |
|---|---|---|---|---|
| Blink Dagger | 2250 | 2/2/2 · ⚠+3 mid | salto instantâneo | INI |
| Boots of Travel | 4500 → 2500 | 5/5/5 · push 5 | teleporte para qualquer creep | SPLIT 30% |
| Necronomicon | 4550 → 2700 | 5/5/5 · push 6 | invoca dois guerreiros | TROPA forte |
| Helm of the Dominator | 2550 | 3/3/3 · push 4 | domina um creep | TROPA média; FARM leve |
| Vladmir's Offering | 2450 → 2200 | 3/3/3 · push 3 | aura de roubo de vida e armadura | AURA (SALVA leve) + CERCO |
| Drum of Endurance | 1650 → 1625 | 2/2/2 · push 3 | acelera o time | AURA: INI e FUGA leves |
| Guardian Greaves | 5050 → 4350 | 5/5/5 · push 2 | cura e dissipa o time | CURA forte (também dissipa TRAVA) |
| Mekansm | 1775 | 2/2/2 · ⚠+2 mid | cura do time | CURA média |
| Pipe of Insight | 3725 | 4/4/4 · +5% late | barreira mágica do time | AURA: IMUNE parcial contra EXPLODE e ÁREA |
| Linken's Sphere | 4800 | 5/5/5 | bloqueia um feitiço alvo | IMUNE contra a 1ª TRAVA ou EXPLODE |
| Lotus Orb | 3850 | 4/4/4 | devolve feitiços e dissipa | REFLETE TRAVA/EXPLODE |
| Aeon Disk | 3000 | 3/3/3 · +4 late | escudo ao quase morrer | SALVA 50% |
| Solar Crest | 2625 → 2575 | 3/3/3 · push 1 | fortalece aliado ou enfraquece inimigo | o melhor aliado ganha LETAL leve; CERCO leve |
| Spirit Vessel | 2725 | 3/3/3 · push 1 | corta cura e drena vida | FURA SALVA por cura |
| Echo Sabre | 2700 | 6/0/2 (força) | golpe duplo com lentidão | INI leve + LETAL leve |
| Sange and Yasha | 4000 | 6/6/0 (força) | resistência e velocidade | TANQUE leve + FUGA leve |
| Overwhelming Blink | 6800 | 16/0/0 · ⚠+2 early | salto com lentidão em área | INI forte + TRAVA em área |

### 8.4 Iniciais (16)

| Item | Ouro | Hoje | No Dota 2 | Proposta |
|---|---|---|---|---|
| Iron Branch | 50 → 55 | +0,5 early | atributos mínimos | manter |
| Tango | 90 | +1 early | regeneração | CURA de rota (só early) |
| Healing Salve | 100 | +1 early | cura | CURA de rota (só early) |
| Bracer | 505 | 2/0/0 | atributos | manter |
| Wraith Band | 505 | 0/2/0 | atributos | manter |
| Null Talisman | 505 | 0/0/2 | atributos | manter |
| Magic Wand | 450 → 460 | 1/1/1 · +1 mid | cargas de cura em luta | SALVA 10% |
| Boots of Speed | 500 | 1/1/1 · push 1 | movimento | FUGA leve |
| Soul Ring | 805 | 3/0/0 | troca vida por mana | FARM leve |
| Orb of Corrosion | 925 → 880 | 0/3/0 · +1 early | lentidão e corrosão | TRAVA leve na rota |
| Urn of Shadows | 840 → 875 | 1/1/1 · push 1 · +1 mid | cura ou dano com cargas de abates | CURA que cresce com abates |
| Tranquil Boots | 925 → 900 | 1/1/1 · +2 mid | movimento e regeneração | CURA de rota + FARM leve |
| Arcane Boots | 1400 → 1500 | 0/0/6 | mana para o time | AURA: força de TRAVA/EXPLODE do time |
| Phase Boots | 1500 → 1450 | 1/6/0 | velocidade e dano | INI leve |
| Power Treads | 1400 | 2/2/2 · push 1 | troca de atributo | +2 no atributo principal do herói |
| Poor Man's Shield | 700 | 3/0/0 | bloqueio | TANQUE leve na rota |

## 9. Lotes

| Lote | Entrega | Prova |
|---|---|---|
| **0** Preços | preços de compra do 7.42 e venda pela metade, valendo só com a chave; montador e telas de preço | teste compara os 76 com a tabela da §6A; chave desligada = preços de hoje |
| **A** Regras de build | sem repetido, uma bota, famílias, só itens da função, mid com completos, passivas mortas, bots e montador | testes de cada regra; deck antigo abre marcado; bot nenhum fere regra |
| **B** Quatro fases | tempos, super-late, relógio, métricas e telas | partidas terminam; replay antigo abre |
| **C** Economia | ouro passivo, creeps, last hits, um farmador por trilha, tempo sem farm, XP e níveis, creeps super e mega, abate, sequência, assistência, morte, compra na hora | conta de cada regra testada; soma do ouro confere no replay |
| **D** Sequência de compra/venda | botão, tela, venda manual, salvar no deck e na defesa (migração) | venda só quando marcada; ouro e inventário conferem; seu playtest |
| **E** Barracas | estrutura e super/mega creeps | toda partida termina com trono derrubado |
| **F** Counters | relações, efeito, telas e a sua lista curada | simetria testada; relação desligada = resultado igual |
| **G** Itens na luta | INI, TRAVA, LETAL, TANQUE, SALVA, FUGA, FURA, IMUNE, EXPLODE, ÁREA, REFLETE, RECARGA | um teste por mecânica, inclusive com o item quebrado |
| **H** Itens de time e mapa | AURA, CURA, CERCO, TROPA, SPLIT, FARM, VOLTA | um teste por mecânica |
| **I** Telas e textos | placar por fase, Manual, Guia, nota de patch | testes `web`; seu playtest |
| **J** Derivados | chance de vitória, índice de força e defesas (migração), tempo de cálculo | `test_winchance`; relatório da Carreira, **sem calibrar bots** |

Cada lote B a H termina com um playtest curto seu, com roteiro entregue antes.

**Isolamento:** chave `COMBAT_V2` desligada por padrão, inclusive para as regras de build, para não entrar na publicação em
andamento (PLAN-073). **Recuperação:** um commit local por lote, com a sua autorização; desligar a chave volta ao motor atual.

**Fora do escopo:** calibração, buyback, deny, Roshan, habilidades de herói, publicação.

### Riscos

- É um motor quase novo: economia, builds e fases mudam ao mesmo tempo. Por isso os lotes são testados um a um.
- Carreira e Ranked mudam de dificuldade, e o plano não calibra.
- Itens por função podem deixar cartas do jogador sem uso na posição em que ele as usava.
- Mais eventos por partida: o replay cresce e o índice de força fica mais lento. Medir no lote C.
- Cerca de 180 relações de counter (60 heróis × 3 vantagens) são trabalho de curadoria; dá para começar com poucas.
- Tempo sem farm e um farmador por trilha: economia curta no late e suportes muito pobres no early (§4.4).
- O PLAN-074 (outra conversa) mexe em item quebrado e telas de combate: conferir antes de editar os mesmos arquivos.

## 10. Itens por função (rascunho para você corrigir)

Proposta minha, pelo uso comum no Dota 2. 1 Carry · 2 Mid · 3 Offlane · 4 Suporte · 5 Suporte duro. "●" = pode equipar.

### Iniciais

| Item | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Arcane Boots | · | · | ● | ● | ● |
| Boots of Speed | ● | ● | ● | ● | ● |
| Bracer | · | ● | ● | ● | · |
| Healing Salve | ● | ● | ● | ● | ● |
| Iron Branch | ● | ● | ● | ● | ● |
| Magic Wand | ● | ● | ● | ● | ● |
| Null Talisman | · | ● | · | ● | ● |
| Orb of Corrosion | ● | · | ● | ● | · |
| Phase Boots | ● | ● | ● | · | · |
| Poor Man's Shield | ● | · | ● | · | · |
| Power Treads | ● | ● | ● | · | · |
| Soul Ring | · | ● | ● | · | · |
| Tango | ● | ● | ● | ● | ● |
| Tranquil Boots | · | · | ● | ● | ● |
| Urn of Shadows | · | · | ● | ● | ● |
| Wraith Band | ● | ● | · | · | · |

### Completos

| Item | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Abyssal Blade | ● | · | ● | · | · |
| Aeon Disk | · | ● | · | ● | ● |
| Aether Lens | · | ● | · | ● | ● |
| Aghanim's Scepter | ● | ● | ● | ● | ● |
| Arcane Blink | · | ● | · | ● | ● |
| Armlet of Mordiggian | ● | · | ● | · | · |
| Assault Cuirass | ● | · | ● | · | · |
| Battle Fury | ● | · | · | · | · |
| Black King Bar | ● | ● | ● | · | · |
| Blade Mail | · | ● | ● | · | · |
| Blink Dagger | ● | ● | ● | ● | ● |
| Bloodstone | · | ● | ● | · | · |
| Bloodthorn | · | ● | · | · | · |
| Boots of Travel | ● | ● | ● | · | · |
| Butterfly | ● | ● | · | · | · |
| Crimson Guard | · | · | ● | · | · |
| Daedalus | ● | ● | · | · | · |
| Dagon | · | ● | · | ● | · |
| Desolator | ● | ● | ● | · | · |
| Diffusal Blade | ● | ● | · | · | · |
| Disperser | ● | ● | · | · | · |
| Drum of Endurance | · | · | ● | ● | · |
| Echo Sabre | ● | ● | ● | · | · |
| Ethereal Blade | · | ● | · | ● | · |
| Eul's Scepter | · | ● | ● | ● | ● |
| Eye of Skadi | ● | ● | · | · | · |
| Force Staff | · | · | ● | ● | ● |
| Glimmer Cape | · | · | · | ● | ● |
| Guardian Greaves | · | · | ● | ● | ● |
| Heart of Tarrasque | ● | · | ● | · | · |
| Heaven's Halberd | · | · | ● | · | · |
| Helm of the Dominator | · | · | ● | ● | ● |
| Hurricane Pike | ● | ● | · | · | ● |
| Kaya | · | ● | · | · | · |
| Kaya and Sange | · | ● | ● | · | · |
| Linken's Sphere | ● | ● | · | · | · |
| Lotus Orb | · | · | ● | ● | ● |
| Manta Style | ● | ● | · | · | · |
| Mekansm | · | · | ● | ● | ● |
| Mjollnir | ● | ● | · | · | · |
| Monkey King Bar | ● | ● | · | · | · |
| Necronomicon | · | ● | ● | · | · |
| Nullifier | ● | ● | · | · | · |
| Octarine Core | · | ● | ● | ● | · |
| Overwhelming Blink | ● | · | ● | · | · |
| Pipe of Insight | · | · | ● | ● | ● |
| Radiance | ● | · | ● | · | · |
| Refresher Orb | · | ● | ● | ● | ● |
| Sange | ● | ● | ● | · | · |
| Sange and Yasha | ● | ● | ● | · | · |
| Satanic | ● | ● | · | · | · |
| Scythe of Vyse | · | ● | · | ● | ● |
| Shiva's Guard | · | ● | ● | · | · |
| Silver Edge | ● | ● | ● | · | · |
| Solar Crest | · | · | ● | ● | ● |
| Spirit Vessel | · | · | ● | ● | ● |
| Swift Blink | ● | ● | · | · | · |
| Vanguard | ● | · | ● | · | · |
| Vladmir's Offering | ● | · | ● | · | ● |
| Yasha | ● | ● | · | · | · |

**Itens disponíveis por posição (iniciais · completos):** pos 1: 10 e 32 · pos 2: 11 e 39 · pos 3: 14 e 36 · pos 4: 11 e 21 · pos 5: 9 e 19.

## 11. Decisões

**Já decididas por você:** fases 0–12, 12–25, 25–40 e 40+; sem farm em luta ou morto; um farmador por trilha, com
prioridade pela posição; cada função só libera os próprios itens; sequência de compra/venda manual, por botão; super e
mega creeps com o ouro atual do jogo; XP e níveis entram no plano; item quebrado ativa menos.

**Em aberto** (a recomendada primeiro):

| # | Decisão | Recomendado | Alternativa |
|---|---|---|---|
| D1 | Compra | **na hora em que o ouro dá** | manter lojas fixas |
| D2 | O que pode ser vendido | **só itens iniciais** | qualquer item |
| D3 | Evolução de item | **substitui e cobra a diferença** | vender o antigo na sequência |
| D4 | Decks antigos que ferem as regras | **marcar e ignorar o item na partida** | corrigir sozinho |
| D5 | Sequência de abates | **60 a 550** | 60 a 270 |
| D6 | Ouro confiável e não confiável | **dois bolsos** | um bolso só |
| D7 | Ouro do late | **manter a §4.4 e julgar no playtest** | subir o valor dos creeps no late |
| D8 | Counters | **lista curada por você** | calcular pelo OpenDota |
| D9 | Super-late comum (67%) | **aceitar e medir depois das barracas** | acelerar o push já |
| D10 | Barracas | **uma por trilha, obrigatória para o trono** | duas, ou opcional |
| D11 | Mecânica e passiva atual do item | **mecânica substitui** | somar as duas |
| D12 | Números | **chutes provisórios, sem calibrar** | calibrar no lote J |
| D13 | Aprovação | **por lote** | por plano |
| D14 | Tango e Healing Salve | **acabam aos 12 min** | ficam até serem vendidos |
| D15 | Tempo perdido por luta | **0,5 · 0,75 · 1,25 min** | o intervalo inteiro até a próxima luta |
| D16 | Carry igual ao mid e ao offlane | **aceitar; o farm do herói já os diferencia** | o 1 ganha 20% a mais por last hit |
| D17 | Creeps neutros (selva) | **fora desta versão** | quarto ponto de farm, para o próximo da fila |
| D18 | Preços | **adotar o 7.42, junto da chave** | manter os atuais |
| D19 | Poor Man's Shield, sem preço atual | **manter 700** | tirar do catálogo |
| D20 | Necronomicon | **manter no jogo, a 2.700** | manter a 4.550 |
| D21 | Raridade exigida | **não recalcular** | recalcular pelo preço novo |
| D22 | XP na trilha | **o acompanhante divide a XP** | só o farmador ganha XP |
| D23 | Efeito do nível na luta | **2% por nível e 4% por grau de ultimate** | nível só conta para ouro e XP de abate |
| D24 | Tabela de XP | **a do 7.42 (§4A.2)** | a anterior, do OpenDota |
| D25 | Tempo para voltar | **manter a conta atual, pelo relógio** | passar a crescer com o nível |
| D26 | Quanto o item quebrado ativa | **20% da chance normal, igual ao PLAN-074** | 50% da chance normal |

**Pendências:** BLOCKING: D1 a D26. RESOLVABLE: sua correção da lista de counters (§5.3), antes do lote F, e da
tabela de itens por função (§10), antes do lote A. DEFERRED: calibração, buyback, deny e valores finais de cada mecânica.
