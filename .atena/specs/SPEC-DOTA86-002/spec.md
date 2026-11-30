# SPEC-DOTA86-002 — Farm de ouro, loja e ordem de build (M0.3)

Status: APROVADA r2 (derivada de PLAN-DOTA86-002 r3, aprovado em 2026-11-30; r2 acrescenta G12–G15)
Escopo: motor offline (extensão do M0). Nenhum site, banco, VPS, dependência, commit ou publicação.

## Requisitos

| ID | Requisito |
|----|-----------|
| G1 | Item (definição) tem `cost` em ouro (aproximado do Dota, curadoria pendente), atributos proporcionais ao custo, push e passiva opcional. **Não tem raridade.** |
| G2 | A raridade é da carta possuída (`ItemInstance.rarity`) e só define a durabilidade máxima: comum 3, rara 4, épica 5. |
| G3 | Herói tem atributo `farm` (multiplicador de ouro; estimativa semente, a revisar com GPM real). |
| G4 | Ouro por herói e por fase (early, mid) = renda base da posição × farm do herói × tática + bônus dos duelos vencidos (peso × margem, dividido entre os heróis vencedores) + ouro de torre (push cedo); o lado atrás na barra ao fim da fase recebe bônus de recuperação. |
| G5 | Lojas no fim do early e no fim do mid. Compra **em ordem estrita** da lista do slot; guarda o ouro se não der; pula item com durabilidade 0. Item comprado vale a partir da fase seguinte. |
| G6 | Early sem itens. O multiplicador de item por fase (0,5/1,0/1,3) é removido: item comprado vale ×1,0. Passivas e push de item só valem se o item foi comprado. |
| G7 | Táticas agem pelo ouro: farmar para o late (+ouro no early/mid, sem o ×1,3 no late); push cedo (ouro de torre por duelo vencido); gank mid (bônus de ouro para o mid quando vence a lane mid). |
| G8 | Durabilidade: após a partida, só os itens **comprados** perdem 1. |
| G9 | Queima: a carta queimada doa ao item a durabilidade que ainda tem, sem passar do máximo do item reparado. |
| G10 | Log: cada duelo mostra o ouro ganho; cada loja gera uma linha por herói (compra, sobra, próximo item e quanto falta). |
| G11 | `play_match` continua determinístico e não altera durabilidade; o resultado informa os itens comprados por slot. |

## Critérios de aceite

Mantêm-se A1–A8 da SPEC-DOTA86-001, com dois ajustes:
- A5 passa a ser **por ouro**: item fora do atributo nunca rende mais que algum item no atributo de custo até 15% maior.
- A6 conta só os itens comprados.

Novos:

| ID | Métrica | Alvo |
|----|---------|------|
| F1 | Itens comprados até o late (média, times com critério): pos 1 / 2 / 3 / 4 / 5 | 3–5 / 3–4 / 2–3 / 2 / 1–2 |
| F2 | Mesmos 6 itens em ordens diferentes: diferença de vitória entre a melhor e a pior ordem | 5–20 pontos |
| F3 | Quem lidera a barra no fim do early vence a partida | 55–70% |
| F6 | Linhas de loja: 10 por loja realizada | 100% |

## Execução r1 (2026-11-30)

Implementado. 35 testes `unittest` passam. Evidência: `.atena/evidence/M0-balance-r3.{md,json}` (20.000 partidas, seed 86).

**Passam:** A1–A8, F1, F3, F6. **Falha:** F2. **Informativo:** I1 e I2 fora da faixa.

| Critério | Valor |
|---|---|
| F1 itens até o late (pos 1–5) | 5,0 / 3,6 / 3,4 / 2,1 / 1,1 |
| F2 melhor − pior ordem | 30,6 pontos (barato primeiro 49,6% · ordem aleatória 32,9% · caro primeiro 19,0%) |
| F3 líder no fim do early vence | 58,6% |
| A3 trono antes do late | 21,6% |
| Táticas | equilibrada 55,6% · push cedo 53,7% · gank mid 51,8% · farmar 39,1% |

### Dados e regras
- Custos aproximados do Dota em `items.json`; atributos proporcionais ao custo (2,4 de atributo principal por 1.000 de ouro; universais 1,05 em cada atributo). Secundários, push e passivas mantidos. Raridade removida da definição do item.
- `farm` por herói em `heroes.json` (estimativa semente de 0,80 a 1,30; **revisar com GPM real**).
- Ajustes de balanceamento em `rules.py`: late 5v5 com peso 65 (era 80), lanes do early 33 (era 30), recuperação de ouro ×1,06, equilibrada ×1,04, farmar para o late com +35% de ouro e late ×1,10, push cedo com 150 de ouro de torre por duelo vencido, gank mid com +50% do bônus de ouro do mid.
- Curvas dos heróis recalibradas por `tools/calibrate.py`; Storm Spirit ×0,96 à mão. Cópias de antes da migração e da calibração no scratchpad da sessão.

### Achados abertos (para o dono)
1. **F2 — a ordem pesa demais (31 pontos).** Comprar o item caro primeiro deixa o herói sem nada no mid, e o suporte, que junta só ~5.400 de ouro, pode passar a partida inteira sem item. A regra estrita está funcionando como decidido; o efeito é que um deck mal ordenado perde muito. Opções: aceitar e depender da **previsão de build** na tela de montagem (M1); uma terceira loja no meio do mid; ou um alvo de F2 mais largo.
2. **Durabilidade de graça em vitória rápida.** Partida que termina com trono no early não passa por nenhuma loja; nada é comprado e nada perde durabilidade. Pela regra aprovada (só itens comprados gastam), vitórias rápidas por push saem de graça. Opção: partida encerrada antes da primeira loja gasta o primeiro item da fila de cada herói.
3. **"Farmar para o late" é a tática mais fraca (39%)**, ainda dentro do A1. Ela depende do late, e 22% das partidas acabam antes.
4. **I1**: Tundra 64,8% entre times com critério (alvo informativo ≤ 60%). O pool do Nine (TA/QoP/Ember) segue como motor.
5. Os atributos de farm e os custos são estimativas; a curadoria com dados reais (OpenDota) fica para a importação de dados.

## Revisão r2 (2026-11-30): loja inicial, itens iniciais e loja do late

Origem: PLAN-DOTA86-002 §9 (r3). Substitui G5 e G6 no que conflitar.

| ID | Requisito |
|----|-----------|
| G12 | Item tem `tier`: `initial` ou `complete`. 16 iniciais na semente (Tango, Iron Branch, Healing Salve, Bracer, Wraith Band, Null Talisman, Magic Wand, Boots of Speed, Soul Ring, Orb of Corrosion, Urn of Shadows, Tranquil Boots, Arcane Boots, Phase Boots, Power Treads, Poor Man's Shield), custos aproximados do Dota. Iniciais são cartas com raridade e durabilidade. |
| G13 | Cada herói tem duas listas ordenadas: `starting` (iniciais, até 6) e `items` (completos, até 6). |
| G14 | Ouro inicial de 600 por herói. Lojas: **inicial** (antes do early) e **fim do early** vendem só iniciais; **late** (fim do mid) vende só completos. |
| G15 | Inventário de 6: early e mid usam os iniciais comprados; no late, os completos ocupam os slots primeiro e os iniciais seguem nos slots livres, na ordem do deck. |

### Execução r2

Evidência: `.atena/evidence/M0-balance-r4.{md,json}` (20.000 partidas, seed 86). 39 testes passam.

**Passam todos os critérios da spec: A1–A8, F1, F2, F3, F6.** Informativos I1 e I2 fora da faixa.

| Critério | Valor |
|---|---|
| F1 completos até o late (pos 1–5) | 4,3 / 3,6 / 2,3 / 2,0 / 1,2 |
| F2 melhor − pior ordem | 9,2 pontos (barato primeiro 49% · aleatória 45% · caro primeiro 40%); era 30,6 na r1 |
| F3 líder no fim do early vence | 55,2% |
| A3 trono antes do late | 22,3% |
| Táticas | equilibrada 55% · push cedo 54% · gank mid 52% · farmar 38% |

Ajustes: renda do mid subiu (pos 1–5: 15.400 / 13.300 / 10.500 / 9.100 / 6.900), porque parte do ouro agora vai para iniciais e os completos só são comprados uma vez; farmar para o late com +50% de ouro e late ×1,20; lanes do early com peso 35; curvas recalibradas; Storm Spirit ×0,95 e Invoker ×0,97 à mão. O montador com critério escolhe itens pelo valor total (não por valor por ouro, que favorecia consumíveis), o primeiro inicial cabe nos 600 e há no máximo uma bota.

A durabilidade de vitória rápida ficou resolvida: a loja inicial sempre compra, então toda partida gasta durabilidade (A6 = 3 partidas com cartas comuns).

### Achados abertos
1. **Farmar para o late segue a tática mais fraca (38%)**, dentro do A1. Depende do late, e 22% das partidas acabam antes.
2. **I1: Tundra 69%** entre times com critério (Liquid TI7 40%). O pool de mid do Nine continua sendo o motor; candidato a curadoria de pools.
3. Custos, atributos de iniciais e farm dos heróis são estimativas semente; curadoria com dados reais pendente.
