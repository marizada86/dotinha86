# PLAN-DOTA86-001 — Plano inicial do Dota86

Status: **APROVADO r1.1** (r1 aprovado em 2026-11-30; r1.1 incorpora high ground e assinatura equilibrada, aprovados no mesmo dia)
Data: 2026-11-30
Fontes: SRC-001 (transcrição de 2026-11-28), SRC-002 (resumo do CS86), entrevista de 2026-11-30

---

## 1. Visão

O Dota86 é um jogo **colecionável de combate** do Marizverso, irmão do CS86: mesma estrutura de coleção, baús, mercado, assinatura e temporadas, mas com um combate de **"super trunfo" em 3 fases**. A diferença está no confronto, que é comparativo, determinístico e legível, em vez de simulado. O jogador monta 5 posições (pro + herói + até 6 itens), escolhe uma tática e assiste à resolução, que dá para entender de cabeça.

Diferença em relação ao CS86, em uma frase: **o CS86 simula, o Dota86 compara.**

## 2. Decisões tomadas na entrevista

| # | Tema | Decisão |
|---|------|---------|
| D1 | Resolução do confronto | Trunfo em 3 fases (early/mid/late) por rota, com crescimento % por herói e barra de push. RNG mínimo ou nenhum. |
| D2 | Camadas de carta | **Pro + Herói + Itens** (ex.: Dendi + Invoker + 6 itens) |
| D3 | Propriedade intelectual | Nomes reais (heróis, itens, pros), como fan game. Arte própria (ver riscos, §9). |
| D4 | Base técnica | Projeto e repositório próprios, mesma stack do CS86: React + Django + PostgreSQL, conta Marizverso, VPS isolada, `dota86.marizverso.com` |
| D5 | Durabilidade | Itens com N usos por partida (ex.: 3/3); **queimar** carta repara; item em 0 fica inativo, não é destruído |
| D6 | Vitória | **Barra de push** em cabo de guerra; quem chega ao fim derruba o trono; se ninguém chegar, decide o PW acumulado |
| D7 | Dados | Base em dados reais (win rate por duração de partida via OpenDota/Dotabuff) + curadoria manual; heróis fixos por patch; pros com edições atuais e históricas |
| D8 | Interação | **Tática pré-jogo** (1 escolha que muda os pesos das fases) |
| D9 | Sinergia | Pro tem **posição (1–5) + pool de heróis assinatura** |
| D10 | Itens | **Somente itens finais** no MVP (sem componentes ou receitas) |
| D11 | Evolução | **O pro sobe de nível** (XP + duplicatas, como no CS86); o herói é fixo; o item tem durabilidade |
| D12 | Escopo herdado do CS86 | Baús + coleção, PvP assíncrono + PvE, mercado/leilão, assinatura + temporadas (todos, mas em fases; ver §7) |
| D13 | Gasto de durabilidade | **Toda partida** gasta durabilidade (casual, PvE e ranqueada) |
| D14 | Carta de time | **Existe carta de Time/Organização** (mecânica proposta em §3.4) |

## 3. Cartas

### 3.1 Pro (jogador profissional)
- **Posição**: 1 (safe carry), 2 (mid), 3 (offlane), 4 (soft sup), 5 (hard sup)
- **Pool assinatura**: 3–5 heróis (ex.: Dendi → Invoker, Pudge, Puck)
- **Nível**: 1–20 por XP de partidas + duplicatas, progresso permanente (mesma curva do CS86, para reaproveitar o balanceamento)
- **Edições**: atual (stats atualizados), histórica (fixa, ex.: "Dendi TI1"), comemorativa
- Papel no cálculo: **multiplicador** (nível e sinergia), nunca a fonte principal de PW

### 3.2 Herói
- **Atributo principal**: STR / AGI / INT / Universal
- **Curva de poder**: PW base em early / mid / late, derivada do win rate por duração de partida e revisada à mão. É ela que diferencia o carry de late (fraco no início, com crescimento alto) do herói de lane forte.
- **Push**: 0–10 (Nature's Prophet ≈ 10, Witch Doctor ≈ 2)
- **Posições aptas**: quais das 1–5 ele joga sem penalidade
- Fixo: não sobe de nível; só muda com o rebalanceamento de patch

### 3.3 Item
- Itens finais do Dota (BKB, Aghanim's, Daedalus, Tarrasque…)
- Atributos: STR / AGI / INT e, opcionalmente, **Push** ou uma **tag de passiva simples** (ex.: "anula o bônus de tática inimiga na luta late", "+X% em lane")
- **Durabilidade** máx. 3 (raros talvez 4–5); −1 por **toda** partida (D13)
- **6 slots por herói**: a build completa é o ideal, mas a durabilidade obriga a revezar itens

### 3.4 Time / Organização (D14; mecânica proposta)
- **6º slot** do elenco, equivalente ao coach do CS86
- Bônus de sinergia por quantidade de pros do mesmo time: 2 → +3%, 3 → +6%, 4 → +9%, 5 (line-up completa) → +12% no PW
- Edição histórica do time (ex.: "Na'Vi TI1") casa só com pros da mesma edição; a atual, com pros atuais
- Tática assinatura "equilibrada" dá +2% em todas as fases (aprovado em 2026-11-30, r1.1)
- Pode ter uma **tática assinatura** (ex.: OG → "Farmar para o late" com +5% extra)
- Fica sujeito ao teto por categoria competitiva

### 3.5 Regra central do áudio: atributo principal
O item só rende PW cheio se o atributo dele bater com o principal do herói. Invoker (INT) + item INT = PW cheio; Tarrasque (STR) no Invoker ≈ desperdício.

## 4. Fórmula de poder (proposta inicial para balancear)

```
PW(slot, fase) =
    ( Herói.base[fase]
    + Σ itens.atrib_principal × 1.0
    + Σ itens.atrib_secundário × 0.3
    + Σ itens.bônus_fase[fase] )
  × (1 + Pro.nível × 0.01)          # nível 20 = +20%
  × Sinergia                         # pool assinatura 1.15 · posição certa 1.0 · fora de posição 0.80
  × Tática[fase]
```

- Itens pesam mais com o avanço da partida (multiplicador de item: early 0.5, mid 1.0, late 1.3), o que reflete o farm.
- Cada componente tem **teto por categoria competitiva** (como no CS86), para o nível do pro não decidir sozinho.
- Todos os números são **pontos de partida**. O balanceamento real virá do simulador offline (M0).

## 5. A partida

### 5.1 Táticas pré-jogo (D8)
| Tática | Early | Mid | Late | Extra |
|---|---|---|---|---|
| Push cedo | ×1.20 | ×1.05 | ×0.85 | +25% push |
| Farmar para o late | ×0.85 | ×1.00 | ×1.20 | — |
| Gank mid | ×1.00 | ×1.15 | ×0.95 | dobra o peso da lane mid |
| Equilibrada | ×1.00 | ×1.00 | ×1.00 | — |

As táticas formam um pedra-papel-tesoura leve: push cedo pune quem farma, e quem farma vira o jogo se o adversário não fechar antes.

### 5.2 Fases
1. **Early (lanes)**: três duelos
   - Safe (pos 1 + 5) × Off inimiga (pos 3 + 4)
   - Mid (pos 2) × Mid
   - Off (pos 3 + 4) × Safe inimiga (pos 1 + 5)
2. **Mid (rotações)**: as mesmas três frentes com os valores de mid, mais uma **luta 3v3** fixa (mid + os dois sups contra o mesmo trio). Nesta fase o pool assinatura começa a pesar.
3. **Late (teamfight)**: **5v5**, a soma do PW de late dos cinco.

Isso aproveita a ideia do áudio (lutas pequenas no começo, 5v5 no fim) sem o RNG de quantidade de lutas. Se depois quiserem mais variação, entra um RNG *opcional* de formato no mid, com seed exibida no replay.

### 5.3 Barra de push (D6)
- Barra de −100 a +100, começando em 0.
- Cada duelo vencido empurra: `push = peso_fase × margem_normalizada × (1 + Push_do_time/50)`
  - Pesos sugeridos: early 20, mid 30, late 50 (para o total possível passar de 100)
- Chegou a ±100: **trono derrubado**, vitória imediata (um time de push forte pode fechar antes do late).
- Se terminar o late sem ninguém chegar: vence o lado em que a barra está; empate → maior PW acumulado.
- **High ground** (aprovado em 2026-11-30, r1.1): o trecho de empurrão que passa de 50 na barra, rumo à base inimiga, rende ×0,6.
- Isso realiza o que o áudio pede: "se um time tiver muito push e a partida durar muito, ele ganha", e "push muito avançado fica difícil de virar".

### 5.4 Apresentação
Uma tela de "placar de trunfo" por fase, com cartas lado a lado, números grandes e a barra se movendo. A resolução é instantânea e o replay dura cerca de 20–40 s, com opção de pular. Formatos BO1/BO3/BO5 por modalidade, como no CS86.

## 6. Economia (herdada do CS86, com ajustes)

- **Três recursos**: pontos, moeda cosmética, materiais. Baús comprados com pontos ganhos no jogo; venda de cartas no mercado rende pontos (áudio: "o dinheiro que você vende").
- **Queimar** (D5): qualquer carta queimada repara a durabilidade de um item (comum +1, rara +2, épica: reparo total). É o sumidouro principal de duplicatas, junto com o nível do pro.
- **Mercado**: trocas, ofertas, leilão, lista de desejos, taxa de 5%. Pro negociado volta ao nível 1 (regra do CS86); item negociado mantém a durabilidade atual.
- **DOTA86+** (10 marizetes): baús plus, mais aberturas diárias e cosméticos.
  - ⚠ O áudio cita "pequenas vantagens no leilão". **Recomendação**: limitar a conveniência (mais anúncios simultâneos, lista de desejos maior, aviso antecipado de leilão) e **nunca** dar desconto de taxa ou prioridade de lance. Assim se mantém o princípio do CS86 de que a assinatura não traz vantagem de combate nem de preço.
- **Temporadas** de 90 dias com reset parcial e passe com trilha gratuita e premium cosmética.

## 7. Roadmap recomendado

O MVP herda as quatro frentes (D12), mas em **ordem**: cada etapa só começa quando a anterior tem evidência em `.atena/evidence/`.

| Etapa | Entrega | Critério de saída |
|---|---|---|
| **M0 — Motor offline** | Módulo Python puro (`engine/`) com as cartas, a fórmula, as fases, o push e as táticas. CLI que roda 10k partidas. Catálogo seed: ~40 heróis, ~50 itens, ~30 pros. | Nenhuma tática vence > 60% contra as outras; carry de late vence o late em > 65% quando chega lá; item fora do atributo principal nunca é a melhor escolha; partida legível (todo duelo explicável em uma linha) |
| **M1 — Coleção + PvE** | Django + React: login Marizverso, baús iniciais, abertura animada, álbum, montagem do time (5 × pro/herói/6 itens), queima/reparo, circuito PvE | Playtest interno: novo jogador monta o time e vence o 1º circuito em < 15 min |
| **M2 — PvP assíncrono + ranking** | Times de defesa salvos, desafio, patente por categoria de poder, recompensas com limite | Matchmaking sem extremos de poder; replay reproduzível pela seed |
| **M3 — Mercado** | Trocas, leilão, lista de desejos, taxa, histórico de preços | Nenhum duplo gasto em teste de concorrência; logs de auditoria |
| **M4 — Assinatura + temporadas** | DOTA86+, passe, reset de 90 dias | Revisão de IP/monetização feita (§9) antes de cobrar |
| **Beta** | Playtesters do Marizverso, depois beta aberto | — |

Recomendo que o motor do M0 seja **a mesma biblioteca** usada pelo Django depois (Python puro, sem dependências), para que o balanceamento feito offline valha em produção.

## 8. Dados

- **Heróis**: importar do OpenDota o win rate por faixa de duração (<25 min, 25–40, >40) → normalizar para `base[early|mid|late]`; Push e posições à mão. Revisão por patch, não semanal.
- **Pros**: edições atuais atualizadas por temporada (não semanalmente, para não desbalancear); históricas fixas. Pool assinatura derivado dos heróis mais jogados e revisado à mão.
- **Itens**: valores de atributo do jogo, convertidos para a escala do Dota86 e revisados à mão.
- Painel admin de conteúdo e balanceamento herdado do CS86.

## 8.1 Pool de testes recomendado (M0 e primeiro playtest)

**6 times × 5 pros → ~40 heróis → ~48 itens.** A ordem de escolha importa: primeiro os pros, depois os heróis que cobrem os pools assinatura deles, por último os itens.

| Camada | Qtde | Composição |
|---|---|---|
| Times | 6 | 3 históricos (ex.: Na'Vi TI1, Liquid TI7, OG TI8) + 3 atuais (line-ups a confirmar na importação) |
| Pros | 30 | 5 por time, cobrindo pos 1–5, o que permite testar a sinergia de line-up completa |
| Heróis | 40 | 8 por posição; dentro de cada posição, 3 de curva late, 3 de curva early e 2 de push alto; atributos principais distribuídos |
| Itens | 48 | 12 STR, 12 AGI, 12 INT, 12 universais/defensivos/push; ~10 com passiva; durabilidade 3 (comuns) a 5 (raros) |

Heróis-semente sugeridos (8 por posição):
- **Pos 1**: Anti-Mage, Spectre, Medusa, Phantom Assassin, Juggernaut, Faceless Void, Luna, Drow Ranger
- **Pos 2**: Invoker, Puck, Storm Spirit, Shadow Fiend, Queen of Pain, Templar Assassin, Ember Spirit, Tinker
- **Pos 3**: Axe, Mars, Tidehunter, Centaur Warrunner, Underlord, Dark Seer, Nature's Prophet, Timbersaw
- **Pos 4**: Earthshaker, Tusk, Earth Spirit, Rubick, Pudge, Mirana, Clockwerk, Shadow Shaman
- **Pos 5**: Crystal Maiden, Lion, Witch Doctor, Dazzle, Lich, Warlock, Ancient Apparition, Jakiro

Ajuste final: trocar heróis para que **≥ 80% dos pools assinatura** dos 30 pros caiam dentro dos 40 heróis.

Por que esse tamanho:
- 8 heróis por posição: o suficiente para surgirem meta e counters, e pouco o bastante para balancear à mão
- 48 itens / 6 slots = 8 builds completas distintas por atributo, com escassez real, porque a durabilidade obriga a revezar
- 6 times: dá para testar a carta de time com e sem line-up completa
- Total: **124 cartas** (~10% do catálogo-alvo do CS86, de 1.200)

**Coleção dos playtesters**: começar com 3 baús iniciais (~25 cartas), que garantem 1 pro por posição, 5 heróis aptos e 8 itens. O objetivo é que todos consigam montar um time válido logo no primeiro dia e sintam falta de itens já na 3ª partida, para testar se a queima e a durabilidade estão no ponto.

**Métricas do M0 com esse pool**: win rate por tática, por time e por herói (nenhum acima de 60% no espelho aleatório); taxa de vitória antecipada por push (alvo: 20–35%); quantas partidas até o primeiro item zerar (alvo: 3–5).

## 9. Riscos e recomendações

> **Decisão do dono em 2026-11-30:** a propriedade intelectual (nomes reais de heróis, itens e pros) fica como está e será resolvida depois. Os Marizetes vêm de **doações** (apoio ao Marizverso). As compras com Marizetes não ficam restritas aos Marizetes de teste.


1. **Propriedade intelectual (D3)**: heróis e itens são da Valve, e os pros são pessoas reais. Mitigações recomendadas:
   - arte 100% própria, sem ícones, retratos ou assets do Dota 2 e sem logos de times
   - aviso de fan game não afiliado
   - pros com tratamento artístico (como no CS86), sem fotos
   - **antes de cobrar marizetes (M4)**: rever se a monetização com nomes reais é aceitável. Modelar os dados com `display_name` separado do id interno permite renomear tudo depois sem migração.
2. **Trunfo raso demais**: se a melhor build for sempre óbvia, o jogo cansa. Contrapesos: táticas, durabilidade (que força rotação), teto por categoria e passivas simples de item.
3. **Durabilidade punitiva**: se queimar cartas parecer obrigação, aumentar a durabilidade base ou não consumir durabilidade em partidas casuais.
4. **Escopo**: herdar as quatro frentes do CS86 de uma vez é o maior risco de prazo, por isso a ordem M0 → M4.
5. **Ruído da transcrição**: alguns trechos do áudio (Whisper `small`) são ambíguos. Os pontos que interpretei estão em §10.

## 10. Questões em aberto

> **Respondidas em 2026-11-30:** Q2: beta com pool de testes ampliado (~60 heróis, ~60 itens completos + 16 iniciais, ~60 pros em 12 times, 12 cartas de time), crescendo por temporada. Q3: um herói por time; os dois times podem usar o mesmo herói. Q8: só o desenho do CS86; código próprio, com o motor offline como biblioteca do Django. Ambiente do M1: Docker Compose local (Django + PostgreSQL + React/Vite), autorizado a baixar imagens e pacotes dentro dos containers.


- ~~Q1~~: resolvida em D13 (toda partida gasta).
- ~~Q4~~: resolvida em D14 (carta de time existe).
- Q2: Quantos heróis o catálogo completo terá (todos os ~126 ou um recorte)? E quantos pros?
- Q3: Um mesmo herói pode aparecer duas vezes no mesmo time? E nos dois lados de uma partida?
- Q5: Passivas de item: quantas e quais no MVP? Sugestão: no máximo 1 passiva em ~20% dos itens.
- Q6: Nome da assinatura: "DOTA86+"?
- Q7: Interpretei "durabilidade" como **usos por partida** (3/3 → 2/3), não como resistência dentro da partida. Confirmar.
- Q8: Reaproveitar código do CS86 (copiar padrões) ou só o desenho? O CS86 já tem repositório para consultar?

## 11. Próximo passo proposto

Aprovado este draft, criar `.atena/specs/SPEC-DOTA86-001/` (requisitos + plano da etapa M0) e implementar o **motor offline M0** com testes e relatório de balanceamento em `.atena/evidence/`. Nada de site, VPS, dependências, commits ou publicação sem aprovação explícita (ver `add.yaml`).
