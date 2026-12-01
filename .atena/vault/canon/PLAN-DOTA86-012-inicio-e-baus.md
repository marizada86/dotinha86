---
id: PLAN-DOTA86-012
title: Início sem cartas (pacote inicial de 5 baús) e baús temáticos
status: APROVADO (2026-12-01, pelo COORD-DOTA86-001 r2, D1–D6)
execution: .atena/specs/SPEC-DOTA86-013/spec.md
evidence: .atena/evidence/ECON-r5.md, .atena/evidence/PVE-r5.md
supersedes: PLAN-DOTA86-001 §8.1 (baús iniciais abertos na criação da conta)
---

# Início sem cartas e baús temáticos

## 1. Decisão do dono (2026-12-01)

- O jogador começa **sem nenhuma carta** e abre um **pacote inicial de 5 baús**.
- Primeiro vem o **caminho do colecionável**: abrir, conhecer as cartas, Forja, Fusão e o resto da economia.
  **Jogar o primeiro combate é a Missão 1**, e as cartas para montar o deck vêm do pacote.
- **Baús temáticos**, mais caros, cada um para uma necessidade.
- O guia segue esse caminho (PLAN-DOTA86-010 r2).

## 2. Pacote inicial (D1–D3)

| Baú | Garantido (Comum) | Aleatório |
|---|---|---|
| 1 Pros | 5 pros, um por posição | 2 |
| 2 Heróis | 5 heróis aptos às 5 posições, sem repetir | 2 |
| 3 Itens iniciais | 5 itens iniciais baratos | 2 |
| 4 Itens e time | 3 itens completos de requisito Comum e 1 time | 3 |
| 5 Surpresa | nada | 7 |

- O jogador abre na Loja, um baú por vez ou todos de uma vez, com a abertura encenada.
- O pacote é grátis e não conta no limite diário. Cada abertura vai para o Ledger como `chest_starter`.
- São 35 cartas, das quais 19 garantidas (as mesmas do pacote antigo de 26).
- Contas antigas ficam como estão (`starter_chests_left = 0`). Só contas novas nascem vazias.
- A Missão 1 é o primeiro combate, sem prêmio novo: a recompensa é a da 1ª vitória que já existe
  (`PVE_FIRST_CLEAR`). Sem cartas ou sem deck, o Início, a Coleção, Decks e o PvE levam ao pacote, em vez de dar erro.

## 3. Baús temáticos (D4–D5)

- Quatro baús: **Pros**, **Heróis**, **Itens completos** e **Posição** (o jogador escolhe de 1 a 5; vêm pros e
  heróis aptos àquela posição). Times ficam na carta avulsa.
- Cada baú tem **5 cartas** do tema, com as **chances normais** de raridade (sem garantia).
- Custam **80 Pontos**, calibrados no ECON-r5 dentro da faixa aprovada de 80 a 140. Nunca custam Marizetes.
- Contam no **mesmo limite diário** de baús. O VIP só tem o limite maior que já existe.
- Comparando o preço por carta: comum 8,6 < temático 16 < avulsa 40 Pontos.

## 4. Critérios

| # | Critério | Onde | Resultado |
|---|---|---|---|
| E1–E5 | os de sempre | `economy_sim.py` | passam (ECON-r5) |
| E6 | só temáticos encurtam no máximo 20% o tempo até o deck de referência, em comparação com só comuns | `economy_sim.py` | gratuito −9,6% (fica mais lento), VIP +2,9%: passa |
| E7 | os 5 baús iniciais montam um deck válido em 100% das seeds | `tests/test_chests.py` (200 seeds) e API | passa |
| P1–P5 | circuito; P5 = ponte Amador → Regional com o novo início | `pve_sim.py` | PVE-r5 |

O preço de 80 foi escolhido porque deixa o baú temático **neutro**: não é atalho de progressão (E6) e também não é
armadilha. A 100 Pontos, quem só comprasse temáticos levaria 25% mais tempo.

## 5. Fora do escopo

Garantia de raridade nos temáticos, baú de times e compra com Marizetes. Só com um plano novo.
