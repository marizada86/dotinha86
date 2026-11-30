# PLAN-DOTA86-006 — Catálogo inicial (beta)

Status: **APROVADO r1** (2026-11-30: Q1–Q5 aprovadas pelo dono conforme as recomendações, incluindo o importador do OpenDota).
Base: PLAN-DOTA86-001 §8 e §10 (Q2: ~60 heróis, ~60 itens completos + 16 iniciais, ~60 pros em 12 times, 12 cartas
de time, crescendo por temporada).
Atenção: nomes, line-ups e atributos abaixo vêm da memória do assistente e **precisam ser conferidos na curadoria**
(Liquipedia/OpenDota). O que está marcado com "a confirmar" é o mais incerto.

## 1. Tamanho

| Camada | Hoje (pool de testes) | Beta | Acrescentar |
|---|---|---|---|
| Times (cartas de time) | 6 | **12** | 6 |
| Pros | 30 | **60** | 30 |
| Heróis | 40 | **60** | 20 (4 por posição) |
| Itens completos | 48 | **60** | 12 |
| Itens iniciais | 16 | **16** | 0 |
| **Total** | 140 | **208** | 68 |

## 2. Times: 9 campeões históricos + 3 atuais

Por quê: campeões do The International têm line-up **fixa e conhecida** (sem manutenção), são o que o fã reconhece
e combinam com a edição "histórica" (requisito Épica). Os 3 atuais têm requisito Rara (mais fáceis para o jogador
novo) e são os que se renovam por temporada.

| # | Time | Edição | Situação |
|---|---|---|---|
| 1 | Natus Vincere | TI1 2011 | já existe |
| 2 | Team Liquid | TI7 2017 | já existe |
| 3 | OG | TI8 2018 | já existe |
| 4 | Team Spirit | TI10 2021 | já existe |
| 5 | Tundra Esports | TI11 2022 | já existe |
| 6 | Team Liquid | TI13 2024 | já existe |
| 7 | Invictus Gaming | TI2 2012 | novo (China) |
| 8 | Alliance | TI3 2013 | novo (Europa) |
| 9 | Evil Geniuses | TI5 2015 | novo (América do Norte) |
| 10 | Team Falcons | TI 2025 (a confirmar) / line-up atual | novo, **atual** |
| 11 | 2º time atual | escolher na curadoria pela classificação da temporada | novo, **atual** |
| 12 | 3º time atual | idem; de preferência de outra região (China ou América do Sul) | novo, **atual** |

Ficam de fora por repetirem line-up: OG TI9 (mesma line-up do TI8) e Spirit TI12 (4 de 5 iguais ao TI10). Alternativas
para trocar: Newbee TI4 e Wings TI6 (China).

Pros repetidos em edições diferentes (ex.: skiter e Sneyking em Tundra TI11 e Falcons) são **cartas diferentes**
("skiter TI11" e "skiter atual"), como já previsto nas edições do PLAN-001 §3.1.

## 3. Heróis: +20 (4 por posição)

Critérios: cobrir os pools assinatura dos 30 pros novos (meta do PLAN-001: ≥ 80% dos pools dentro do catálogo),
equilibrar atributos (hoje INT 15, AGI 11, STR 10, Universal 4) e manter por posição a mistura de curvas late, early
e push.

| Posição | Heróis novos | Por quê |
|---|---|---|
| 1 | Terrorblade, Slark, Wraith King, Lone Druid | carry late (TB), skirmish (Slark), STR, Universal (AdmiralBulldog/Alliance) |
| 2 | Void Spirit, Kunkka, Leshrac, Lina | Universal, STR, push alto (Leshrac), mid clássico |
| 3 | Magnus, Batrider, Bristleback, Beastmaster | iniciadores Universal, STR tanque, push (Beastmaster) |
| 4 | Tiny, Snapfire, Hoodwink, Spirit Breaker | STR, Universal, AGI, gank |
| 5 | Io, Chen, Treant Protector, Disruptor | Io (Universal, assinatura de vários pros), Chen (push), STR, INT |

Resultado aproximado: INT 18 · STR 16 · AGI 14 · Universal 12 (atributos a conferir no patch da curadoria).
A lista final se ajusta aos pools assinatura: troca-se um herói da tabela por outro do pool quando a cobertura pedir.

## 4. Itens completos: +12

| Item | Requisito pelo custo (aprox.) | Papel |
|---|---|---|
| Echo Sabre | Comum | STR/INT, early |
| Spirit Vessel | Comum | suporte |
| Lotus Orb | Rara | defensivo |
| Nullifier | Rara | AGI |
| Hurricane Pike | Rara | AGI/STR |
| Sange and Yasha | Rara | híbrido STR/AGI |
| Kaya and Sange | Rara | híbrido INT/STR |
| Ethereal Blade | Épica | AGI/INT |
| Silver Edge | Épica | STR/AGI |
| Bloodthorn | Lendária | INT |
| Overwhelming Blink | Lendária | STR |
| Arcane Blink | Lendária | INT |

Distribuição final aproximada: Comum 20 · Rara 14 · Épica 18 · Lendária 8. A Forja (até Rara) passa a cobrir 34 dos
60 completos.

## 5. Itens iniciais: manter os 16

Os 16 atuais já cobrem botas, atributos e consumíveis. Mudar mexe na loja inicial, no farm e na calibração do F1–F6.

## 6. Como fazer (ordem)

1. **Times e pros** primeiro: line-ups, posições e pools assinatura (Liquipedia para as históricas; OpenDota para os
   atuais e para os heróis mais jogados de cada pro).
2. **Heróis**: fechar os 20 pela cobertura dos pools; curva early/mid/late pelo win rate por duração (OpenDota), push e
   posições à mão.
3. **Itens**: custo e atributos do patch, convertidos para a escala do Dota86.
4. **Rebalancear tudo** com as ferramentas existentes: `calibrate.py` (curvas), `simulate.py` (A1–A8, F1–F6, E1),
   `economy_sim.py` (E2–E5; o catálogo maior dilui os baús, então E2 deve piorar e pode pedir ajuste), `pve_sim.py
   --calibrate --apply` (P1–P4). Esperar 1–2 rodadas de ajuste.
5. Testes e um novo pacote de evidências (M0-balance-r7, ECON-r4, PVE-r4).

## 7. Riscos

- **Diluição dos baús**: com 208 cartas em vez de 140, cada carta específica sai ~1/3 menos. Afeta E2 (dias até o
  deck a 100%) e a descoberta da Forja. O simulador mede antes de publicar.
- **Dados de memória**: line-ups, campeão de 2025 e atributos precisam de conferência.
- **Acesso ao OpenDota**: chamada a serviço externo público (sem dados pessoais); pedir aprovação antes de rodar o
  importador.

## 8. Perguntas

- **Q1**: 9 campeões históricos + 3 atuais (recomendado), ou 12 campeões históricos?
- **Q2**: Os 3 históricos novos: iG TI2, Alliance TI3 e EG TI5 (recomendado), ou trocar algum por Newbee TI4/Wings TI6?
- **Q3**: Os 20 heróis e 12 itens da §3–§4 como ponto de partida, ajustados pelos pools assinatura na curadoria?
- **Q4**: Manter os 16 itens iniciais?
- **Q5**: Autorizar um importador do OpenDota (API pública) para curvas de heróis e pools dos pros atuais?
