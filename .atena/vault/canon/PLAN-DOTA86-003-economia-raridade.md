# PLAN-DOTA86-003 — Duas moedas e raridade com potencial

Status: **APROVADO r1** (plano e recomendações Q1–Q9 aprovados pelo dono em 2026-11-30)
Data: 2026-11-30
Base: PLAN-DOTA86-001 r1.1 (§6 Economia) e PLAN-DOTA86-002 r3 (§3.1 Raridade só mexe na durabilidade)
Pedido:
1. Moedas separadas para a loja de colecionáveis e a loja de combate.
2. O combate dá pontos para a loja de colecionáveis.
3. Alguma mecânica em que é preciso ter determinada raridade da carta para ela render todos os seus status no combate. Quais são as raridades?

> Atenção: o item 3 **revê a decisão Q7** do PLAN-DOTA86-002 ("a raridade só mexe na durabilidade"). Este plano propõe uma forma de fazer isso **sem virar sorte de baú nem pay-to-win** (§3.4).

---

## 1. Raridades hoje (resposta direta)

| Carta | Tem raridade? | Efeito hoje |
|---|---|---|
| Item (inicial ou completo) | Sim: **Comum, Rara, Épica** | Só durabilidade máxima: 3 / 4 / 5 |
| Pro | Não | — |
| Herói | Não | — |
| Time | Não | — |

## 2. Recomendação: escada de raridade única para todas as cartas

| Raridade | Durabilidade (itens) | Como se obtém |
|---|---|---|
| **Comum** | 3 | Baús, recompensas |
| **Rara** | 4 | Baús (menos frequente) ou **fusão** de 2 comuns iguais |
| **Épica** | 5 | Baús (raro) ou fusão de 2 raras iguais |
| **Lendária** | 6 | Só por fusão de 2 épicas iguais (ou eventos) |

- Vale para **pro, herói, item e time**.
- **Edição** (atual, histórica, comemorativa) continua sendo outra coisa: diz *qual* carta é (ex.: "Dendi TI1"), não quão forte ela é. Pode ter arte e moldura próprias.
- Do comum ao lendário pela fusão: 2 → 4 → **8 exemplares iguais**, mais o custo em moeda de combate (§4.3). O CS86 pede 12 exemplares para maximizar uma carta; o número exato sai do simulador de economia (§6).

## 3. Mecânica "potencial": raridade necessária para render 100%

### 3.1 Regra

Cada carta tem uma **raridade de potencial máximo** (o requisito). Se a carta possuída tem raridade igual ou maior que o requisito, rende **100%**. Cada degrau abaixo tira 15%:

| Degraus abaixo do requisito | Potencial |
|---|---|
| 0 (atingiu o requisito ou acima) | 100% |
| 1 | 85% |
| 2 | 70% |
| 3 | 55% |

Raridade **acima** do requisito **não dá poder extra**, só durabilidade (itens) e visual. Assim, a raridade alta não vira vantagem infinita.

### 3.2 O que o potencial corta, por tipo de carta

| Carta | Requisito (proposta) | O que o potencial afeta |
|---|---|---|
| **Item completo** | Pelo custo: até 2.999 → Comum · 3.000–4.499 → Rara · 4.500–5.499 → Épica · 5.500+ → Lendária | Atributos, push e passiva do item |
| **Item inicial** | Sempre Comum | Nada: todo inicial rende 100% desde o começo |
| **Herói** | Pelo perfil de complexidade/força (curadoria): a maioria Rara; alguns Épica | Curva de PW (early/mid/late) |
| **Pro** | Pela edição: atual → Rara; histórica campeã → Épica; comemorativa → Lendária | **Teto de nível** em vez de %: Comum até 5, Rara até 10, Épica até 15, Lendária até 20. São os "20 níveis em estágios" do CS86 |
| **Time** | Épica | Bônus de time (+3% a +12%) e bônus de tática assinatura |

Por que assim:
- **"Determinada raridade" é por carta**, como você pediu: um Wraith Band já rende tudo como Comum; um Butterfly precisa de Épica; um Swift Blink precisa de Lendária.
- **Combina com o farm**: o item caro, que já chega tarde por causa do ouro, também é o que exige mais coleção. O começo da coleção é jogável com itens baratos a 100%.
- **No pro, a raridade vira estágio de nível**, que é a progressão aprovada no CS86, em vez de um segundo corte percentual.

### 3.3 Exemplo

Faceless Void (requisito Rara) com Butterfly (requisito Épica):
- Void Comum + Butterfly Comum → curva 85% e Butterfly 70% dos atributos.
- Void Rara + Butterfly Rara → 100% e 85%.
- Void Rara + Butterfly Épica → 100% e 100%. **Status completo.**

### 3.4 Salvaguardas contra sorte e pay-to-win
1. **Toda raridade se alcança jogando**, por fusão de duplicatas e moeda de combate. Baú só acelera.
2. **Nenhuma moeda de jogo se compra com dinheiro** (§4.4). A assinatura não dá raridade nem moeda de combate.
3. **Matchmaking por "poder efetivo"** (com o potencial aplicado), não por raridade: o teto por categoria do M2 compara decks com força parecida.
4. **PvE com escada de dificuldade** que começa jogável com tudo Comum.
5. Métricas no simulador de economia (§6): dias até o primeiro deck a 100% para quem não paga.

## 4. Duas moedas

### 4.1 Proposta

| Moeda (nome provisório) | Loja | Como ganha | Em que gasta |
|---|---|---|---|
| **Pontos** (loja de colecionáveis) | Baús, cartas avulsas, mercado, cosméticos de coleção | **Combate** (vitória e derrota; derrota rende menos), missões, conquistas de coleção, venda no mercado | Baús, ofertas e lances no mercado (taxa de 5%), cosméticos de coleção |
| **Fragmentos** (loja de combate) | Preparação para o combate | **Desmontar cartas** (duplicatas e cartas que não usa), bônus de desempenho em partida (vitória por trono, MVP), conquistas de combate | **Fusão** de raridade, **reparo** de durabilidade, treino de XP do pro, entradas de desafios PvE e torneios |
| **Marizetes** (dinheiro real, já existe) | Assinatura e cosméticos premium | Compra | Assinatura, passe premium, cosméticos. **Nunca** Pontos ou Fragmentos |

### 4.2 O ciclo
```
COMBATE ──Pontos──▶ LOJA DE COLECIONÁVEIS ──baús──▶ CARTAS
   ▲                                                  │
   │                                      duplicatas/sobras
   │                                                  ▼
   └──fusão, reparo, treino── LOJA DE COMBATE ◀──Fragmentos── DESMONTAR
```
- Jogar alimenta a coleção (o que você pediu). A coleção alimenta o combate pelas sobras.
- Cada moeda tem um papel: Pontos dizem "o que eu tenho", Fragmentos dizem "quanto a minha carta rende".
- Corresponde aos três recursos do CS86: pontos, materiais de evolução e moeda cosmética.

### 4.3 Usos das duplicatas (ficam três, com papéis distintos)
| Ação | Entrega | Quando usar |
|---|---|---|
| **Queimar** (já aprovado) | Durabilidade para um item | Item quebrando |
| **Fundir** | Sobe a raridade (2 iguais + Fragmentos) | Para atingir o potencial |
| **Desmontar** | Fragmentos | Carta que você não vai usar |

Recomendo deixar o **reparo por Fragmentos** como alternativa à queima, a um custo um pouco pior, para quem não tem carta sobrando.

### 4.4 Regras de economia recomendadas
- **Recompensa de combate com limite diário** (o CS86 já prevê): partidas ilimitadas, mas Pontos cheios só nas N primeiras do dia; depois, retorno decrescente.
- **Derrota rende ~1/3** da vitória (CS86).
- **Mercado só em Pontos.** Fragmentos não são negociáveis (evita farm de conta).
- **Patrocínios** (CS86) pagam em Pontos.
- **Assinatura:** mais aberturas diárias de baú (aprovado no plano 001), sem desconto em fusão nem Fragmentos.
- **Exceção aprovada em 2026-12-02 (PLAN-DOTA86-024, Q20): Melhorias de conveniência.** Marizetes **continuam sem comprar** Pontos, Fragmentos, cartas, raridade ou poder de combate; passam a poder **antecipar Melhorias** (atalhos, ações de 1 clique, ações em lote, painel, capacidade), sempre **sem ganho de moeda, XP, raridade ou poder**, **conquistáveis jogando**, presas à conta e **não negociáveis**.

## 5. Impacto no que já existe

| Item | Mudança |
|---|---|
| Q7 do PLAN-002 ("raridade só mexe na durabilidade") | Passa a ser: **raridade define durabilidade e potencial**; acima do requisito, só durabilidade |
| Escala de raridade | Ganha **Lendária** (durabilidade 6) e passa a valer para pro, herói e time |
| Queima | Sem mudança (doa a durabilidade restante) |
| Pro: nível 1–20 | Ganha **teto de nível por raridade** |
| Mercado (CS86: pro negociado volta ao nível 1) | Mantém; a raridade vai junto |
| Motor M0 | Recebe o potencial: % na curva do herói, nos atributos/push/passiva do item e no bônus do time; teto de nível no pro |
| Critérios de balanceamento | Os atuais passam a rodar com "tudo a 100%" (deck pronto) **e** com "coleção inicial" (tudo Comum) |

## 6. Etapas recomendadas

| Etapa | Entrega |
|---|---|
| **M0.4 Motor** | Raridade nas cartas de pro, herói e time; requisito por carta nos dados; potencial no cálculo de PW; teto de nível; testes; nova evidência |
| **M0.5 Simulador de economia** | Simula jogadores ao longo de dias (partidas, recompensas, baús, fusão, desmontar, reparo). Mede: dias até o 1º deck a 100% (gratuito vs assinante), inflação de Pontos, saldo de Fragmentos, quantas cartas quebram por semana. **Calibra** preço de baú, custo de fusão, limites diários |
| **M1** | Lojas, carteira das duas moedas, fusão, desmontar e reparo na interface; o deck mostra o potencial de cada carta ("Butterfly 70%: precisa de Épica") ao lado da previsão de build |

Critérios novos sugeridos para o M0.4/M0.5:

| ID | Métrica | Alvo inicial |
|---|---|---|
| E1 | Deck tudo Comum contra deck a 100% (mesmas cartas) | Vence 15–30% (dá para jogar, mas a progressão importa) |
| E2 | Dias até o 1º deck a 100%, jogador gratuito ativo | 30–60 dias (uma temporada tem 90) |
| E3 | Mesmo número para assinante | No máximo 20% mais rápido |
| E4 | Pontos em circulação por jogador ao fim de 90 dias | Estável (sem inflação) |

## 7. Decisões (aprovadas em 2026-11-30 conforme as recomendações)

Q1 sim · Q2 quatro raridades com Lendária · Q3 requisito por carta · Q4 corte de 15% por degrau · Q5 teto de nível do pro por raridade · Q6 Fragmentos de desmontar + desempenho · Q7 loja de combate: fusão, reparo, treino, entradas · Q8 nomes provisórios Pontos e Fragmentos · Q9 simulador de economia antes do M1.

Esclarecimento de implementação (Q5 + Q3): o teto de nível do pro é medido **em degraus abaixo do requisito** da carta: no requisito ou acima → 20; 1 abaixo → 15; 2 abaixo → 10; 3 abaixo → 5. Assim um pro histórico (requisito Épica) chega ao nível 20 como Épica.

Perguntas originais:

- **Q1**: Aprovar a revisão da Q7 (raridade passa a afetar potencial, mas nunca acima de 100%)?
- **Q2**: Escada com 4 raridades (Comum, Rara, Épica, **Lendária**) para todas as cartas?
- **Q3**: Requisito **por carta** (itens pelo custo, pros pela edição, heróis por curadoria, time Épica) ou um requisito único para todas?
- **Q4**: Corte de 15% por degrau abaixo do requisito (100 / 85 / 70 / 55%)?
- **Q5**: Pro com **teto de nível por raridade** (5/10/15/20) em vez de %?
- **Q6**: Moeda de combate vem de **desmontar cartas** + bônus de desempenho (recomendado), ou também de toda partida?
- **Q7**: O que a loja de combate vende: fusão, reparo, treino de XP, entradas de PvE/torneio. Algo a tirar ou acrescentar?
- **Q8**: Nomes das moedas ("Pontos" e "Fragmentos" são provisórios).
- **Q9**: Fazer o simulador de economia (M0.5) antes do M1?

## 8. Adendo: XP do pro (aprovado em 2026-11-30)

- Cada pro do deck ganha **30 XP por vitória e 10 por derrota**, com a mesma redução após o limite diário de partidas.
- Subir do nível n para n+1 custa **50 × n XP** (1→20: 9.500 XP; ~47 dias para um jogador ativo, alinhado aos ~45 dias da raridade).
- O XP é **permanente**; o teto de nível por raridade só limita o nível usado no combate.
- **Treino** na loja de combate: 1 Fragmento = 5 XP, até 500 XP por pro por dia.
- `.atena/generated/` fica fora do git (artefatos derivados; regenerar a partir das specs).

> **Revisto por PLAN-DOTA86-017 (2026-12-01):** a durabilidade máxima do item deixa de ser fixa por raridade e passa a ser sorteada por carta numa faixa (Comum 2–4, Rara 3–5, Épica 4–6, Lendária 5–7; média igual à de antes). Forja e tutorial ficam no meio da faixa; fusão tem piso.
