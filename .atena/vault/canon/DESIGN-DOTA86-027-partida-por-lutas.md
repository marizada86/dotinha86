---
id: DESIGN-DOTA86-027
title: Partida por lutas em três trilhas, até um trono cair
status: APROVADO r2 (2026-12-02, "Aprovo e libero": L1 a L6 como recomendado). Motor liberado, desligado por chave (SPEC-DOTA86-022).
  A r1 (frentes por trilha, soma no fim) foi substituída.
  MECÂNICA CONFERIDA em 2026-12-02: "aprovado", dito pelo dono depois da página de conferência. Não autoriza ligar a chave.
altera: PLAN-DOTA86-026 (Q1, Q2 e Q3), SPEC-DOTA86-020 (a cadência passa a depender do replay novo) e, no canon,
  PLAN-DOTA86-001 §5 (fases, barra e vitória)
papéis consultados (execução sequencial no mesmo assistente, não revisão independente): Atena, Miyazaki
protótipo: drafts/research/trilhas/lutas.py (separado do motor)
---

# Partida por lutas

## 1. Direção do dono (2026-12-02)
1. **Vence quem derruba o trono.** Se as teamfights prolongarem, o jogo segue até um trono cair.
2. **Early:** rota contra rota: mid × mid; pos 5 + pos 1 (carry) × pos 4 + offlane, nas duas pontas.
3. **Mid:** lutas aleatórias 1x1, 2x2, 3x3; raramente 4x4 e 5x5.
4. **Late:** lutas mais completas; 4x4 e 5x5 são mais comuns.
5. **Quem vence a luta avança** numa trilha, conforme o confronto e o estado do jogo. O push vem de **quantos estão vivos** em
   cada time; **time inteiro morto, push mais rápido**.
6. **Sem balanceamento agora:** ainda virá muita coisa.

## 2. Como o protótipo traduz isso (proposta)
- **Relógio:** early 0–10, mid 10–25, late depois. Early: 3 rodadas das 3 rotas. Depois, um confronto a cada ~2 min.
- **Luta abate a abate:** quem tem mais poder vivo tende a matar; o lado em desvantagem pode fugir. Quem tem menos poder morre mais.
- **Vivos = o time inteiro** (5 menos os mortos), não só quem lutou. No early conta só a rota. Mortos voltam depois de um tempo
  que cresce com o relógio.
- **Push = diferença de vivos** × push dos heróis e itens × tática; ×2 com o time inimigo inteiro morto.
- **Onde:** na trilha da luta. Com vantagem de 3 ou mais, ou time morto, na trilha mais aberta do inimigo.
- **Estruturas com vida que não se recupera:** T1, T2, T3 e trono em cada trilha. No early só a T1 sofre; no mid o trono exige o
  time inimigo morto; o trono exige as três torres daquela trilha no chão.
- **Fim garantido:** depois de 45 min o push cresce; depois de 70 só há 5x5 sem fuga.
- **Mantidos do motor atual:** poder por fase, pros, sinergia, táticas, farm, lojas e durabilidade. Abate dá ouro.

## 3. O que o protótipo mostrou (2.000 partidas, times montados com critério)
Só funcionamento, sem meta de equilíbrio.

| Medida | Resultado |
|---|---|
| Partidas que terminam com trono derrubado | todas |
| Confrontos por partida (10% · mediana · 90% · máximo) | 22 · 27 · 30 · 36 |
| Duração no relógio da partida (min) | 34 · 45 · 52 · 65 |
| Deck mais forte vence | 73% |
| Tempo de cálculo por partida | ~7 ms |

Quase toda partida acaba no late. Os números de vida, tempo e chance são chutes iniciais.

## 4. Consequências
- **Replay versão 2:** lista de confrontos (minuto, trilha, participantes, abates em ordem, vivos, estruturas caídas). Partidas
  antigas continuam no placar atual.
- **Cadência:** ~27 confrontos não cabem em 40 s com o mesmo destaque. Proposta: escaramuça ~1,2 s no minimapa, teamfight ~4 s
  com cartões; **cerca de 60 s** em 1×.
- **Índice de força** (400 partidas por deck): pelo tempo medido, ~3 s por cálculo. Medir no servidor antes de ligar; os índices
  gravados nas defesas precisam ser refeitos.
- **Sem balancear agora:** a dificuldade das etapas da Carreira e o MMR mudam de comportamento. Os critérios de equilíbrio (A, F,
  P e E de partida) viram **relatório**, não trava; testes de funcionamento continuam obrigatórios.
- Também mudam: Fragmentos extras por "trono antes do late" (passariam a quase nunca sair), conquista de virada, Manual, Guia,
  console do playtester e métricas.
- **Late longo sem loja nova:** hoje a última compra é no começo do late. Candidato: loja periódica no late.

- **Identidade:** o jogo deixa de ser "super trunfo em 3 fases" (README: o CS86 simula, o Dota86 compara) e passa a simular a
  partida. O deck continua decidindo; muda a forma. README, Manual e textos acompanham quando for aprovado.

## 5. Perguntas (a recomendada vem marcada)
- **L1** "Vivos" conta o time inteiro de 5? **(recomendado)** Ou só quem participou da luta.
- **L2** Estruturas com vida que não se recupera (garante o fim)? **(recomendado)** Ou frentes que avançam e recuam.
- **L3** Construir no motor **ao lado do atual, desligado por uma chave**, para evoluir sem afetar o que está publicado?
  **(recomendado)**
- **L4** Critérios de equilíbrio viram relatório enquanto a mecânica cresce? **(recomendado)**
- **L5** Nova ordem: motor por lutas → janela com cadência e minimapa juntos → Melhorias → playtest? **(recomendado)** A
  janela depende do formato do replay; fazê-la antes seria refazer.
- **L6** Partida de ~60 s em 1×? **(recomendado)** Ou manter ~40 s, resumindo as escaramuças.
