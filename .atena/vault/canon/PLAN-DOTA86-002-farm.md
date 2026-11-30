# PLAN-DOTA86-002 — Farm de ouro e ordem de build

Status: **APROVADO r3** (r2 aprovado em 2026-11-30; r3 acrescenta loja inicial, itens iniciais e loja do late, aprovados no mesmo dia; ver §9)
Data: 2026-11-30
Base: PLAN-DOTA86-001 r1.1 (canon) + execução r2 do M0 (aprovada em 2026-11-30)
Pedido: "assim como tem um cálculo de push, ter um cálculo de farm de gold, necessário para comprar os itens para os heróis. A ordem de build é setada de acordo com a ordem dos itens colocados para o herói na hora de montar o deck."

---

## 1. Ideia em uma frase

Hoje os 6 itens contam desde o início, e um multiplicador fixo por fase (×0,5 / ×1,0 / ×1,3) **finge** o farm. A proposta substitui esse fingimento por farm de verdade: cada herói ganha **ouro da partida** em cada fase, compra os itens **na ordem em que foram colocados no deck** e só ganha o poder de um item depois de comprá-lo.

Cada duelo passa a gerar **duas coisas**: push (barra) e ouro (farm), com a mesma estrutura de cálculo.

## 2. Como funcionaria (proposta)

### 2.1 Linha do tempo da partida

```
EARLY (lanes)          → loja → MID (lanes + 3v3)          → loja → LATE (5v5)
herói puro, sem itens         itens comprados no fim do early       itens comprados no fim do mid
ganha ouro do early           ganha ouro do mid                     (ouro do late não é usado)
```

- **Duas lojas**: no fim do early e no fim do mid. O que é comprado numa loja vale a partir da fase seguinte.
- **Early sem itens**: a fase de lane é decidida pelo herói, pelo pro, pela sinergia e pela tática. Como o MVP só tem itens finais (D10), não há o que comprar com o ouro inicial. Isso é legível ("lane é herói puro") e valoriza os heróis de curva early.
- O **ouro é por herói**, como no Dota, não um caixa do time.
- O ouro da partida **não é** a moeda da economia (pontos). Ele zera a cada partida. Na interface, chamar de "ouro da partida" para não confundir.

### 2.2 Cálculo do ouro (paralelo ao push)

```
ouro do herói na fase = renda base da posição na fase
                      × farm do herói
                      × modificador da tática
                      + bônus dos duelos que ele venceu
                      + bônus de recuperação (se o time está atrás na barra)
```

| Peça | Proposta | Por quê |
|---|---|---|
| **Renda base por posição** | Prioridade de farm do Dota: pos 1 > 2 > 3 > 4 > 5 (tabela em §2.4) | O carry precisa de mais ouro; o suporte vive com pouco |
| **Farm do herói** | Novo atributo, como o push: multiplicador de 0,8 a 1,3, derivado do GPM médio real (OpenDota) e revisado à mão | Anti-Mage e Medusa farmam muito; Lion e Witch Doctor pouco |
| **Bônus de duelo** | O vencedor de um duelo ganha `peso de ouro × margem`, a mesma margem do push, dividido entre os heróis do duelo | "Quem mata, farma": liga o PW ao ouro, como a conversa do áudio liga o PW ao push |
| **Recuperação** | O lado atrás na barra ao fim de uma fase ganha +10–15% de ouro | Freio de bola de neve (§5) |
| **Tática** | "Farmar para o late" ganha ouro extra; "Push cedo" ganha ouro de torre quando empurra | As táticas passam a agir pelo ouro, que é mais temático (§2.5) |

### 2.3 Ordem de build (deck)

- A **ordem dos itens no slot = ordem de compra**. O item 1 é comprado primeiro.
- **Ordem estrita, sem pular**: se o ouro não dá para o próximo item, o herói **guarda** o ouro até a próxima loja. Isso torna a ordem uma decisão real:
  - itens baratos primeiro: poder mais cedo, teto menor;
  - item caro primeiro: nada no mid e um pico forte no late.
- **Exceção**: item com durabilidade 0 é **pulado** na loja. Senão um item quebrado travaria a build inteira.
- O ouro que sobra fica guardado para a próxima loja.

Exemplo de log (mantém a leitura de "super trunfo"):

```
[LOJA fim do early] Faceless Void (XBOCT): 4.380 de ouro → compra Battle Fury (4.100) | guarda 280 | próximo: Butterfly (4.975)
[LOJA fim do early] Lion (LighTofHeaveN): 1.720 de ouro → não compra | próximo: Glimmer Cape (2.150), faltam 430
```

### 2.4 Números iniciais (para o simulador calibrar)

Escala inspirada no Dota real (early ≈ 0–12 min, mid ≈ 12–30 min):

| Posição | Ouro no early | Ouro no mid | Total até o late | Itens típicos até o late |
|---|---|---|---|---|
| 1 | 4.500 | 11.000 | ~15.500 | 3–4 grandes |
| 2 | 4.000 | 9.500 | ~13.500 | 3 |
| 3 | 3.200 | 7.500 | ~10.700 | 2–3 |
| 4 | 2.200 | 5.000 | ~7.200 | 2 |
| 5 | 1.600 | 3.800 | ~5.400 | 1–2 baratos |

Esses valores **substituem** o multiplicador de item por fase. O item passa a valer ×1,0 quando comprado e 0 antes disso. As curvas dos heróis precisarão ser recalibradas com `tools/calibrate.py`.

### 2.5 Táticas revisadas

| Tática | Hoje | Proposta |
|---|---|---|
| Equilibrada | ×1,02 em tudo | sem mudança |
| Push cedo | PW early ×1,12, push ×1,2 | mantém e acrescenta **ouro de torre**: +X de ouro para o time a cada empurrão vencido no early e no mid |
| Farmar para o late | PW early ×0,9, late ×1,3 | PW early ×0,9 e **+20% de ouro** no early e no mid; o late ×1,3 sai, porque o farm passa a fazer esse papel |
| Gank mid | PW mid ×1,12, peso do mid ×1,5 | mantém e acrescenta **bônus de ouro para o mid** quando vence o duelo de mid |

## 3. Recomendação importante: custo e raridade

Hoje a raridade define o poder do item (comum 6, rara 9, épica 12 no atributo principal) e é arbitrária em relação ao Dota. Por exemplo, Swift Blink (≈6.800 de ouro no Dota) e Disperser (≈6.100) são "comuns" na semente, e Vanguard (≈1.700) também.

Com ouro na partida, o **custo vira o eixo natural de poder**: item caro é mais forte, mas chega mais tarde. Recomendo:

1. **Custo do item = custo aproximado do Dota** (com curadoria por patch, como as curvas de herói).
2. **Atributos do item proporcionais ao custo**: valor por ouro parecido entre itens, com variação pequena para dar identidade.
3. **Raridade desacoplada do poder**, como no CS86, onde a raridade representa edição e valor colecionável. Um BKB comum e um BKB "edição TI" teriam o **mesmo atributo e o mesmo custo**.

Assim o equilíbrio fica no custo (fácil de balancear) e a raridade continua valendo como coleção sem virar pay-to-win.

### 3.1 Regra aprovada: a raridade só mexe na durabilidade

- **Único efeito mecânico da raridade**: a durabilidade máxima da carta de item (comum 3, rara 4, épica 5).
- **Queima**: a carta queimada **doa a durabilidade que ainda tem** ao item reparado, sem passar do máximo dele. Uma comum cheia doa 3, uma épica cheia doa 5, uma carta já gasta doa menos. Substitui a regra atual (comum +1, rara +2, épica reparo total).
- Atributos, custo, push e passivas são do **item**, iguais em todas as edições.
- Só **itens** têm durabilidade (D5 mantida). Pros, heróis e times podem ganhar raridade de edição no futuro, sem efeito mecânico.
- Visual e valor de mercado podem variar por raridade, mas não são regra de jogo.

## 4. Impacto nas regras atuais

| Regra | Impacto |
|---|---|
| ITEM_PHASE_MULT (0,5/1,0/1,3) | **Sai**, substituído pelo ouro |
| Durabilidade (D13: toda partida gasta) | Toda partida gasta, mas só o item que **foi comprado** nela. Item que ficou na fila não foi usado. Isso também incentiva builds enxutas (aprovado, Q5). |
| Queima / reparo | Reparo = durabilidade restante da carta queimada (§3.1) |
| Raridade | Só define a durabilidade máxima do item (§3.1) |
| Item quebrado (durabilidade 0) | É pulado na loja (antes: ficava inativo) |
| A5 (item fora do atributo nunca supera) | Passa a comparar **por ouro**: item fora do atributo nunca rende mais por ouro do que um no atributo de custo parecido |
| A6 (partidas até o 1º item zerar) | Recalcular: suportes compram menos, então os itens deles duram mais partidas |
| Curvas dos heróis | Recalibrar: hoje os carries de late dependem do ×1,3 nos itens |
| Teto por categoria (M2) | O custo total da build passa a ser uma boa medida de "poder de deck" para o matchmaking |

## 5. Riscos

1. **Bola de neve**: ganhar lane → mais ouro → mais itens → ganhar tudo. Freios: bônus de recuperação, high ground (já existe) e bônus de duelo limitado pela margem. **Métrica F3** (§6).
2. **Ordem ótima óbvia**: se "barato primeiro" sempre vencer, a ordem vira burocracia. **Métrica F2.**
3. **Suporte sem item nenhum**: se a pos 5 nunca compra nada, os 6 slots dela viram decoração. A renda base deve garantir 1–2 itens baratos até o late. **Métrica F1.**
4. **Legibilidade**: dois cálculos por duelo (push e ouro) mais as lojas. O log precisa continuar explicando tudo em uma linha por evento. **Métrica F6.**
5. **Hipersensibilidade** (achado da r2): o ouro amplifica vantagens pequenas. Medir de novo o I1/I2 depois da mudança.

## 6. Critérios de aceite novos (para a spec)

| ID | Métrica | Alvo |
|---|---|---|
| F1 | Itens comprados até o late, em média: pos 1 / 2 / 3 / 4 / 5 | 3–5 / 3–4 / 2–3 / 2 / 1–2 |
| F2 | Mesmos 6 itens em ordens diferentes: diferença de vitória entre a melhor e a pior ordem | 5 a 20 pontos (importa, mas não decide sozinha) |
| F3 | Quem lidera a barra no fim do early vence a partida | 55–70% |
| F4 | A4 continua: carry de late vence a luta late | > 65% |
| F5 | A1–A3 e A7–A8 continuam passando | — |
| F6 | Toda compra e toda falta de ouro aparecem no log | 100% |

## 7. Etapas recomendadas

Isso altera o núcleo do motor, então deve entrar **antes do M1**, como uma extensão do M0 (M0.3).

| Etapa | Entrega |
|---|---|
| 0 | Aprovar as mudanças pendentes da r2 (base deste plano) |
| 1 | **Dados**: custo dos 48 itens (aprox. Dota), atributo `farm` dos 40 heróis (GPM real + revisão), decisão sobre raridade (§3), atributos dos itens proporcionais ao custo |
| 2 | **Motor**: `gold.py` (renda, bônus de duelo, recuperação), loja com ordem estrita e pulo de itens quebrados, remoção do ITEM_PHASE_MULT, log de loja, durabilidade só para os comprados |
| 3 | **Táticas** agindo pelo ouro (§2.5) |
| 4 | **Calibração**: `calibrate.py` + `simulate.py` com F1–F6, evidência r3 |
| 5 | Registrar para o M1: a tela de montagem mostra a **previsão de build** ("este item deve chegar no mid/late/não chega"), calculada pelo próprio motor. Sem isso, o jogador monta a ordem às cegas. |

## 8. Decisões (aprovadas pelo dono em 2026-11-30)

| # | Decisão |
|---|---|
| Q1 | **Early sem itens**: a lane é decidida pelo herói puro |
| Q2 | **Ordem estrita**: guarda o ouro até dar para o próximo item; só item quebrado é pulado |
| Q3 | **Custo baseado no Dota real**, com curadoria |
| Q4 | **Raridade desacoplada do poder** |
| Q5 | **Durabilidade gasta só nos itens comprados** na partida |
| Q6 | **Ouro por herói** |
| Q7 | **Raridade só mexe na durabilidade** (§3.1) |
| Q8 | **Queima**: reparo = durabilidade restante da carta queimada; durabilidade continua só nos itens |

## 9. Revisão r3: loja inicial, itens iniciais e loja do late (aprovada em 2026-11-30)

Substitui Q1 ("early sem itens") e muda as lojas de §2.1.

| # | Decisão |
|---|---|
| R3-1 | **Ouro inicial** de 600 por herói (como no Dota) e **loja inicial** antes do early. |
| R3-2 | Novo tipo de item: **inicial** (Tango, Iron Branch, Wraith Band, Bracer, Null Talisman, Magic Wand, botas, Soul Ring…). Itens iniciais só são comprados **até o mid game**: na loja inicial e na loja do fim do early. |
| R3-3 | **Itens completos só na loja do late** (fim do mid): valem apenas no late. |
| R3-4 | Itens iniciais são **cartas com raridade e durabilidade**, como os completos (saem em baús, podem ser queimados). |
| R3-5 | Inventário de 6 slots: no late, os completos ocupam os slots primeiro; os iniciais seguem valendo nos **slots livres**, na ordem do deck. |
| R3-6 | O deck de cada herói tem duas listas ordenadas: **iniciais** (até 6) e **completos** (até 6). |
| R3-7 | A durabilidade de vitória rápida fica resolvida pela loja inicial: toda partida compra itens e gasta durabilidade deles. |

Linha do tempo nova:

```
loja inicial → EARLY → loja do fim do early → MID → loja do late → LATE
(600 de ouro;         (só iniciais)                  (só completos;
 só iniciais)                                         iniciais nos slots livres)
```

> **Revisto por PLAN-DOTA86-003 (2026-11-30):** a raridade passa a definir durabilidade **e potencial** (requisito por carta; acima do requisito, só durabilidade). Escada ganha Lendária (durabilidade 6) e vale para pro, herói, item e time.
