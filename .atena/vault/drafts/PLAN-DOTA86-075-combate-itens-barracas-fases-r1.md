---
id: PLAN-DOTA86-075
title: Combate: mecânicas de itens, barracas com super/mega creeps e fases da partida
status: DRAFT r1. Nada aprovado, nada implementado.
approval_mode: unconfigured (recomendado: por lote)
levantado em: 2026-12-08, HEAD `f9d265d`
participação: Atena, com o procedimento de Miyazaki (design de jogo) consultado em sequência pelo mesmo assistente. Sem revisão independente.
---

# PLAN-DOTA86-075 · r1

## Exemplos práticos: como a mecânica vai ficar

**Nada disto existe no jogo ainda.** As cenas abaixo são ilustrativas, montadas à mão, não saíram de simulação. Os
números das mecânicas são chutes para o exemplo; os preços, o ouro e a conta do abate são os de hoje.

### Como uma luta vai correr

| Passo | O que acontece | Mecânicas que entram |
|---|---|---|
| 1. Abertura | os times se encontram e as auras valem para quem está na luta | INI, AURA |
| 2. Quem abate | sorteio pelo poder vivo de cada lado | LETAL, TRAVA |
| 3. Quem morre | sorteio da vítima | TANQUE |
| 4. Defesa da vítima | antes de morrer, ela tenta escapar | IMUNE, FUGA, SALVA (FURA anula) |
| 5. Depois do abate | efeitos em cadeia e chance de fuga | REFLETE, ÁREA, CURA |
| 6. Fim da luta | push, ouro e tempo de volta | CERCO, TROPA, SPLIT, FARM, VOLTA |

Os passos 2 a 5 se repetem até um lado cair inteiro ou fugir, como hoje.

### Exemplo 1: Blink Dagger abre a luta

Luta 3x3 com os dois times somando 300 de poder.

- **Hoje:** cada lado tem **50%** de fazer o primeiro abate. O Blink só soma atributo, e a passiva "+3 mid" da carta não conta.
- **Com a mecânica:** no primeiro lance, o time do Blink conta com +25% de poder. Como a diferença de poder pesa elevada à quarta potência, a chance do 1º abate sobe para cerca de **71%**. Do 2º lance em diante volta ao normal.
- **Na batalha:** "Blink! Axe inicia no meio."

### Exemplo 2: Butterfly contra Monkey King Bar

Três heróis de mesmo poder; um deles carrega a Butterfly.

| Situação | Chance de o dono da Butterfly ser a vítima |
|---|---|
| Hoje, e sem a mecânica | 33% |
| Com TANQUE 35% (Butterfly) | cerca de 25% |
| Quem ataca tem MKB (FURA) | volta a 33% |

**O que muda na montagem do deck:** se o adversário usa Butterfly, o MKB passa a ser a resposta.

### Exemplo 3: Aeon Disk e Nullifier

- O carry é sorteado como vítima. O Aeon Disk rola SALVA de 50%.
- Se salvar: ninguém morre nesse lance, e a batalha mostra "Aeon Disk salvou o Medusa".
- Se quem ataca tiver Nullifier, o Aeon Disk não rola: o carry morre.
- O Refresher no portador permitiria usar um efeito de "uma vez por luta" duas vezes.

### Exemplo 4: uma teamfight 5x5 no late

Min 36, meio. É assim que a lista de eventos ficaria:

1. "Blink! Seu offlane inicia."
2. "BKB! O carry inimigo ignora o Scythe of Vyse."
3. "Seu mid abate o suporte inimigo."
4. "Force Staff salvou o seu suporte."
5. "Mjollnir: o raio pega um segundo inimigo."
6. "Blade Mail devolve: seu carry abate o offlane deles e cai junto."
7. "Você venceu a luta: 4 abates a 1. Necronomicon bate junto na T3."

### Exemplo 5: contra o quê comprar o quê

| O adversário usa | Resposta | Por quê |
|---|---|---|
| Butterfly | Monkey King Bar | FURA a evasão |
| Aeon Disk, Eul, Glimmer Cape | Nullifier | FURA SALVA e FUGA |
| Scythe of Vyse, Bloodthorn | Black King Bar ou Linken's Sphere | IMUNE ao controle (a Abyssal Blade atravessa) |
| Satanic, Bloodstone | Spirit Vessel ou Eye of Skadi | cortam a cura |
| Dagon, Ethereal, Radiance | Pipe of Insight | protege o time do estouro e da área |
| Push de invocações | Crimson Guard | reduz o dano de cerco |

### Exemplo 6: barracas, super creeps e mega creeps

| Minuto | O que aconteceu | O que muda |
|---|---|---|
| 24 | sua equipe derruba a T3 do meio | a barraca do meio fica exposta e o late começa |
| 27 | cai a barraca inimiga do meio | **"Super creeps no meio"** |
| 27 em diante | a cada confronto em que você não tem menos vivos | a onda tira 0,2 do trono (de 8) |
| 41 | cai a barraca de cima | super creeps em duas trilhas: até 0,4 por confronto |
| 47 | cai a barraca de baixo | **"Mega creeps"**: 0,8 por confronto, sem condição, e +25% de push |

- Uma trilha de super creeps pressiona, mas não acaba o jogo sozinha: tirar os 8 do trono levaria 40 confrontos.
- Os mega creeps sozinhos derrubam um trono inteiro em 10 confrontos, cerca de 22 minutos de partida.
- Antes do late a onda não toca no trono.

### Exemplo 7: early, mid e late numa partida

| Fase | Relógio | Confrontos | Lojas | Como termina |
|---|---|---|---|---|
| Early | 0 a 12 | 4 rodadas das 3 rotas (min 0, 3, 6, 9) | inicial | aos 12 min |
| Mid | 12 a 30 | cerca de 11, de 1x1 a 3x3 na maioria | no começo do mid | aos 30 min, ou quando uma T3 cai depois dos 20 |
| Late | 30 em diante | lutas grandes até o trono cair | no começo do late e a cada 10 min | trono derrubado |

**Ouro do carry (posição 1, herói de farm 1,0):**

- Hoje: 4.500 caem de uma vez no fim do early e 15.400 no fim do mid.
- Proposta: cerca de 1.100 por rodada no early e 1.400 por confronto no mid, com o mesmo total. O ouro passa a subir na tela durante a fase; as compras continuam acontecendo nas lojas.
- Com Battle Fury (FARM 20%): cerca de 280 a mais por confronto no mid.

**Placar por fase na tela da batalha (modelo):**

| Fase | Abates (você × eles) | Torres derrubadas | Ouro de vantagem | Quem ganhou a fase |
|---|---|---|---|---|
| Early | 6 × 4 | 1 × 0 | +1.800 | Você |
| Mid | 9 × 12 | 2 × 4 | −3.500 | Adversário |
| Late | 14 × 7 | 5 × 1, mais 2 barracas | +6.200 | Você |

## 0. O essencial

1. **9 itens têm uma passiva que nunca ativa**, mas a carta a mostra ao jogador. É um defeito de hoje.
2. Hoje nenhum item **faz** nada na luta: só soma atributo, push e um bônus de poder por fase.
3. Proposta: **19 mecânicas** reaproveitáveis, ligadas aos pontos que a luta já tem (abate, vítima, fuga, push, ouro, volta).
4. **Barraca** em cada trilha, entre a T3 e o trono; derrubada dá super creeps, as três dão mega creeps.
5. **Fases** com início por tempo ou por objetivo, ouro pingando durante a fase e placar por fase na batalha.
6. Tudo atrás de uma chave, sem calibração de números (sua decisão anterior). Valores abaixo são **chutes iniciais**.

## 1. Como é hoje

| Ponto | Comportamento | Onde |
|---|---|---|
| Item na luta | atributos viram poder; `push` entra no empurrão; passiva é "+N" ou "+X%" de poder numa fase | `engine/dota86/power.py` |
| Abate | sorteio pelo poder vivo; quem tem menos poder morre mais; lado em menor número foge em 35% | `fights.py` `fight` |
| Estruturas | T1, T2, T3 por trilha e um trono. **Não há barracas nem creeps** | `rules.py` `FIGHT_*` |
| Early | 0 a 10 min, 3 rodadas das 3 rotas | `FIGHT_EARLY_*` |
| Mid | 10 a 25 min, um confronto a cada 1,7 min | `FIGHT_MID_END` |
| Late | 25 min em diante, um confronto a cada 2,2 min | `FIGHT_STEP` |
| Ouro | em bloco no fim do early e do mid; **nada no late** | `close_phase` |
| Lojas | inicial, fim do early, fim do mid. Item completo só na última (exceto Drum e Vanguard) | `SHOPS`, `MID_COMPLETE_ITEMS` |

### 1.1 Passivas mortas (conferido por script)

Item completo só entra no inventário no late, então passiva de early ou mid nunca conta:
**Armlet, Dagon, Swift Blink, Overwhelming Blink, Arcane Blink** (early) e
**Blink Dagger, Mekansm, Battle Fury, Silver Edge** (mid).
Os bots também dão valor a essas passivas ao escolher itens (`builders._value`, `pve.py`).

### 1.2 Medição (1.500 partidas, motor atual, decks "com critério", itens na raridade padrão)

| Medida | Resultado |
|---|---|
| Fase em que termina | late 99,3%, mid 0,7% |
| Confrontos por fase (média) | early 9 · mid 9 · late 8,6 |
| Duração em minutos (10% · mediana · 90% · máximo) | 32 · 43 · 50 · 67 |
| Torres caídas, de 18 (fim do early · fim do mid) | 1,35 · 4,43 |
| Heróis que fecham 0 · 1 · 2 · 3 · 4 · 5+ completos | 1% · 31% · 30% · 25% · 13% · 1% |

## 2. Mecânicas de itens

### 2.1 Princípios
- A mecânica **substitui** a passiva de fase atual; atributos e `push` continuam.
- Nem todo item precisa de mecânica: itens simples continuam só de atributo.
- Valor multiplicado pelo potencial da raridade (e pelos 20% do item quebrado, se o PLAN-074 for aprovado).
- Aura e cura de time contam **uma vez por item** no time, como no Dota.
- Efeito de "uma vez" recarrega a cada confronto.
- Cada disparo fica gravado no replay (`procs`) e aparece na batalha ("BKB!", "Aegis do Aeon Disk").

### 2.2 Vocabulário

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
| FARM | Economia | mais ouro até o fim da fase |
| RECARGA | Repetição | usa duas vezes uma mecânica "1 vez por luta" |
| VOLTA | Renascimento | tempo de volta menor |

### 2.3 Itens completos (60)

"Hoje": atributos Força/Agilidade/Inteligência · push · passiva. ⚠ = passiva que nunca ativa.
A coluna do Dota 2 vem do meu conhecimento do jogo (não conferi o patch atual); Necronomicon e Poor Man's Shield, ao que sei, já saíram do Dota 2.

#### Força

| Item | Ouro | Hoje | No Dota 2 | Proposta no Dotinha86 |
|---|---|---|---|---|
| Heart of Tarrasque | 5000 | 12/0/0 · +6 late | muita vida e regeneração | TANQUE forte; VOLTA 10% |
| Black King Bar | 4050 | 10/0/2 · +8% late | imunidade a magia por alguns segundos | IMUNE (1 vez por luta) |
| Assault Cuirass | 5125 | 12/4/0 · push 2 | armadura do time, quebra armadura inimiga e das torres | AURA (TANQUE leve no time) + CERCO 20% |
| Satanic | 5050 | 12/3/0 | roubo de vida enorme no ativo | SALVA 30% depois de o portador matar |
| Abyssal Blade | 6250 | 15/5/0 | atordoa um alvo, até em imunidade | TRAVA forte que atravessa IMUNE |
| Radiance | 4700 | 11/2/0 · push 1 | queima em área, farm e cegueira | ÁREA 20% + FARM 10% |
| Heaven's Halberd | 3550 | 9/2/0 | desarma um inimigo | TRAVA no inimigo com mais LETAL (reduz o peso dele) |
| Crimson Guard | 3725 | 9/0/2 | bloqueio de dano para o time | AURA TANQUE contra LETAL; defende torre (CERCO inimigo −15%) |
| Blade Mail | 2100 | 5/0/2 | devolve o dano recebido | REFLETE 20% |
| Armlet of Mordiggian | 2500 | 6/1/0 · ⚠+3 early | ganha força drenando vida | LETAL médio, mas TANQUE negativo |
| Vanguard | 1700 | 4/0/0 | bloqueio de dano | TANQUE leve, mais forte no early e mid |
| Sange | 2050 | 5/1/0 | resistência a lentidão, roubo de vida | TANQUE leve |

#### Agilidade

| Item | Ouro | Hoje | No Dota 2 | Proposta no Dotinha86 |
|---|---|---|---|---|
| Butterfly | 4975 | 0/12/0 | evasão e velocidade de ataque | TANQUE 35% contra ataque (MKB fura) + LETAL leve |
| Daedalus | 5150 | 2/12/0 · +6% late | crítico | LETAL forte |
| Eye of Skadi | 5300 | 4/13/4 | atributos e lentidão com redução de cura | TRAVA leve; anula CURA e SALVA por roubo de vida |
| Manta Style | 4650 | 2/11/1 | cria ilusões e dissipa efeitos | FUGA 20% (dissipa TRAVA) + CERCO 10% |
| Desolator | 3500 | 0/8/0 · push 2 | reduz armadura, inclusive de torres | CERCO 25% + LETAL leve |
| Monkey King Bar | 4975 | 1/12/0 | acerto certeiro contra evasão | FURA evasão + LETAL |
| Battle Fury | 4100 | 2/10/0 · push 1 · ⚠+3 mid | farm rápido e dano em área | FARM 20%; ÁREA leve |
| Mjollnir | 5600 | 0/13/1 | corrente de raios, velocidade de ataque | ÁREA 25% + CERCO 10% |
| Diffusal Blade | 2500 | 0/6/2 | queima mana e deixa lento | TRAVA leve; −50% de SALVA/RECARGA no alvo |
| Yasha | 2050 | 1/5/0 | velocidade | FUGA leve |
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
| Scythe of Vyse | 5675 | 0/3/14 | transforma o inimigo em porco | TRAVA forte no melhor inimigo |
| Octarine Core | 4800 | 3/0/12 | menos recarga | RECARGA 50% + TANQUE leve |
| Bloodstone | 4400 | 3/0/11 | cura pelo dano mágico | SALVA 20%; VOLTA 15% |
| Shiva's Guard | 4850 | 3/0/12 · push 1 | armadura e onda que freia | ÁREA 15% + TRAVA leve em área |
| Kaya | 2050 | 0/0/5 | amplia dano mágico | +força de EXPLODE e ÁREA do portador |
| Dagon | 2700 | 0/0/6 · ⚠+3 early | dano mágico direto | EXPLODE 20% |
| Eul's Scepter | 2625 | 0/1/6 | levanta a si ou o inimigo | FUGA 20% ou cancela a INI inimiga |
| Aether Lens | 2275 | 0/0/5 | alcance de conjuração | mais chance de TRAVA/EXPLODE próprias e menos de ser vítima |
| Glimmer Cape | 2150 | 0/1/5 | invisibilidade e resistência | CURA 20% (salva aliado) |
| Force Staff | 2200 | 1/0/5 | empurra um herói | FUGA 20% para si ou aliado |
| Bloodthorn | 6250 | 0/2/15 | silêncio com críticos no alvo | TRAVA no alvo + o time ganha LETAL contra ele; FURA FUGA |
| Arcane Blink | 6800 | 0/0/16 · ⚠+2 early | salto e conjuração mais rápida | INI forte + RECARGA leve |
| Kaya and Sange | 4000 | 6/0/6 | dano mágico e resistência | TANQUE leve + força de EXPLODE |

#### Universais e híbridos

| Item | Ouro | Hoje | No Dota 2 | Proposta no Dotinha86 |
|---|---|---|---|---|
| Blink Dagger | 2250 | 2/2/2 · ⚠+3 mid | salto instantâneo | INI |
| Boots of Travel | 4500 | 5/5/5 · push 5 | teleporte para qualquer creep | SPLIT 30% |
| Necronomicon | 4550 | 5/5/5 · push 6 | invoca dois guerreiros | TROPA forte |
| Helm of the Dominator | 2550 | 3/3/3 · push 4 | domina um creep | TROPA média; FARM leve |
| Vladmir's Offering | 2450 | 3/3/3 · push 3 | aura de roubo de vida e armadura | AURA (SALVA leve) + CERCO |
| Drum of Endurance | 1650 | 2/2/2 · push 3 | acelera o time | AURA: INI e FUGA leves |
| Guardian Greaves | 5050 | 5/5/5 · push 2 | cura e dissipa o time | CURA forte (também dissipa TRAVA) |
| Mekansm | 1775 | 2/2/2 · ⚠+2 mid | cura do time | CURA média |
| Pipe of Insight | 3725 | 4/4/4 · +5% late | barreira mágica do time | AURA: IMUNE parcial contra EXPLODE e ÁREA |
| Linken's Sphere | 4800 | 5/5/5 | bloqueia um feitiço alvo | IMUNE contra a 1ª TRAVA ou EXPLODE |
| Lotus Orb | 3850 | 4/4/4 | devolve feitiços e dissipa | REFLETE TRAVA/EXPLODE |
| Aeon Disk | 3000 | 3/3/3 · +4 late | escudo ao quase morrer | SALVA 50% |
| Solar Crest | 2625 | 3/3/3 · push 1 | fortalece aliado ou enfraquece inimigo | o melhor aliado ganha LETAL leve; CERCO leve |
| Spirit Vessel | 2725 | 3/3/3 · push 1 | corta cura e drena vida | FURA SALVA por cura |
| Echo Sabre | 2700 | 6/0/2 (força) | golpe duplo com lentidão | INI leve + LETAL leve |
| Sange and Yasha | 4000 | 6/6/0 (força) | resistência e velocidade | TANQUE leve + FUGA leve |
| Overwhelming Blink | 6800 | 16/0/0 · ⚠+2 early | salto com lentidão em área | INI forte + TRAVA em área |

### 2.4 Iniciais (16)

| Item | Ouro | Hoje | No Dota 2 | Proposta |
|---|---|---|---|---|
| Iron Branch | 50 | +0,5 early | atributos mínimos | manter |
| Tango | 90 | +1 early | regeneração | CURA de rota (só early) |
| Healing Salve | 100 | +1 early | cura | CURA de rota (só early) |
| Bracer | 505 | 2/0/0 | atributos | manter |
| Wraith Band | 505 | 0/2/0 | atributos | manter |
| Null Talisman | 505 | 0/0/2 | atributos | manter |
| Magic Wand | 450 | 1/1/1 · +1 mid | cargas de cura em luta | SALVA 10% |
| Boots of Speed | 500 | 1/1/1 · push 1 | movimento | FUGA leve |
| Soul Ring | 805 | 3/0/0 | troca vida por mana | FARM leve |
| Orb of Corrosion | 925 | 0/3/0 · +1 early | lentidão e corrosão | TRAVA leve na rota |
| Urn of Shadows | 840 | 1/1/1 · push 1 · +1 mid | cura ou dano com cargas de abates | CURA que cresce com abates |
| Tranquil Boots | 925 | 1/1/1 · +2 mid | movimento e regeneração | CURA de rota + FARM leve |
| Arcane Boots | 1400 | 0/0/6 | mana para o time | AURA: força de TRAVA/EXPLODE do time |
| Phase Boots | 1500 | 1/6/0 | velocidade e dano | INI leve |
| Power Treads | 1400 | 2/2/2 · push 1 | troca de atributo | +2 no atributo principal do herói |
| Poor Man's Shield | 700 | 3/0/0 | bloqueio | TANQUE leve na rota |

## 3. Barracas, super creeps e mega creeps

**Proposta.** Uma barraca por trilha e por lado, entre a T3 e o trono (T1, T2, T3, Barraca, Trono).
O Dota tem duas por trilha (melee e ranged); uma só já entrega a decisão e cabe no minimapa.

| Estado | Condição | Efeito |
|---|---|---|
| Normal | nenhuma barraca inimiga caída | igual a hoje |
| **Super creeps** | barraca inimiga de uma trilha caída | a cada confronto, a onda bate no trono por aquela trilha, se o atacante não tiver menos vivos que o defensor |
| **Mega creeps** | as três barracas inimigas caídas | a onda bate a cada confronto, sem condição e mais forte; +25% no push do time |

Chutes iniciais: barraca com 5 de vida; super 0,2 por confronto e por trilha; mega 0,8 por confronto.
O trono continua com 8 e passa a exigir a barraca da trilha no chão. Não há regeneração.

Outras regras: a barraca pode cair já no mid. A onda só bate no trono no late, porque no mid o trono continua exigindo o
time inimigo morto. Com as ondas, a partida tende a acabar mesmo sem uma luta decisiva; os cortes dos 45 e 70 min
continuam como garantia.

**Na tela:** barraca no minimapa, aviso "Super creeps no meio" e "Mega creeps", linha no log e no resumo.
**Replay:** campos novos (`structures.barracks`, `hp[lado].rax`), sem mexer nos antigos, para replays gravados continuarem abrindo.

## 4. Early, mid e late

Entendi "melhorar a contagem" como: **quando cada fase começa, como o relógio e o ouro correm e como a tela conta o
que aconteceu em cada uma**. Se era outra coisa, diga antes do lote B.

| Ponto | Hoje | Proposta |
|---|---|---|
| Early | 0–10, 3 rodadas | **0–12**, 4 rodadas |
| Mid | 10–25 | **12–30**; vira late antes se uma T3 cair (nunca antes dos 20) |
| Late | 25+ | **30+**, ou pela T3 |
| Ouro | bloco no fim da fase | **pinga a cada confronto**, mesmo total por fase |
| Late sem ouro | sim | ouro no late e **loja a cada 10 min** |
| Item completo antes do late | só Drum e Vanguard | também **Blink Dagger, Mekansm, Armlet, Dagon e Battle Fury** |
| Tela | "Mid · 18 min" | barra das três fases e **placar por fase** (abates, torres, ouro, quem ganhou a fase) |

Passivas mortas: os cinco itens acima passam a poder ser comprados no mid; Swift, Overwhelming, Arcane Blink e Silver
Edge passam a valer no late.

## 5. Lotes

| Lote | Entrega | Prova |
|---|---|---|
| **A** Passivas mortas | os 9 itens corrigidos (dados e lista do mid) | teste que reprova qualquer passiva inalcançável |
| **B** Fases | tempos, ouro contínuo, loja do late, placar por fase | partidas terminam; replay antigo abre; seu playtest |
| **C** Barracas | estrutura, super/mega creeps, minimapa e log | toda partida termina com trono derrubado; seu playtest |
| **D** Mecânicas da luta | base de efeitos e INI, TRAVA, LETAL, TANQUE, SALVA, FUGA, FURA, IMUNE, EXPLODE, ÁREA, REFLETE, RECARGA; `procs` na batalha | um teste por mecânica |
| **E** Mecânicas de time e mapa | AURA, CURA, CERCO, TROPA, SPLIT, FARM, VOLTA e iniciais | um teste por mecânica |
| **F** Textos | texto da carta, Manual, Guia, Montador, nota de patch | `test:cards`, `test:manual`, seu playtest |
| **G** Reajuste dos derivados | chance de vitória, índice de força e defesas (migração), tempo de cálculo | `test_winchance`; relatório da Carreira, **sem calibrar bots** |

Ordem: fases e barracas vêm antes porque várias mecânicas dependem delas (TROPA, CERCO, ritmo do ouro).

**Isolamento:** chave `COMBAT_V2` desligada por padrão, para não vazar na publicação em andamento (PLAN-073). O lote A
é correção e pode ir sem chave.

**Recuperação:** cada lote é um commit local próprio, com sua autorização; desligar a chave volta ao motor atual.

**Fora do escopo:** calibração, Roshan, buyback, habilidades de herói, balancear preços, publicar.

## 6. Riscos

- **Carreira e Ranked mudam de dificuldade** quando a chave ligar; o PLAN-070 já a deixou difícil, sem calibração.
- Mais sorteios por luta: cálculo do índice de força mais lento (hoje cerca de 7 ms por partida; medir no lote D).
- Muitas mecânicas de uma vez dificultam saber qual está forte demais: por isso um teste e um contador de disparos por mecânica.
- Partidas podem ficar mais longas com a barraca (+5 de vida por trilha); a duração na janela (~35 s) precisa ser medida.
- O PLAN-074 (outra conversa) mexe em item quebrado e nas telas de combate: conferir antes de editar os mesmos arquivos.

## 7. Decisões (a recomendada primeiro)

| # | Decisão | Recomendado | Alternativa |
|---|---|---|---|
| D1 | Passivas mortas | **corrigir já (lote A)** | esperar as mecânicas |
| D2 | Mecânica e passiva atual | **mecânica substitui** | somar as duas |
| D3 | Quantos itens com mecânica | **todos os completos**, em dois lotes | só 20 mais icônicos |
| D4 | Barracas por trilha | **uma** | duas (melee e ranged) |
| D5 | Barraca obrigatória para o trono | **sim** | opcional, como no Dota |
| D6 | Fases | **tempo + objetivo (12 / 30 / T3)** | só tempo |
| D7 | Completos no mid | **cinco itens de timing** (muda a regra do PLAN-002 §9) | loja de mid com qualquer completo |
| D8 | Late | **ouro contínuo e loja a cada 10 min** | como hoje |
| D9 | Números | **chutes provisórios, sem calibrar** | calibrar no lote G |
| D10 | Aprovação | **por lote** | por plano |

**Pendências:** BLOCKING: D1 a D10 e o sentido de "contagem" (§4). DEFERRED: calibração e valores exatos de cada mecânica
(definidos na spec de cada lote).
