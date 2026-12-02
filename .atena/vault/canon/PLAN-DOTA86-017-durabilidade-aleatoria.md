# PLAN-DOTA86-017 — Durabilidade com faixa aleatória por raridade

Status: **APROVADO r1** (2026-12-01, "plano aprovado": Q1–Q7 como recomendado). Execução em `SPEC-DOTA86-015`.
Data: 2026-12-01
Base: PLAN-DOTA86-002 §3.1 (queima), PLAN-DOTA86-003 §2 (raridade → durabilidade 3/4/5/6), PLAN-DOTA86-005 (Forja)
Pedido: "A durabilidade deve ter um range aleatório, de acordo com a raridade."

> Atenção: revê a tabela de durabilidade do PLAN-DOTA86-003 (valor fixo por raridade). Queima, reparo, potencial e desgaste por partida **não mudam de regra**, só passam a olhar o máximo da própria carta.

---

## 1. Como é hoje

- A carta de item guarda só a durabilidade **atual**. O **máximo** é derivado da raridade (`R.RARITY_DURABILITY = 3/4/5/6`) em ~10 lugares: criação da carta, queima, custo de reparo, reparo automático, validação do catálogo, `views` (`durability_max`), colecionador do tutorial, sandbox, Manual.
- Consequência: para o máximo variar por carta, ele **precisa virar um dado da carta**. Essa é a mudança estrutural do plano; o resto é ajuste.
- Boa notícia: a UI (`Card.jsx`, `CombatShop.jsx`) já desenha a barra a partir de `durability_max` vindo da API. Ela quase não muda.

## 2. Proposta

### 2.1 Faixas (recomendação)

| Raridade | Hoje | Faixa proposta | Média | Pesos (baixo / meio / alto) |
|---|---|---|---|---|
| Comum | 3 | **2–4** | 3 | 25% / 50% / 25% |
| Rara | 4 | **3–5** | 4 | 25% / 50% / 25% |
| Épica | 5 | **4–6** | 5 | 25% / 50% / 25% |
| Lendária | 6 | **5–7** | 6 | 25% / 50% / 25% |

Por quê:
- **A média fica igual à de hoje.** O desgaste esperado, o custo de reparo e a calibração da economia (ECON-r6) continuam valendo em média. A mudança vira sabor de coleção, não reequilíbrio.
- **Distribuição triangular** (meio mais provável): a ponta da faixa vira um achado ("comum de 4"), como o float no CS86, sem deixar a carta média rara.
- **Sobreposição de só 1 ponto** entre raridades vizinhas: uma comum sortuda (4) iguala uma rara azarada (3), mas nunca a supera em média, e a raridade continua mandando no potencial (que não muda).

Alternativas consideradas (não recomendadas):
- *Faixas sem sobreposição* (2–3 / 4–5 / 6–7 / 8–10): sobe a média, obriga a recalibrar toda a economia de reparo e queima.
- *Faixas largas* (1–5…): uma comum pode nascer com 1, o que é frustrante e vira lixo imediato.

### 2.2 Quando se sorteia

| Origem da carta | Máximo | Motivo |
|---|---|---|
| Baú, recompensa, pacote | **Sorteado** na faixa | É o ponto do pedido |
| **Fusão** | Sorteado na faixa nova, **com piso = maior máximo das duas cartas fundidas** | Fundir nunca pode parecer perda (comum 4 + comum 4 → rara ≥ 4) |
| **Forja** | **Fixo no meio** da faixa | A Forja é a via garantida; não pode virar roleta |
| Kit inicial / tutorial (colecionador) | **Fixo no meio** | Tutorial determinístico, números do Guia batem |
| Sandbox (Playtester) | Meio por padrão, **editável** | Testar pontas da faixa à mão |

- Sorteio só no servidor (`SystemRandom`, como os baús), registrado no extrato da carta (`_move`) para auditoria.
- O máximo **nunca muda** depois de criado. Reparo e queima enchem até ele.

### 2.3 O que não muda

- Desgaste: 1 por partida, só nos itens comprados.
- Queima: doa a durabilidade atual; teto = máximo da carta-alvo.
- Reparo por Fragmentos: `(máximo − atual) × 4` (era × 5 até 2026-12-02; dono aprovou a redução após ECON-r11/r12). Carta de máximo alto custa mais para encher do zero, o que é coerente (ela também rende mais partidas).
- Desmontar: valor por raridade, **não** pelo máximo (recomendação: não premiar desmontar carta boa).
- Potencial, poder em partida: nada.

### 2.4 Cartas que já existem

Recomendação: **mantêm o máximo de hoje** (3/4/5/6 = meio da faixa nova). Ninguém perde nada e ninguém ganha re-sorteio. A migração grava `durability_max` a partir da raridade.

### 2.5 Como o jogador vê

- Barra segmentada já funciona com qualquer máximo (até 7 segmentos; conferir largura na carta pequena).
- Na dica da carta: "Durabilidade máxima **4** (Comum: 2–4)". Quando a carta está no **topo da faixa**, um selo discreto ("edição resistente"). Sem selo para o fundo da faixa, para não envergonhar a carta.
- Abertura de baú: o máximo aparece na revelação.
- Manual/Guia: a tabela de raridade passa a mostrar faixas; os números saem do motor (MAN0), não do texto.

## 3. Impacto técnico

| Camada | Mudança |
|---|---|
| `engine/dota86/rules.py` | `RARITY_DURABILITY` → `RARITY_DURABILITY_RANGE` + `DURABILITY_ROLL_WEIGHTS`; função `roll_max_durability(rarity, rng, floor=None)` e `mid_durability(rarity)` |
| `engine/dota86/model.py` | `ItemInstance` ganha `max_durability` |
| `engine/dota86/durability.py`, `catalog.py` | Usam o máximo da instância; validação: máximo dentro da faixa, atual em `0..máximo` |
| `engine/dota86/snapshot.py` | Retrato **v2**: item vira `[id, raridade, atual, máximo]`; v1 continua lendo (máximo = meio da faixa) — retratos de PvP salvos não quebram |
| `engine/dota86/collector.py`, `manual.py` | Meio da faixa; Manual exporta as faixas |
| `api/game/models.py` + migração | `Card.durability_max` (nulo para não-itens), backfill pela raridade |
| `api/game/services.py` | `_new_card` sorteia (ou recebe máximo fixo); `fuse` com piso; `burn`, `_repair_cost`, `auto_repair*`, montagem do `ItemInstance` usam `c.durability_max` |
| `api/game/views.py` | `durability_max` vem do campo, não da raridade |
| `web/src/sandbox.js` | Máximo editável; formato do retrato v2 |
| `web/src/Card.jsx`, Guia | Faixa na dica, selo de topo, textos do Manual |
| `tools/economy_sim.py`, `pve_sim.py` | Sortear o máximo em vez de usar o fixo |
| `dev_worn_account` | Gerar cartas com máximos variados |

## 4. Fases

| Fase | Entrega | Pronto quando |
|---|---|---|
| **DUR0** | Motor: regras, `ItemInstance`, sorteio, retrato v2 (lendo v1) | Testes: distribuição com seed fixa, piso da fusão, v1→v2 |
| **DUR1** | API: campo + migração, criação/fusão/Forja/queima/reparo | Testes do `api/game/tests.py` verdes; cartas antigas iguais |
| **DUR2** | UI: dica com faixa, selo de topo, revelação do baú, sandbox, Manual | `check_sandbox.mjs` verde; conferência visual da barra de 7 |
| **DUR3** | Evidência `ECON-r7`: simulação econômica com máximo sorteado vs. fixo | Custo médio de reparo por partida e Fragmentos/semana dentro de ±5% do ECON-r6 |

## 5. Decisões para o dono

| # | Pergunta | Recomendação |
|---|---|---|
| Q1 | Faixas | **2–4 / 3–5 / 4–6 / 5–7** (média igual à de hoje) |
| Q2 | Distribuição | **Triangular 25/50/25** |
| Q3 | Fusão | **Sorteio com piso = maior máximo das duas** |
| Q4 | Forja e tutorial | **Fixos no meio da faixa** |
| Q5 | Cartas existentes | **Mantêm o máximo atual** (sem re-sorteio) |
| Q6 | Desmontar | **Valor só pela raridade** |
| Q7 | Selo visual | **Só para o topo da faixa** |

Aprovado o plano, ele vai para `canon/` e as fases viram spec (`SPEC-DOTA86-015`). Commits de cada fase só com autorização da rodada.
