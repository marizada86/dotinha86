# SPEC-DOTA86-005 — M1.3: Circuito PvE em escada

Status: **APROVADA r1** (2026-11-30: D1 Amador sem desgaste, D2 Fragmentos no limite diário, D3 recompensas; aprovadas pelo dono conforme as recomendações). Derivada de PLAN-DOTA86-001 §7 (M1), PLAN-DOTA86-003 §3.4 item 4 ("PvE com escada de dificuldade que começa jogável com tudo Comum") e SPEC-DOTA86-004 (etapa M1.3).
D1 revê a D13 do PLAN-001 só no circuito Amador (aprovado).

## 1. Objetivo

Trocar a escada provisória de 5 níveis do M1.2 por um **circuito em escada**: decks-bot fixos com dificuldade crescente, recompensas de progressão e limite diário, de modo que o jogador novo monte o deck e **vença o 1º circuito em menos de 15 minutos** (critério do M1, medido de verdade no M1.4).

## 2. Desenho

| Item | Decisão |
|---|---|
| Estrutura | 4 circuitos × 5 etapas = 20 etapas numeradas 1–20: **Amador** (tutorial, vencível com os baús iniciais), **Regional** (line-ups de verdade, tudo Comum), **Profissional** (até Rara, níveis 5–12), **Mundial** (Lendária, níveis 12–20) |
| Progresso | Linear: joga qualquer etapa já vencida ou a próxima (`Player.pve_cleared`). Derrota não volta etapa |
| Bot | **Fixo por etapa**: o jogador vê time, tática, heróis, raridade, nível e poder antes de desafiar, e tenta de novo contra o mesmo deck. A variação entre partidas é só a de ±10% por duelo (seed registrada) |
| Forma do bot | `BotSpec` em `engine/dota86/pve.py`: estilo (deck de jogador novo ou line-up de time), raridade máxima, nível, nº de iniciais e completos, carta de time, **alvo de vitória** |
| Calibração | `tools/pve_sim.py --calibrate --apply`: para cada etapa, 80 candidatos (seeds); mede a vitória de 150 decks de **referência do circuito** contra cada um; escolhe por programação dinâmica a sequência mais perto dos alvos com **poder efetivo ≥ +2% a cada etapa** e **time diferente da etapa anterior**. As seeds escolhidas ficam em `data/seed/pve_bots.json` (com a spec de cada etapa; se a spec mudar sem recalibrar, o motor recusa: `StaleBotsError`) |
| Referências | Amador: jogador novo (baús iniciais + "Preencher com a coleção"). Regional: deck pronto do time, tudo Comum, nível 1. Profissional: deck pronto até Rara, nível 10. Mundial: deck a 100%, nível 20 |
| Alvos | Amador 95 → 85% (tutorial; protege os decks iniciais mais fracos). Demais circuitos 80 → 70 → 60 → 55 → 50% |
| "Preencher com a coleção" | Passou do front para o motor (`pve.autofill`, `POST /api/decks/autofill`): pro da posição, herói apto (assinatura primeiro), cada item no herói que mais aproveita o atributo dele, compra do mais barato ao mais caro. Antes punha os itens mais baratos sem olhar o atributo e deixava ~10% dos jogadores novos presos |

## 3. Recompensas (em `economy.py`)

| Recompensa | Amador | Regional | Profissional | Mundial |
|---|---|---|---|---|
| 1ª vitória em cada etapa (uma vez por conta; fora do limite diário) | 20 Pontos + 5 Fragmentos | 30 + 10 | 40 + 15 | 60 + 20 |
| Fechar o circuito (1ª vitória na etapa final) | 1 baú + 20 Fragmentos | 1 baú + 30 | 2 baús + 50 | 3 baús + 80 |

- Partidas normais (inclusive repetir etapas vencidas) seguem a recompensa já aprovada: Pontos e XP cheios nas 10 primeiras do dia, depois ×0,25.
- Total único do circuito inteiro: 750 Pontos, 430 Fragmentos e 7 baús = **6,5% dos Pontos de 90 dias** de um jogador ativo (critério P4 ≤ 10%). E2–E4 seguem passando.
- Baús do circuito são abertos na hora e aparecem com a animação de abertura na tela do circuito.

## 4. Requisitos

| ID | Requisito | Onde |
|---|---|---|
| R1 | Escada de 20 etapas com bot fixo e poder crescente dentro do circuito | `engine/dota86/pve.py`, `data/seed/pve_bots.json` |
| R2 | Etapa só jogável se já vencida ou a próxima | `services.battle_pve` |
| R3 | 1ª vitória paga uma vez e libera a próxima; etapa final abre os baús do circuito | `services.battle_pve`, ledger `pve_first_clear` / `pve_circuit_clear` |
| R4 | Limite diário: Pontos, XP **e Fragmentos de desempenho** reduzidos após 10 partidas (ver D2) | `services.battle_pve` |
| R5 | Circuitos sem desgaste configuráveis (`R.PVE_NO_WEAR_CIRCUITS`, hoje `(1,)`; ver D1) | `rules.py`, `services.battle_pve`, `pve_sim.py` |
| R6 | API: `GET /api/pve/circuits` (etapas, bot, poder, alvo, status, recompensas), `POST /api/pve/battle {deck, stage}` (devolve também as cartas dos baús do circuito), `POST /api/decks/autofill`; `GET /api/me` traz `pve.cleared/total`; `Match.stage` | `views.py`, migração 0003 |
| R7 | Front: página do circuito (escada por circuito, adversário antes, poder seu × do bot, recompensas, replay com 1ª vitória e fecho, abertura dos baús); "Preencher com a coleção" via API; progresso no Início | `web/src/pages/Pve.jsx`, `Decks.jsx`, `Replay.jsx`, `Dashboard.jsx` |

## 5. Critérios e evidência

Evidência: [PVE-r1](../../evidence/PVE-r1.md) (`python -B tools/pve_sim.py --rev 1`).

| ID | Critério | Resultado r1 |
|---|---|---|
| P1 | Poder efetivo ≥ +2% a cada etapa dentro do circuito; mediana por circuito crescente | PASS (menor degrau 2,4%; medianas 603 / 1126 / 1506 / 1773) |
| P2 | Jogador novo, deck automático, sem reparar nada: fecha o Amador em mediana ≤ 8 partidas, P90 ≤ 12, ≥ 95% fecham | PASS (5 / 9 / 99%) ≈ 8 min na mediana e 12 min no P90 (3 min de montagem + 1 min por partida, estimativa) |
| P3 | Referência do circuito a ±10 p.p. do alvo em toda etapa (amostra independente da calibração); jogador novo ≤ 35% no fim do Regional | PASS (maior desvio 8,7 p.p.; 0%) |
| P4 | Recompensas únicas ≤ 10% dos Pontos de 90 dias | PASS (6,5%) |
| C1 | Testes: motor 64 (53 + 11 do PvE), API 33 (25 + 8 do circuito) | PASS |
| C2 | Ponta a ponta pelo proxy do front: 8 jogadores novos, deck automático | 8/8 fecharam o Amador em 5–6 partidas; 250 Pontos e 65 Fragmentos ganhos; Regional liberado |
| C3 | Critérios anteriores (A1–A8, F1–F6, E1–E4) | PASS (só `rules.py` ganhou uma constante; motor de partida intacto) |

## 6. Decisões (aprovadas em 2026-11-30)

- **D1 — Amador sem desgaste (revê a D13 do PLAN-001 só no tutorial).** Com a D13 pura, os itens iniciais Comuns (3 usos) quebram na 3ª–4ª partida e o jogador novo entra numa espiral: **22% não fecham o Amador em 40 partidas** (P90 = 40 partidas, ~43 min), mesmo reparando com os Fragmentos que ganha. Sem desgaste no Amador: 99% fecham, P90 de 9 partidas. A falta de itens continua aparecendo a partir do Regional (a meta "sentir falta de itens na 3ª partida" do PLAN-001 §8.1 passa a valer depois do tutorial). Implementado como `R.PVE_NO_WEAR_CIRCUITS = (1,)`; para voltar à D13 pura, `()`.
- **D2 — Fragmentos de desempenho seguem o limite diário.** No M1.2 só Pontos e XP caíam após 10 partidas; os Fragmentos de vitória (4, +2 por trono) não tinham limite, e com a etapa 1 fácil dava para farmar Fragmentos sem fim. Agora caem para ×0,25 como o resto. O simulador de economia nunca passa de 10 partidas/dia, então E2–E4 não mudam.
- **D3 — Recompensas de progressão** da §3 (valores novos).

## 7. Achados

1. **Poder efetivo prevê mal a dificuldade real.** Dois bots com poder quase igual deram 95% e 23% de vitória ao mesmo deck: o confronto de times, heróis e táticas pesa mais que a soma de PW. Por isso a calibração usa vitória medida, e o poder fica como sinal de progresso na tela. Vale como alerta para o matchmaking do M2 ("por poder efetivo"): medir antes de confiar.
2. **Muro entre Amador e Regional.** O deck do jogador novo vence 0% no Regional (o Regional é calibrado para o deck pronto do time). É de propósito (pede coleção), mas não medimos **quantos dias** levam do deck inicial a um deck pronto Comum. Ver recomendações.
3. **Bots com Push cedo são maioria na escada** (8 das 15 etapas do Regional em diante): a tática rende bem contra os decks de referência. Não fere os critérios A1–A2 (que são de espelho aleatório), mas a escada fica repetitiva.
4. A calibração completa leva ~4 min (20 etapas × 80 candidatos × 150 partidas). Só precisa rodar quando mudar `BotSpec`, catálogo ou regras de combate; o teste `test_bots_file_in_sync_with_specs` avisa quando a spec muda.

## 8. Não verificado

- Aparência da página do circuito num navegador (não há navegador nesta sessão). Front compila (`npm run build`) e todos os fluxos foram exercidos pela API através do proxy.
- Tempo real por partida (estimado em 1 min). É o que o M1.4 mede.

## 9. Próximos passos aprovados (2026-11-30)

1. Medir no simulador de economia quantos dias levam do deck inicial a vencer a etapa 6 (muro Amador → Regional); se passar de ~3 dias, recalibrar as etapas 6–7 com uma referência intermediária.
2. M1.4: roteiro de playtest interno e medição do tempo real por partida.

## 10. Execução do item 1 da §9 (2026-11-30)

- Muro medido com `tools/pve_wall.py` (r1 dos bots): mediana de **5 dias** até vencer a etapa 6 em 50%, e 26% não conseguiam em 21 dias. Passou do limite de ~3 dias.
- Correção: etapas 6–7 calibradas contra um **deck do 3º dia** (coleção inicial + 15 baús), alvos 65% e 50% (`BotSpec.reference`). Calibração e conferência passaram a usar 300 decks por referência.
- Depois: mediana de **2 dias**, P90 de 5, 100% em até 21 dias. Evidência: [PVE-r2](../../evidence/PVE-r2.md).
- P3 da r2 falha por 0,3 p.p.: a etapa 17 (Mundial 2/5) dá 80% ao deck a 100%, contra alvo de 70%. A calibração já não achava bot mais perto (78%) com poder crescente e time diferente. Está mais fácil que o alvo, não mais difícil.
- Ajuste aprovado em 2026-11-30: etapa 17 com pros nível 15 (era 14) e recalibração. [PVE-r3](../../evidence/PVE-r3.md): **P1–P4 passam** (maior desvio 8,7 p.p.; etapa 17 em 77% contra alvo de 70%).
