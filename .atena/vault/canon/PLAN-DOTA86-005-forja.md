# PLAN-DOTA86-005 — Itens: descobrir no baú, forjar a cópia

Status: **APROVADO r1** (2026-11-30: "opção C aprovada", com as recomendações: cópia Comum sem fusão nem desmonte e
queimável; preço definido pelo simulador mantendo E2–E4; plano e simulação antes do código).
Parâmetros calibrados no [ECON-r2](../../evidence/ECON-r2.md) (2 por dia) e confirmados no [ECON-r3](../../evidence/ECON-r3.md) (1 por dia, decisão do dono). **Atenção (§4): a calibração mudou a forma do preço** (grátis com
limite diário, em vez de Fragmentos).

## 1. Objetivo

"Quem gosta de colecionar batalha um pouco, e quem gosta de batalhar coleciona um pouco."
Os itens são a maior parte do deck (até 50 cartas) e 60% do conteúdo dos baús. Só no baú, o batalhador depende de
sorte; só na loja, o colecionador perde metade do álbum.

## 2. Regra

1. **Colecionar descobre.** O 1º exemplar de um item recebido (baú, carta avulsa, recompensa) o **descobre** no álbum.
   Raridade continua vindo só de baú e fusão, e continua decidindo o potencial (PLAN-003).
2. **A Forja fabrica cópias** de itens **que o jogador possui** (revisão de 2026-12-02: antes bastava ter descoberto; agora exige uma cópia que não seja da Forja na coleção; desmontar ou queimar a última cópia tira o direito), na loja de combate:
   - cópia **Comum** (durabilidade 3);
   - **não funde e não desmonta** (sem laço de Fragmentos; a raridade continua sendo coleção);
   - **pode ser queimada** (vira reparo de outro item);
   - itens de requisito **Épico e Lendário não são forjáveis** (ver §4).
3. **Grátis, 1 forja por dia** (decisão do dono em 2026-11-30; a calibração testou 2). Assinante tem o mesmo limite.
4. Carta avulsa (40 Pontos, 4 por dia) continua valendo para qualquer carta, inclusive itens ainda não descobertos.
5. Marizetes não entram na Forja (PLAN-003 §4.4).

## 3. Experiência

- Batalhador: perdeu ou quebrou um item barato da build? Forja de graça (1 por dia), sem depender de baú.
- Colecionador: cada item novo do baú destrava uma linha do álbum **e** uma receita da Forja; Épicos e Lendários
  continuam só de baú e fusão.

## 4. O que a simulação mostrou (ECON-r2)

| Variante | E2 (dias, gratuito) | E3 (assinante) | Itens utilizáveis no dia 7 |
|---|---|---|---|
| Sem Forja | 45,5 | 0,17–0,19 | 56% |
| Fragmentos (15–50), até 3/dia | 59 | **0,32** | 66% |
| Fragmentos, sem limite | **não fecha em 120 dias** | — | 64% |
| Pontos (20–80), até 3–5/dia | **72 ou não fecha** | **0,35** | 49–55% |
| **Grátis, até 2/dia, até Rara** | **46–47** | **0,18–0,21** | **67%** |

- Paga em **Fragmentos**, a Forja disputa a moeda da fusão e do reparo: o jogador que forja todo dia atrasa a própria
  raridade, e o gratuito perde mais que o assinante (o baú grátis extra do assinante vira sobras e Fragmentos) — quebra
  a salvaguarda E3 contra pay-to-win.
- Paga em **Pontos**, tira baús: menos descoberta e menos sobras; pior em tudo.
- **Grátis com limite**, só economiza reparo: E2 e E4 passam; E3 fica no teto (0,213 / 0,183 / 0,196 em três seeds;
  sem Forja 0,165–0,187).
- O ganho do batalhador é limitado pela **descoberta**: no dia 7, ~22% dos itens do deck-alvo ainda não saíram em
  nenhum baú. É o lado "coleciona um pouco".

## 5. Pontos de atenção

- Com 1 forja por dia (ECON-r3): E2 45–46 dias, E5 +8 a +9,5 p.p., E3 0,174 / 0,178 / 0,217 em três seeds (sem Forja
  0,165–0,187). E3 oscila em torno do teto entre seeds: observar no playtest.
- Métrica nova E5: ganho de itens utilizáveis no dia 7 contra o jogo sem Forja ≥ +8 p.p. (r2: +10,4 p.p.). **Revista em 2026-11-30** (catálogo beta e baú de 7 cartas): com a Forja ≥ 65% e ganho ≥ +5 p.p. **Revista em 2026-12-01** (DUR-r3, decisão do dono): o E5 é avaliado pela **média de 3 seeds pareadas** (seed, seed+1, seed+2), porque numa seed só o ganho oscila cerca de ±0,01. Alvo mantido.
- Achado do simulador corrigido: a montagem do deck-alvo preferia uma cópia quebrada de raridade certa a uma cópia
  Comum utilizável; a métrica de itens utilizáveis conta cópias com durabilidade.

## 6. Implementação (feita em 2026-11-30)

`economy.py` (FORGE_*), `Card.forged` (migração), `services.forge` com limite diário, desmontar e fundir recusam
cópias forjadas, queima aceita, álbum marca descobertos (`Player.discovered`), loja de combate com a Forja, testes.

Feito: `economy.py` (FORGE_*), migração 0004 (`Card.forged`, `Player.forges_today`, `ItemDiscovery` com preenchimento
dos itens já possuídos), `services.forge`/`forge_state`, `GET|POST /api/combat/forge`, fusão e desmonte recusam cópias
forjadas, painel da Forja na loja de combate, etiqueta "forjada" na carta. Testes: 39 da API (6 da Forja).
