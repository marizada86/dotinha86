# SPEC-DOTA86-001 — Motor offline M0

Status: APROVADA r1 (derivada de PLAN-DOTA86-001 r1, aprovado em 2026-11-30)
Escopo: somente a etapa M0 do plano. Nenhum site, banco, VPS, dependência externa, commit ou publicação.

## Objetivo
Ter um motor de regras determinístico, em Python puro (só a biblioteca padrão), que resolva partidas do Dota86 e permita medir o balanceamento com o pool de testes de 124 cartas (§8.1 do plano). Este mesmo módulo será importado pelo Django no M1.

## Requisitos

| ID | Requisito |
|----|-----------|
| R1 | Modelos: Pro, Herói, Item, Time, ItemInstance (com durabilidade), Slot (pos 1–5: pro + herói + ≤ 6 itens), Lineup (5 slots + carta de time + tática). |
| R2 | Catálogo carregado de JSON em `data/seed/` e validado (ids únicos, referências existentes, 5 posições, ≤ 6 itens por slot). |
| R3 | PW por slot e fase segundo §4 do plano: base da fase do herói + itens (principal ×1.0, secundário ×0.3, universal: todos ×0.45) × multiplicador de item por fase × nível do pro × sinergia × tática × bônus de time. Item com durabilidade 0 não contribui. |
| R4 | Sinergia: herói no pool assinatura 1.15; herói apto para a posição 1.0; inapto 0.80; pro fora da própria posição ×0.90 adicional. |
| R5 | Carta de time: +3/6/9/12% com 2/3/4/5 pros do time (mesma edição); +5% na fase favorecida se a tática for a assinatura do time. |
| R6 | Fases: early (3 lanes), mid (3 lanes + luta 3v3 mid + sups), late (5v5). |
| R7 | Barra de push de −100 a +100, atualizada a cada duelo; ±100 = trono derrubado (fim imediato). Ao final do late: vence o sinal da barra; empate → PW acumulado; empate total → lado A (declarado no resultado). |
| R8 | Táticas: equilibrada, push cedo, farmar para o late, gank mid, com os multiplicadores do plano (§5.1). |
| R9 | Resolução 100% determinística: mesmos lineups → mesmo resultado. Cada duelo gera uma linha legível de explicação. |
| R10 | Durabilidade: toda partida consome 1 de cada item equipado com durabilidade > 0 (D13). Queimar carta repara (comum +1, rara +2, épica total), sem passar do máximo. |
| R11 | Constantes de regra centralizadas em um único lugar (`rules.py`) para balancear sem mexer na lógica. |
| R12 | CLI de simulação em lote que gera relatório JSON + Markdown em `.atena/evidence/`. |

## Critérios de aceite do M0 (metas do plano)

| ID | Métrica | Alvo |
|----|---------|------|
| A1 | Win rate de cada tática (times aleatórios) | ≤ 60% |
| A2 | Win rate de cada herói e de cada carta de time quando presentes | ≤ 60% |
| A3 | Partidas encerradas por trono antes do late | 20–35% |
| A4 | Carry de curva late na pos 1 vence a luta late (experimento controlado) | > 65% |
| A5 | Item fora do atributo principal nunca supera um item no atributo de mesma raridade | 0 violações |
| A6 | Partidas até o primeiro item zerar (sem queima) | 3–5 |
| A7 | Time montado com critério (pool assinatura, itens no atributo) vence times aleatórios | ≥ 75% |
| A8 | Toda partida explicável: cada duelo tem uma linha de log | 100% |

## Fora de escopo
Interface, banco, contas, baús, mercado, PvP, temporadas e teto por categoria competitiva (entra no M2, junto com o matchmaking).

## Dados-semente
Seis times **históricos** campeões de TI (Na'Vi TI1, Liquid TI7, OG TI8, Spirit TI10, Tundra TI11, Liquid TI13). Os três times atuais previstos no plano ficam para a importação de dados, porque as line-ups atuais precisam ser confirmadas na fonte. Pools assinatura e valores são **seed para balanceamento, com curadoria pendente**.

## Execução r1 (2026-11-30)

Implementado. 25 testes `unittest` passam; A1–A8 passam na evidência `.atena/evidence/M0-balance-r1.{md,json}` (20.000 partidas, seed 86).

### Adições feitas durante o balanceamento (aprovadas pelo dono em 2026-11-30)
- **High ground**: o trecho de empurrão além de 50 na barra, rumo à base inimiga, rende ×0,6. Sem isso, qualquer quantidade de push que derrube o trono antes do late em 20–35% das partidas fazia o "push cedo" dominar (até 75%) e o "farmar para o late" cair para 19%.
- **Assinatura "equilibrada"**: times cuja tática assinatura é a equilibrada recebem +2% em todas as fases. Antes eles nunca ganhavam o bônus de assinatura (Na'Vi TI1 caiu para 27% entre times com critério).
- Valores de `rules.py` ajustados em relação ao plano (pesos de push 30/25/40/80, margem ×8, multiplicadores de tática); curvas de Puck, Queen of Pain, Medusa, Ember Spirit, Invoker e Lich retocadas em `heroes.json`.

### Achados abertos
- **I1**: entre times montados com critério, o OG TI8 vence 67% (alvo informativo ≤ 60%) e o Liquid TI7 só 40%. Provável causa: os pools assinatura (curadoria pendente) combinados com o gank mid. Tratar na r2 com curadoria dos pools, não com regra.
- **A7 = 100%**: time com critério nunca perde para aleatório. Isso mostra que a montagem importa, mas também que a diferença de poder é grande (sinergia ×1,15 · time +12–17% · itens no atributo). O teto por categoria competitiva (M2) precisa absorver essa diferença no matchmaking.
- A6 passa por construção (durabilidade 3–5), não por comportamento emergente.

## Execução r2 (2026-11-30): curadoria e equilíbrio entre times

Evidência: `.atena/evidence/M0-balance-r2.{md,json}` (20.000 partidas, seed 86). 25 testes passam. **A1–A8 passam; I1 passa (times com critério entre 41% e 59%).**

### O que mudou (aprovado pelo dono em 2026-11-30)
1. **Fórmula do herói universal** (altera R3): era soma dos atributos × 0,6; passa a ser soma × 0,45 + maior atributo do item × 0,35. Com a fórmula antiga, os universais ficavam fortes com itens aleatórios e fracos com build otimizada (25–44% dentro de times bem montados).
2. **Invoker e Storm Spirit** passam da curva "late" para a curva "mid" (heróis de tempo de mid game, como no Dota). Mids de curva late perdiam early e mid sem compensação e afundavam os times que os tinham no pool.
3. **Pudge** passa a ser apto à posição 2 (Pudge mid do Dendi).
4. **Liquid TI13**: tática assinatura muda de "farmar para o late" para "equilibrada" (pool de push com tática de farm era incoerente).
5. Táticas: push cedo early ×1,12 (era 1,15); farmar para o late late ×1,30 (era 1,25).
6. Curvas dos 40 heróis recalibradas por `tools/calibrate.py` (só a altura da curva; o perfil é mantido). Cópia de antes da calibração no scratchpad da sessão.
7. Métrica I1 redefinida como força própria (tática aleatória); I2 (tática assinatura fixa) passa a ser só informativa.

### Novas ferramentas
- `tools/calibrate.py`: mede cada herói em metade das partidas com o pro jogando um herói do próprio pool e build otimizada, e na outra metade com times aleatórios; sugere ou aplica (`--apply`) a escala de cada curva.

### Achados
- **Hipersensibilidade da resolução determinística**: entre times de força parecida, uma vantagem de 1–3% em todos os duelos vira vitória quase certa. Ajustes de 1–3% nas táticas moviam times de 66% para 19% no I2.
- **I2 (ecossistema com táticas fixas) vai de 24% a 76%.** Teste fora do motor: ruído de ±3%, ±5% e ±8% no PW do duelo só estreita para 40–65%. Ou seja, I2 mede o pedra-papel-tesoura das táticas, não um defeito: com cada time preso a uma tática, os counters aparecem. Como o jogador escolhe a tática livremente, a métrica de balanceamento é o I1. **Recomendação: manter D1 (sem RNG)** e revisitar se, no PvP do M2, todos convergirem para uma única tática.
- A7 segue em 100%: a montagem importa muito; o teto por categoria (M2) precisa absorver isso.
