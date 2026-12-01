---
id: COORD-DOTA86-001
title: Plano único das frentes (início sem cartas, baús temáticos, guia, UI fase 7, playtester, PvP)
status: APROVADO r2 (2026-12-01, "recomendações aprovadas" com ajuste na D7)
touches: PLAN-003 (economia), PLAN-010 / SPEC-011 (guia), PLAN-011 (playtester), SPEC-008 (PvP), SPEC-009 fase 7 (UI-r7), SPEC-006, SPEC-007, bíblia visual
---

# Plano único das frentes

## 0. Como a aprovação funciona

Um "recomendações aprovadas" aprova **todo este documento**:
- as decisões D1–D12 abaixo, cada uma na opção recomendada;
- a promoção para canon do que está listado em §6;
- **os commits locais C1–C6 da §5**, cada um só com os arquivos listados, depois de os testes passarem
  (vale como a autorização desta rodada; nunca push);
- a execução da **Noite** (§4) sem novas perguntas.

O que não puder ser feito sem o dono fica anotado em `.atena/HANDOFF.md`, na seção "Para o dono", e não trava o resto.
**Regras de parada**: se um critério (A, F, E, P, U, GT) falhar e não for resolvido dentro das faixas deste plano,
a frente para, o trabalho fica sem commit e o motivo vai para o HANDOFF. Antes de cada commit: `git status`,
e só os arquivos da lista (`git commit -m ... -- <arquivos>`). Se outra sessão tiver mexido num arquivo da lista,
esse commit fica para o dono.

## 1. Decisões novas do dono (2026-12-01)

1. A conta começa **sem nenhuma carta**, com um **pacote inicial de 5 baús** para abrir.
2. O jogador faz primeiro o **caminho do colecionável** (abrir, ver a coleção). **Jogar o primeiro combate é a
   primeira missão**, e as cartas específicas para montar o deck vêm do pacote inicial.
3. **Baús temáticos**, mais caros, cada um para uma necessidade.
4. O **guia** muda para seguir esse caminho.

## 2. Decisões (opção recomendada marcada; o comando aprova a marcada)

### Início e pacote inicial (novo PLAN-DOTA86-012, execução na SPEC-DOTA86-013)
- **D1. Pacote inicial.** (a, recomendada) 5 baús de 7 cartas que o jogador abre na Loja, um a um, com a
  abertura encenada que já existe. Garantias, tudo Comum, com as regras de hoje (`pve.starter_pack`) divididas assim:
  1. **Pros**: 5 pros, um por posição, e 2 aleatórias;
  2. **Heróis**: 5 heróis aptos às 5 posições, sem repetir, e 2 aleatórias;
  3. **Itens iniciais**: 5 itens iniciais baratos e 2 aleatórias;
  4. **Itens e time**: 3 itens completos de requisito Comum, 1 time e 3 aleatórias;
  5. **Surpresa**: 7 aleatórias (chances normais).

  No total são 35 cartas (hoje são 26) e 19 garantidas (iguais às de hoje). (b) Manter as 26 cartas com baús
  menores. (c) Abrir tudo automaticamente, como hoje.
- **D2. Contas antigas.** (a, recomendada) Ficam como estão (são só de dev). Só contas novas nascem vazias.
- **D3. Primeira missão.** (a, recomendada) "**Missão 1: primeiro combate**" é o Capítulo 1 do guia: abrir os 5
  baús → conhecer a coleção → montar o time → desafiar a 1ª etapa do Amador. A recompensa é a 1ª vitória que já
  existe (`PVE_FIRST_CLEAR`), sem prêmio novo. Sem deck salvo, o "Jogar" do PvE e o Início levam à missão em vez de
  dar erro.

### Baús temáticos (PLAN-DOTA86-012)
- **D4. Tipos.** (a, recomendada) 4 baús: **Pros**, **Heróis**, **Itens completos** e **Posição** (o jogador
  escolhe de 1 a 5; vêm pros e heróis aptos àquela posição). Times ficam na carta avulsa, porque são só 12 e um baú
  deles daria repetição demais.
- **D5. Conteúdo e preço.** (a, recomendada) 5 cartas do tema com as chances normais de raridade (**sem garantia de
  raridade**, para não virar atalho de poder), só em **Pontos** (nunca Marizetes: o VIP continua sendo o único
  pay-to-win). O preço inicial é **100 Pontos** e é calibrado na faixa de 80 a 140. Contam no mesmo limite diário de
  baús. O VIP só ganha o limite maior que já tem.
- **D6. Critérios novos.**
  - **E6**: com a mesma renda, comprar só baús temáticos encurta em no máximo 20% o tempo até o deck de referência,
    em comparação com comprar só baús comuns (`economy_sim.py`, gratuito e VIP).
  - **E7**: em 100% das seeds, os 5 baús iniciais montam um deck válido (`validate_lineup`).
  - **P5**: a ponte Amador → Regional continua calibrada com o deck do 3º dia, já com o novo início
    (`pve_sim.py`; P1–P4 seguem valendo).
  - E1–E5 têm de continuar passando.

### Guia (PLAN-010 r2, SPEC-011)
- **D7. Capítulos.** (APROVADA com ajuste do dono em 2026-12-01: "no caminho do colecionável, deve ensinar sobre
  forja, sobre fundir cartas, etc.")
  - Capítulo 1, "**Caminho do colecionável**", antes do combate:
    - 1.1 Abrir o pacote inicial (Loja).
    - 1.2 Conhecer suas cartas: raridade, potencial e duplicatas.
    - 1.3 **Forja**: forjar um item descoberto (é grátis e o jogador faz de verdade).
    - 1.4 **Fusão**: duas cópias iguais e Fragmentos sobem a raridade. Se o jogador já tiver o par e os Fragmentos,
      ele faz; se não tiver, o guia só mostra onde fica e o que falta.
    - 1.5 **Desmontar, carta avulsa e baús temáticos**: o que cada um faz e quanto custa. É só informativo: o guia
      nunca compra nem confirma pelo jogador.
  - Capítulo 2, "**Missão 1: primeiro combate**": 2.1 Montar o primeiro time (a tarefa da G1), 2.2 Desafiar a 1ª
    etapa e ler o placar de trunfo, 2.3 Vencer o Amador.
  - Capítulo 3, "**Manter e evoluir**": baú grátis do dia, reparo, treino, fusão na prática, comprar baú temático.
    O guia avisa o custo antes e para no modal de confirmação.
  - O Capítulo 3 antigo (Regional, tática e carta de time, DOTA86+) vira o **Capítulo 4** (r2).
  - A Missão 1 continua sendo o primeiro combate; o caminho do colecionável é o seu pré-requisito, e o guia
    recomenda essa ordem, sem bloquear quem quiser pular.
  - Convite no 1º acesso: abre direto na Missão 1, com "Mostrar" e "Agora não".
- **D8. Visual da G1.** (a, recomendada) Commitar a G0–G1 agora, sem o ok visual (é um commit local e pode ser
  desfeito). O dono revê depois o guia já no caminho novo. (b) Esperar o ok antes de commitar, o que trava a UI
  fase 7 e a G2.

### UI fase 7 (SPEC-009, UI-r7)
- **D9. Correções.** (a, recomendada) Aplicar F1–F6 e F8 como propostas na UI-r7. A **F9** (o Tab sai do balão)
  entra junto com a G2, porque é código do guia.
- **D10. F7 (topo do celular).** (a, recomendada) Abaixo de 400 px, os contadores do dia saem do topo e ficam só no
  Início e no menu. O topo passa a ter 2 linhas. (b) Deixar como está.
- **D11. Contraste.** (a, recomendada) Promover o rascunho `VISUAL-DOTA86-001-r5-contraste` e a bíblia sobe para
  **r5**. Nenhum token muda de cor.

### Ordem da API
- **D12. Migrações**, com um só dono de `api/game/` por vez:
  `0008` início e baús → `0009` guia (G2) → `0010` playtester (PT0) → `0011` PvP (M2.2) → `0012` sandbox (PT2).
  O início vem antes do guia porque o guia lê o progresso do pacote. A PT0 vem antes do M2.2 para que o PvP já
  nasça respeitando partida casual e a Q9.

## 3. Impacto no que existe

- `engine/dota86/economy.py`: `STARTER_CHESTS = 5`, preço e tamanho do baú temático, tipos (as regras só aqui).
- `engine/dota86/pve.py`: `starter_pack` passa a devolver os 5 baús. `tools/economy_sim.py` e `tools/pve_sim.py`
  passam a simular o novo início e a compra de baús temáticos.
- API: o `Player` ganha um contador de baús iniciais pendentes. `ensure_player` deixa de criar cartas. Rotas novas:
  abrir baú inicial e comprar baú temático, ambas com Ledger. O teste `test_starter_chests` é reescrito.
- Front: a Loja ganha "Pacote inicial (n/5)" e os baús temáticos. Coleção, Decks e PvE ganham estados vazios que
  levam à Missão 1.
- Playtest M1.4 (SPEC-007): a meta de 15 minutos passa a contar desde a abertura do pacote.

## 4. Execução

### Noite (autônoma, nesta ordem; cada bloco fecha com testes e commit)
1. **C1. Playtester PT1**: já está feita, só falta o commit.
2. **C2. Guia G0–G1** (D8): antes rodo `npm run test:guide`, o build no contêiner e os testes do motor e da API.
3. **C3. UI fase 7** (D9–D11): F1–F8, nova varredura com `ui_checks.py` (base, ações e as 3 larguras), UI-r7
   fechada para U1–U3, U5 e U7, e bíblia r5. A F9 fica para o C5.
4. **C4. Início e baús**: PLAN-012 em canon e SPEC-013, motor, migração 0008, API, Loja e estados vazios, testes.
   Depois `economy_sim` e `pve_sim` (em segundo plano) para E1–E7 e P1–P5, com evidência `ECON-r5`.
5. **C5. Guia G2**: PLAN-010 r2 (D7), migração 0009, `GET/POST /api/guide`, página `#/guia`, cartão no Início,
   convite, F9, testes, e `guide_shots.py` no caminho novo.
6. Se sobrar tempo: **C6. G3**, a Missão 1 completa, com evidência GUIDE-r2.

O que não couber na noite segue na ordem da §4 nas próximas rodadas, sem decisão nova.

### Depois (próximas rodadas)
- G4 (Capítulo 2 com 2.6) e GUIDE-r3.
- SPEC-012 do playtester. PT0 (migração 0010), PT2 (0012), PT3, PT4. PT5 depois do M2.2.
- M2.2 (migração 0011) e M2.3.
- Integração com a conta Marizverso quando o site entregar. Depois, o playtest M1.4 junto com a G5.
- Capítulo 3 do guia, M3, M4 e beta (este só com aprovação).

### Para o dono (não trava nada)
- Levar a passagem SPEC-006 (com o §6, `marizverso_playtester`) à conversa do site.
- Rever o guia no navegador, já no caminho novo.
- Rever o preço calibrado dos baús temáticos na ECON-r5.
- Recrutar 3 a 5 pessoas para o playtest M1.4.

## 5. Commits autorizados por esta aprovação (locais, sem push)

| # | Conteúdo | Arquivos |
|---|---|---|
| C1 | Playtester PT1 | `engine/dota86/match.py`, `engine/dota86/power.py`, `tests/test_trace.py`, `.atena/vault/canon/PLAN-DOTA86-011-modo-playtester.md`, `.atena/specs/SPEC-DOTA86-006/handoff-para-conversa-do-site.md` |
| C2 | Guia G0–G1 | `web/src/guide/`, `web/src/pages/*.jsx` com marcas, `web/src/ui.jsx`, `web/src/main.jsx`, `web/src/ReplayBoard.jsx`, `web/package.json`, `web/scripts/check_guide.mjs`, `tools/guide_shots.py`, PLAN-010, SPEC-011, GUIDE-r1, bíblia r4, este plano (canon), HANDOFF |
| C3 | UI fase 7 | `web/src/styles.css`, `web/src/main.jsx` (F2), `tools/ui_checks.py`, UI-r7, bíblia r5, SPEC-009 |
| C4 | Início e baús | motor, `tools/*_sim.py`, `api/game/` (0008), front da Loja e estados vazios, PLAN-012, SPEC-013, ECON-r5, testes |
| C5 | Guia G2 | `api/game/` (0009), `web/src/guide/`, página do guia, Início, PLAN-010 r2, SPEC-011, testes |
| C6 | Guia G3 | `web/src/guide/tasks.js`, `tools/guide_shots.py`, GUIDE-r2 |

## 6. Promoções para canon

Promovidos por esta aprovação: este plano, PLAN-DOTA86-012 (início e baús, escrito a partir da §2), PLAN-DOTA86-010
r2 (D7) e a bíblia visual r5 (D11).
