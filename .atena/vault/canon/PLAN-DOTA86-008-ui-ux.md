---
id: PLAN-DOTA86-008
title: Plano de UI/UX do site do Dota86
status: APROVADO r1 (2026-11-30, dono: "aprovado por plano"; Q1–Q7 conforme as recomendações)
date: 2026-11-30
depends: VISUAL-DOTA86-001 (bíblia visual, rascunho junto deste)
related: PLAN-DOTA86-001 §5.4 e §9, PLAN-DOTA86-002 §5, PLAN-DOTA86-003 §M1, SPEC-DOTA86-006, SPEC-DOTA86-007 (PT5)
---

# Plano de UI/UX do site do Dota86

> **Decisões do dono (2026-11-30, "aprovado por plano"):** Q1 (a) identidade "pedra e brasa"; Q2 (a) Você ×
> Adversário, sem facções; Q3 (a) Cinzel + Barlow locais; Q4 (a) arte procedural (**complementada em 2026-11-30 pelo PLAN-DOTA86-009**: imagens oficiais de herói e item atrás da chave `DOTA86_ART`); Q5 (a) DOTA86+; Q6 ordem das
> fases 0 → 7 com `POST /api/decks/preview` e eventos estruturados do replay; Q7 Playwright só para
> desenvolvimento. Execução em `SPEC-DOTA86-009`.

## 0. Resumo

O site já cobre todo o fluxo do M1, mas parece um **painel administrativo**, não um jogo de cartas de Dota.
Os três problemas maiores:

1. **Sem identidade.** É o grafite e laranja do CS86 com fonte do sistema. Nada lembra Dota (lanes, torres,
   atributos, fases, ouro), e as cartas são só caixas de texto.
2. **As telas que decidem o playtest são as mais fracas.** A meta do M1.4 é montar o deck e vencer o 1º circuito
   em menos de 15 minutos. Hoje o deck se monta com cerca de 40 `<select>` nativos, e a previsão de build só
   aparece **depois de salvar**. O replay é um log de texto do motor, não o "placar de trunfo" do PLAN-001 §5.4.
3. **Faltam o básico de produto.** Confirmação com `window.confirm`, códigos de erro crus na tela, nada de
   foco visível nem teclado nas cartas, carregamento que pisca "nenhuma carta", aviso de fan game ausente
   (recomendado no PLAN-001 §9) e textos desatualizados ("5 cartas por baú": o motor dá 7).

A proposta: (a) aprovar a **bíblia visual** (`VISUAL-DOTA86-001`) como referência padrão; (b) implementar em
7 fases, começando por correções rápidas e pela fundação (tokens, ícones, componentes, moldura de carta) e
seguindo pela ordem de impacto no playtest: **Decks → Jogar/Replay → Coleção → Lojas → resto**.

> Limitação desta análise: foi feita lendo o código (`web/src`), sem ver o site num navegador. O HANDOFF já
> registra que a aparência nunca foi conferida. A fase 0 corrige isso com capturas como evidência.

## 1. Diagnóstico geral (todas as páginas)

| # | Problema | Onde | Gravidade |
|---|---|---|---|
| G1 | Identidade visual genérica, herdada do CS86; fonte do sistema; nenhum ícone | `styles.css` | Alta |
| G2 | O laranja de ação (`--accent #ff7a1a`) é quase igual ao da Lendária (`#ff9f1a`): seleção, botão primário e raridade máxima se confundem | `styles.css` | Alta |
| G3 | Navegação plana com 8 itens; "Loja de colecionáveis" × "Loja de combate" não diz o que cada uma faz; "Jogar PvE" é página e também botão "Jogar" no topo | `main.jsx` | Média |
| G4 | Topo com 6 elementos sem ícones nem quebra de linha; o contador "recompensa cheia 3/10 · VIP: 15" é críptico; botão "Seja VIP" fixo em todas as telas | `main.jsx` | Média |
| G5 | Ações destrutivas com `window.confirm` (desmontar, reparar tudo) | Coleção, Início | Média |
| G6 | Erros mostram `e.message` da API (códigos como `not_enough_fragments`) | todas | Média |
| G7 | Carregamento sem esqueleto: a Coleção mostra "Nenhuma carta com esse filtro" antes de carregar | Coleção, Lojas, Decks | Média |
| G8 | Acessibilidade: carta é `div role="button"` sem `tabIndex` nem tecla; sem `:focus-visible`; estado só por cor (vitória/derrota, raridade, barra baixa); toast sem `aria-live`; animações ignoram `prefers-reduced-motion` | `Card.jsx`, `styles.css` | Alta |
| G9 | Celular: a barra lateral vira faixa rolável sem marca; o topo não quebra e transborda; tabelas sem rolagem própria | `styles.css` | Alta (PT5) |
| G10 | Sem aviso de fan game não afiliado em lugar nenhum (PLAN-001 §9) | login, rodapé | Alta (risco) |
| G11 | Nome do produto inconsistente: "VIP" na interface, "DOTA86+" na SPEC-006 e no PLAN-001 | topo, VIP | Baixa |
| G12 | Limites gratuitos copiados à mão no front (`free = {...}` em `Marizetes.jsx`), podem divergir de `economy.DAILY_LIMITS` | `Marizetes.jsx` | Baixa (engenharia) |
| G13 | Pedidos em série (N+1): pré-visualização de cada deck chamada uma a uma no Início e no PvE | `Dashboard.jsx`, `Pve.jsx` | Baixa |

## 2. Análise por página

### 2.1 Entrada (Login)
- **Hoje:** caixa de 360 px com a marca em texto e o botão. Sem arte, sem frase do que é o jogo, sem aviso de fan game.
- **Recomendo:** tela de entrada com fundo ilustrado (arte própria, ou padrão de pedra/mapa abstrato da bíblia),
  marca em Cinzel, uma frase ("Monte seu time de 5, vença as três fases, derrube o trono"), o botão da conta
  Marizverso como ação única e o aviso de fan game no rodapé. Mensagens de erro já estão traduzidas: manter.

### 2.2 Início (Dashboard)
- **Hoje:** três painéis iguais (Carteira, Hoje, Últimas partidas) e uma tabela de decks. O painel "Hoje" é um
  muro de oito contadores em prosa; a explicação das moedas ocupa espaço fixo.
- **Falta:** a ação principal do jogo. O jogador abre o site e não vê "o que fazer agora".
- **Recomendo:**
  1. Faixa de destaque **"Próximo desafio"**: etapa atual do circuito, time e heróis do bot, seu poder × o dele
     e o botão **Desafiar** (leva ao PvE com etapa e deck já escolhidos).
  2. **Tarefas do dia** como lista marcável com anéis de progresso: baú grátis, Forja, treino, partidas com
     recompensa cheia. Cada item com atalho.
  3. Moedas só no topo (com ícone e dica ao passar o mouse); tirar o parágrafo explicativo.
  4. Últimas partidas como pequenas fichas com ícone de vitória/derrota, fase e atalho para o replay.
  5. Decks como cartões (nome, poder, tática, estado de reparo) em vez de tabela.

### 2.3 Coleção
- **Hoje:** cada cópia é uma carta separada (com centenas de cartas, a grade explode); filtros por `<select>`;
  o filtro de raridade mostra `common`, `rare`… em inglês (bug: usa a chave, não `RARITY_LABEL`); clicar numa
  carta a seleciona para **desmontar** sem aviso de que esse é o modo; não há ordenação, detalhe da carta, nem
  progresso do álbum.
- **Recomendo:**
  1. **Álbum**: empilhar por carta + raridade (o `Card` já aceita `count`), mostrar cartas não descobertas como
     silhueta e o progresso "87/208 descobertas" por tipo. É o laço central de um colecionável.
  2. Abas por tipo (Heróis, Pros, Itens, Times) com contagem; filtros em chips (raridade, atributo, posição,
     "no deck", "desgastada"); busca; ordenação (raridade, nome, poder).
  3. **Detalhe da carta** (painel lateral): arte, números early/mid/late, atributo, posições, assinaturas do
     pro, potencial e requisito, durabilidade, cópias que você tem, e ações (fundir, reparar, forjar, treinar).
  4. **Modo desmontar explícito** (botão "Desmontar cartas" → barra de seleção fixa com total de Fragmentos e
     confirmação em modal). Cartas em deck ou forjadas aparecem esmaecidas com o motivo.

### 2.4 Loja de colecionáveis
- **Hoje:** dois painéis (Baús e Carta avulsa). Texto diz "5 cartas por baú" (o motor dá **7**). A abertura é
  um giro simples; a carta avulsa usa dois `<select>`, um deles com até 136 opções.
- **Recomendo:**
  1. Corrigir o texto (ler `CHEST_CARDS` e as chances da API, não fixar no front).
  2. **Abertura de baú como momento**: baú fechado → clique → 7 cartas viradas → revelação uma a uma, com brilho
     da raridade (Lendária com efeito próprio), selo **NOVA** na primeira cópia (liga com a Forja: "item
     descoberto") e resumo no fim ("2 novas, 1 Rara, +1 item forjável"). Pular sempre disponível.
  3. Carta avulsa com **seletor de carta** (busca, filtro, miniatura, "você tem 2"), não `<select>`.
  4. Renomear a seção para **Loja** (Pontos) e deixar claro "custa Pontos".

### 2.5 Loja de combate
- **Hoje:** quatro mecânicas diferentes empilhadas numa página longa (Forja, Fusão, Reparo/Queima, Treino). O
  reparo põe botão + `<select>` + botão dentro da carta. O treino tem botões "10 / 50 / 100" sem unidade e sem
  prévia do resultado.
- **Recomendo:**
  1. Renomear para **Oficina** (Fragmentos) e separar em **abas**: Forja · Fusão · Reparo · Treino, cada uma com
     contador do dia no rótulo.
  2. Fusão: mostrar "2 × Comum → 1 Rara" com as duas cartas e o resultado lado a lado.
  3. Reparo: lista de itens desgastados com barra; ação "Reparar (12 Fragmentos)" ou "Queimar outra carta"
     abrindo o seletor de carta, com prévia da durabilidade final.
  4. Treino: "Gastar 10 / 50 / 100 Fragmentos" com prévia "+300 XP → nível 7 (teto 15)".

### 2.6 Decks (prioridade máxima)
- **Hoje:** para cada uma das 5 posições, um `<select>` de pro, um de herói e até 12 `<select>` de itens, com
  rótulos longos ("Butterfly (Rara · 85%) · dur 3"). A previsão de loja e o poder efetivo só aparecem **depois
  de salvar**; trocar de deck descarta edições sem avisar; a tática não tem explicação.
- **Por que importa:** é o gargalo da meta do playtest (PT1, < 15 min) e o PLAN-002 §5 pede que a tela mostre a
  previsão de build enquanto o jogador monta.
- **Recomendo:**
  1. **Escalação em 5 lanes** (Pos 1 a Pos 5 lado a lado, ou empilhadas no celular): cada lane mostra a carta do
     pro, a do herói e a **linha do tempo de build** com os marcos das três lojas (inicial 600 · fim do early ·
     late) e onde cada item chega ou "não chega".
  2. **Seletor de carta** em gaveta (mesmo componente da Loja e da Oficina): já filtrado para a posição,
     ordenado por sinal (assinatura do pro primeiro, herói apto, potencial 100%), com o motivo de cada
     sugestão.
  3. Reordenar itens arrastando (manter ↑ ↓ para teclado).
  4. **Prévia ao vivo** sem salvar: precisa de um endpoint novo `POST /api/decks/preview` que recebe o rascunho
     (mudança pequena na API; o motor já calcula).
  5. Cabeçalho do deck com poder efetivo, tática (com uma linha do que ela faz) e carta de time; aviso de
     "alterações não salvas" ao trocar de deck ou sair.
  6. "Preencher com a coleção" vira o estado vazio do primeiro deck ("Montar meu primeiro time em 1 clique").

### 2.7 Jogar PvE (circuito)
- **Hoje:** a escada de 4 × 5 etapas é uma boa ideia; o resto é prosa (a etapa atual numa frase longa, as
  recompensas num parágrafo). "(+12 seu)" é confuso.
- **Recomendo:**
  1. **Trilha do circuito** como caminho rumo ao trono: 4 trechos (Amador → … → final), etapas como marcos com
     estado (vencida, próxima, bloqueada) e a recompensa de 1ª vitória visível em cada marco.
  2. **Painel de confronto** fixo: seu deck × bot da etapa (time, 5 heróis, tática, poder) com uma barra de
     comparação, e o botão **Desafiar**. Trocar "(+12 seu)" por "Você: 312 · Bot: 300".
  3. O resultado abre como **tela de fim de partida** (vitória/derrota grande, recompensas como fichas, baús do
     circuito com a mesma revelação da Loja, botões "Próxima etapa" e "Ver replay").

### 2.8 Replay (componente usado no PvE e em Partidas)
- **Hoje:** lista de linhas de log do motor (`[MID] … barra +23.4 → A empurra`) a 140 ms por linha, com a barra
  de push em cima. Funciona como depuração, não como espetáculo. O PLAN-001 §5.4 pede outra coisa.
- **Recomendo (o "placar de trunfo"):**
  1. Três rounds (Early, Mid, Late). Em cada um, as **5 lanes** como pares de cartas (seu herói × herói
     inimigo) com o número grande de cada lado e o vencedor destacado.
  2. A **barra de push como mapa**: sua base à esquerda, torres T1/T2/T3, faixa de high ground a partir de ±50 e o
     trono no fim; o marcador anda a cada duelo.
  3. Lojas como marcos curtos entre fases ("Pos 1 comprou Battle Fury").
  4. Controles 1× / 2× / pular; o log de texto vira aba "Detalhes".
  5. Exige que a API devolva os eventos estruturados (fase, lane, valores, barra) além das linhas de texto.

### 2.9 Partidas
- **Hoje:** tabela com data longa, "trono/barra" e "+P · +F"; o replay abre abaixo da tabela (exige rolar).
- **Recomendo:** lista de fichas (resultado com ícone, adversário, fase em que acabou, recompensas com ícones,
  "há 2 h"); replay em rota própria (`#/partidas/123`) com voltar; filtro vitória/derrota. Trocar "barra" por
  "por pontos" ou "no tempo".

### 2.10 VIP e Marizetes
- **Hoje:** o texto é honesto e bom ("o VIP compra ritmo"). A tabela de comparação funciona. O estado da compra
  é texto ("pago, entregando").
- **Recomendo:**
  1. Um nome só para o produto (ver Q5) e um selo consistente no topo.
  2. Comparação em dois cartões (Gratuito × DOTA86+) com os números da API, sem cópia fixa no front (G12).
  3. Compra em **etapas visíveis**: Orçamento (com contagem regressiva até expirar) → Confirmar → Entregando
     → Ativo.
  4. Tirar o botão "Seja VIP" fixo do topo; deixar o convite em momentos naturais (fim de partida, limite
     atingido). Assim o tom continua coerente com o princípio do PLAN-007.

## 3. Plano em fases

| Fase | Conteúdo | Saída | Depende de |
|---|---|---|---|
| **0. Ver e corrigir o óbvio** | Capturas do site atual em computador e celular (evidência `UI-r0`); corrigir: "5 cartas" → valor da API, rótulo de raridade no filtro, códigos de erro → mensagens, `:focus-visible`, `aria-live` no toast, carta acessível por teclado, esqueleto de carregamento, aviso de fan game | Commit pequeno + evidência | — |
| **1. Fundação da bíblia** | Tokens CSS da bíblia em `styles.css`; fontes locais; conjunto de ícones SVG próprios; componentes base (Botão, Moeda, Contador do dia, Tag, Painel, Abas, Modal de confirmação, Toast, Estado vazio, Esqueleto, Seletor de carta); **moldura de carta** nova; navegação agrupada e topo novo | Página `#/biblia` interna mostrando todos os componentes (guia vivo) | Q1–Q4 |
| **2. Decks** | Escalação em 5 lanes, seletor de carta, linha do tempo de build, prévia ao vivo, aviso de alterações | Endpoint `POST /api/decks/preview` + testes | Fase 1 |
| **3. Jogar** | Trilha do circuito, painel de confronto, tela de fim de partida, replay "placar de trunfo" | Eventos estruturados no log da partida + testes | Fase 1 |
| **4. Coleção** | Álbum empilhado com descobertas, abas e filtros, detalhe da carta, modo desmontar | Endpoint de álbum (descobertas por carta), se o atual não bastar | Fase 1 |
| **5. Lojas** | Loja com abertura de baú encenada; Oficina em abas | — | Fases 1 e 4 |
| **6. Início, Partidas, DOTA86+** | Próximo desafio, tarefas do dia, fichas de partidas, compra em etapas | — | Fases 3 e 5 |
| **7. Passe de celular e acessibilidade** | Revisão em 360 px e 768 px, teclado de ponta a ponta, contraste conferido | Evidência `UI-r1` (fecha o PT5 da SPEC-007) | todas |

Critérios de aceite propostos (por fase, conferidos com capturas):
- **U1** Toda ação tem foco visível e funciona por teclado.
- **U2** Nenhum estado é passado só por cor (ícone ou texto junto).
- **U3** Texto com contraste ≥ 4,5:1 (≥ 3:1 para títulos grandes e ícones).
- **U4** Nenhum código de erro cru na tela.
- **U5** Sem quebra de layout em 360 px, 768 px e 1440 px.
- **U6** Jogador novo monta o primeiro deck em ≤ 2 min sem ajuda (mede no PT1 da SPEC-007).
- **U7** Animações respeitam `prefers-reduced-motion` e podem ser puladas.

## 4. Questões para o dono

- **Q1. Direção visual.**
  - (a) **Identidade própria "pedra e brasa"** da bíblia: fantasia sombria, pedra entalhada, ouro e atributos,
    mantendo a estrutura de layout irmã do CS86. **(recomendado)**
  - (b) Manter o grafite e laranja do CS86 e só acrescentar elementos de Dota.
- **Q2. Os dois lados da partida.**
  - (a) Sem nomes próprios: **Você** (verde, à esquerda) × **Adversário** (vermelho, à direita). Mais claro e
    evita usar marcas da Valve. **(recomendado)**
  - (b) Criar dois nomes de facção próprios para o Dota86.
- **Q3. Fontes.**
  - (a) **Cinzel** (títulos e marca) + **Barlow / Barlow Semi Condensed** (texto e números), licença OFL,
    arquivos `.woff2` no repositório, sem pacote npm novo. **(recomendado)**
  - (b) Só fontes do sistema.
- **Q4. Arte das cartas até existir arte própria.**
  - (a) **Arte procedural**: monograma + cor do atributo + padrão por posição, gerada em SVG pelo próprio front.
    Sem risco de parecer arte da Valve; trocável depois. **(recomendado)**
  - (b) Encomendar ilustrações já agora.
  - (c) Gerar arte com IA (risco de imitar o estilo oficial; exigiria revisão caso a caso).
- **Q5. Nome do produto pago.**
  - (a) **DOTA86+** em toda a interface (como na SPEC-006 e no PLAN-001), "assinante DOTA86+" no selo.
    **(recomendado)**
  - (b) Manter "VIP".
- **Q6. Ordem e mudanças de API.** Seguir as fases 0 → 7 na ordem acima, com duas mudanças pequenas de API
  (`POST /api/decks/preview` e eventos estruturados do replay) e, se preciso, um endpoint de álbum.
  **(recomendado)**
- **Q7. Ferramenta de evidência visual.** Usar **Playwright (Python, só para desenvolvimento, fora da imagem da
  API)** para gerar as capturas `UI-r0`/`UI-r1` com login de desenvolvimento. É dependência nova, por isso
  pede aprovação. **(recomendado)** Alternativa: capturas manuais feitas pelo dono.

## 5. Fora do escopo deste plano
- Arte final das cartas (depende da Q4).
- Telas do M2 (PvP e ranking), M3 (mercado) e M4 (temporadas, passe): devem nascer já seguindo a bíblia.
- Revisão de propriedade intelectual (adiada pelo dono; a bíblia só evita agravar o risco).
