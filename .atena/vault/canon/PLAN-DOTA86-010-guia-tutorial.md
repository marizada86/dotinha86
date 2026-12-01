---
id: PLAN-DOTA86-010
title: Guia do jogador e modo tutorial por tarefa
status: APROVADO r2 (2026-12-01: capítulos refeitos pela D7 do COORD-DOTA86-001 e pelo início sem cartas do PLAN-DOTA86-012; r1 em 2026-11-30, Q1–Q8 = (a))
date: 2026-12-01
depends: PLAN-DOTA86-008 (UI/UX, fases 0–6 feitas), VISUAL-DOTA86-001 (bíblia visual)
related: SPEC-DOTA86-007 (playtest M1.4, meta PT1 < 15 min), SPEC-DOTA86-005 (Amador = tutorial do motor), PLAN-DOTA86-007 (tom do DOTA86+)
---

# Guia do jogador e modo tutorial por tarefa

> **Decisões do dono (2026-11-30, "recomendações aprovadas"):** Q1 (a) página `#/guia` + cartão no Início;
> Q2 (a) convite no 1º acesso, nada forçado; Q3 (a) conclusão derivada no servidor + `Player.guide`; Q4 (a) sem
> moeda; Q5 (a) implementação própria; Q6 (a) guia ligado no playtest e SPEC-007 atualizada; Q7 (a) capítulos 1 e 2;
> Q8 (a) guia antes do M2.2. Execução em `SPEC-DOTA86-011`.

## 0. Resumo

Hoje o jogo tem um **tutorial de regras** (o Circuito Amador, sem desgaste e vencível com os baús iniciais), mas
não tem **tutorial de interface**: nada diz ao jogador novo *o que fazer* nem *onde clicar*. O Início já mostra
"Próximo desafio" e "Tarefas do dia", mas são atalhos, não ensinam.

A proposta tem duas peças:

1. **Guia**: uma lista de **tarefas** organizadas em capítulos ("Monte seu primeiro time", "Vença a 1ª etapa",
   "Forje um item"…). Cada tarefa mostra o que pedir, por que importa e se já foi feita. A conclusão é
   **detectada pelo estado real do jogo** (deck salvo, etapa vencida, forja do dia…), não marcada à mão.
2. **Modo tutorial**: ao clicar numa tarefa, o jogo leva à página certa e roda um passo a passo **sobre a
   interface real**: escurece a tela, abre um **holofote** no elemento que importa (evidência visual) e mostra um
   **balão** com a explicação, a seta e o passo ("2/5"). O passo avança quando o jogador **faz a ação** (clica no
   botão destacado) ou aperta "Próximo". Sair é sempre possível.

Princípio: **ensinar fazendo, na tela de verdade**. Nada de vídeo ou print estático, que envelhecem a cada
mudança de UI; o tutorial aponta para os mesmos componentes que o jogador usa.

## 1. O que o jogador vê

### 1.1 Guia

- **Página `#/guia`** no grupo "Jogar" do menu, com selo de progresso ("4/12").
- **Cartão "Próximo passo do guia"** no Início, acima do "Próximo desafio", enquanto o capítulo 1 não terminar:
  título da tarefa, uma linha do porquê e dois botões: **Mostrar como** (abre o tutorial) e **Ir sozinho**
  (só navega). Some quando o capítulo 1 fecha; o guia continua no menu.
- Cada tarefa tem estado com ícone + texto (U2): **Feita** · **Agora** · **Disponível** · **Bloqueada**
  ("depois de: Montar o primeiro time"), e um botão **Mostrar como** que funciona mesmo depois de feita
  (rever é permitido).

### 1.2 Modo tutorial

```
┌──────────────────────────────────────────────────────────────┐
│ ░░░░░░░░░░░░░░░░░░ tela escurecida ░░░░░░░░░░░░░░░░░░░░░░░░ │
│ ░░░░░░░░┌──────────────────────────┐░░░░░░░░░░░░░░░░░░░░░░░ │
│ ░░░░░░░░│ [Preencher com a coleção]│ ← holofote (recorte,   │
│ ░░░░░░░░└──────────────────────────┘   borda --ouro pulsando)│
│ ░░░░░░░░░░░░░░▲░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░ │
│ ░░░░░░░╔══════╧═════════════════════════════════╗░░░░░░░░░░ │
│ ░░░░░░░║ Montar o primeiro time · 2/5           ║░░░░░░░░░░ │
│ ░░░░░░░║ O jogo escolhe os 5 pros, heróis e      ║░░░░░░░░░░ │
│ ░░░░░░░║ itens que melhor combinam com as suas   ║░░░░░░░░░░ │
│ ░░░░░░░║ cartas. Clique para preencher.          ║░░░░░░░░░░ │
│ ░░░░░░░║ [figura opcional: carta S / barra]      ║░░░░░░░░░░ │
│ ░░░░░░░║ ‹ Voltar     Sair do tutorial   Próximo ›║░░░░░░░░░░ │
│ ░░░░░░░╚════════════════════════════════════════╝░░░░░░░░░░ │
└──────────────────────────────────────────────────────────────┘
```

- **Holofote**: recorte no overlay (máscara SVG) do tamanho do alvo + 8 px, borda em `--ouro`. Só o alvo recebe
  clique; o resto fica bloqueado enquanto o passo pede uma ação específica.
- **Balão**: posicionado ao lado do alvo (em cima/embaixo/lado, o que couber); no celular vira **folha inferior**,
  como o seletor de carta. Título da tarefa, passo "n/N", texto curto (voz da bíblia §9), botões.
- **Figura** opcional no balão, para conceitos que não estão na tela naquele momento: uma carta S de exemplo, a
  barra de push com high ground, o trilho de build. Usa os **componentes reais** (`Card`, barra, trilho), não
  imagens.
- **Avanço**: cada passo declara como avança: `click` (o jogador clica no alvo; a ação acontece de verdade),
  `next` (só leitura), `route` (chegou à página X) ou `state` (o estado mudou: ex. o deck foi salvo).
- **Teclado e acessibilidade**: Esc sai, Enter/→ avança, ← volta; foco preso no balão com retorno ao alvo nos
  passos `click`; texto do balão em `aria-live="polite"`; `prefers-reduced-motion` desliga o pulso e as
  transições (U1, U2, U7).

### 1.3 Casos difíceis (decididos no plano)

| Caso | Comportamento |
|---|---|
| Alvo não existe na tela (lista vazia, layout de celular, menu fechado) | O passo tem `fallback`: abre o menu se o alvo está nele; senão mostra o balão centralizado explicando o que falta ("Você ainda não tem item forjável. Abra um baú primeiro" + botão para a tarefa que destrava) |
| Ação gasta recurso real (Forja do dia, Fragmentos) | O tutorial faz a ação de verdade, mas o balão avisa o custo antes ("Usa a Forja de hoje, grátis") |
| Ação destrutiva (desmontar, queimar) | O tutorial **para no modal de confirmação** e diz "a decisão é sua"; nunca confirma pelo jogador |
| Jogador sai no meio / recarrega a página | O tutorial fecha; a tarefa continua "Agora" e pode ser retomada do passo 1 |
| Jogador navega para outra página durante o tutorial | Sai do tutorial (sem perguntar) |
| Guarda de "alterações não salvas" dos Decks | O tutorial respeita a guarda existente (`setLeaveGuard`) |
| Partida / replay longo | Passo `state` espera o fim; o balão oferece "Pular replay" quando o passo não é sobre o replay |

## 2. Conteúdo: capítulos e tarefas (r2)

**r2 (2026-12-01).** A conta começa sem cartas, com um pacote inicial de 5 baús (PLAN-DOTA86-012). O guia segue o
**caminho do colecionável** antes do combate e ensina Forja, Fusão e o resto da economia ali (pedido do dono). A
**Missão 1 é o primeiro combate**. A ordem é recomendada, não obrigatória. O "Feita" é calculado no servidor
(`api/game/guide.py`); os ids são os mesmos de `web/src/guide/tasks.js` (conferido pelo `npm run test:guide`).

### Capítulo 1 — Caminho do colecionável

| # | Tarefa (id) | Feita quando | Passos (resumo) |
|---|---|---|---|
| 1.1 | Abrir o pacote inicial (`open-starter`) | pacote zerado e há cartas | Loja → painel do pacote → abrir o 1º baú (clique) → revelação → "abra os outros" |
| 1.2 | Conhecer suas cartas (`know-cards`) | roteiro visto até o fim | Coleção → álbum → abas → carta (figura: fases) → raridade, potencial e repetidas |
| 1.3 | Forjar um item (`forge`) | já forjou | Oficina → Forja (clique) → Forjar (clique; avisa: grátis, 1 por dia) |
| 1.4 | Fundir cartas (`fuse`) | roteiro visto até o fim ou já fundiu | Oficina → Fusão (clique) → Fundir (clique se houver par e Fragmentos; avisa o custo) → de onde vêm repetidas e Fragmentos |
| 1.5 | Desmontar, carta avulsa e baús temáticos (`economy`) | roteiro visto até o fim | Loja → baú comum → baús temáticos → carta avulsa → Desmontar (só informativo; nada é comprado) |

### Capítulo 2 — Missão 1: primeiro combate

| # | Tarefa (id) | Feita quando | Passos (resumo) |
|---|---|---|---|
| 2.1 | Montar o primeiro time (`first-deck`) | existe um deck salvo com as 5 lanes | Decks → Preencher (clique) → lanes → trilho de build → poder → Salvar (clique) |
| 2.2 | Desafiar a 1ª etapa e ler o placar (`first-battle`) | jogou uma partida PvE | Jogar PvE → confronto → Desafiar (clique) → fases → barra de push → onde a partida virou |
| 2.3 | Vencer o Circuito Amador (`amateur`) | `pve_cleared ≥ 5` | trilha → recompensas da 1ª vitória → o que vem no Regional |

### Capítulo 3 — Manter e evoluir

| # | Tarefa (id) | Feita quando | Passos (resumo) |
|---|---|---|---|
| 3.1 | Abrir o baú grátis do dia (`free-chest`) | já abriu um baú grátis | Loja → baú grátis (clique) → resumo da abertura |
| 3.2 | Reparar um item (`repair`) | já reparou ou queimou | Oficina → Reparo (clique) → durabilidade → Reparar (avisa o custo, não clica) → Queimar (para no modal) |
| 3.3 | Treinar um pro (`train`) | já treinou | Oficina → Treino (clique) → opções com custo (não clica) |
| 3.4 | Fundir na prática (`fuse-real`) | já fundiu | mesmo roteiro da 1.4 |
| 3.5 | Comprar um baú temático (`themed`) | já comprou um | Loja → baús temáticos (a compra pede confirmação; o guia não compra) |

### Capítulo 4 — Subir de circuito (o antigo Capítulo 3; fica para depois do playtest)

| # | Tarefa | Feita quando |
|---|---|---|
| 4.1 | Entender uma derrota | perdeu e abriu o replay (aba Detalhes) |
| 4.2 | Escolher a tática e a carta de time | salvou deck com carta de time |
| 4.3 | Comprar uma carta avulsa | comprou 1 avulsa |
| 4.4 | Vencer o Regional | `pve.cleared ≥ 10` |
| 4.5 | Conhecer o DOTA86+ | visitou a página (informativa, **sem** passo de compra; tom do PLAN-007) |

O convite do 1º acesso ("Primeira vez no Dota86?" · Mostrar · Agora não) abre a próxima tarefa do Capítulo 1.
O cartão "Próximo passo do guia" fica no Início enquanto os Capítulos 1 e 2 não acabam, e pode ser escondido.

## 2-r1. Conteúdo da r1 (substituído pela r2, mantido como histórico)

Alinhado com o roteiro do playtest (SPEC-007 T2–T8) e com a meta PT1 (vencer o Amador em < 15 min).

### Capítulo 1 — Primeiros passos (Amador)

| # | Tarefa | Feita quando | Passos do tutorial (resumo) |
|---|---|---|---|
| 1.1 | Conhecer suas cartas | visitou a Coleção (marca local) | menu Coleção → abas por tipo → uma carta (figura: anatomia da carta S: raridade, números early/mid/late) → detalhe L |
| 1.2 | Montar o primeiro time | existe 1 deck salvo e completo | menu Decks → **Preencher com a coleção** (click) → as 5 lanes (pro + herói) → trilho de build ("onde cada item chega") → **Salvar** (click) |
| 1.3 | Desafiar a 1ª etapa | 1 partida PvE jogada | Início: cartão Próximo desafio → painel de confronto (Você × Bot, poder) → **Desafiar** (click) |
| 1.4 | Ler o placar de trunfo | abriu um replay até o fim ou pulou após o passo 2 | as 3 fases → par de cartas por lane, maior número vence → barra de push como mapa (figura: torres e high ground) → onde termina: trono ou por pontos |
| 1.5 | Vencer o Circuito Amador | `pve.cleared ≥ 5` | trilha do circuito → recompensa da 1ª vitória em cada marco → baús de fechamento |

### Capítulo 2 — A rotina do dia

| # | Tarefa | Feita quando | Passos |
|---|---|---|---|
| 2.1 | Abrir o baú grátis | `today.free_chests_claimed ≥ 1` (ou já fez alguma vez) | menu Loja → baú grátis → revelação → selo NOVA |
| 2.2 | Forjar um item | já forjou alguma vez | Oficina → aba Forja → item descoberto → Forjar (avisa: grátis, 1/dia) |
| 2.3 | Reparar um item | já reparou alguma vez | Oficina → Reparo → barra de durabilidade → Reparar ou Queimar (para no modal) |
| 2.4 | Treinar um pro | já treinou alguma vez | Oficina → Treino → prévia de XP → Gastar |
| 2.5 | Fundir cartas repetidas | já fundiu alguma vez | Oficina → Fusão → 2 × Comum → 1 Rara |

### Capítulo 3 — Subir de circuito (r2, depois do playtest)

| # | Tarefa | Feita quando |
|---|---|---|
| 3.1 | Entender uma derrota | perdeu e abriu o replay (aba Detalhes) |
| 3.2 | Escolher a tática e a carta de time | salvou deck com carta de time |
| 3.3 | Comprar uma carta avulsa | comprou 1 avulsa |
| 3.4 | Vencer o Regional | `pve.cleared ≥ 10` |
| 3.5 | Conhecer o DOTA86+ | visitou a página (informativa, **sem** passo de compra; tom do PLAN-007) |

"Já fez alguma vez" exige saber o histórico: o `Ledger` já registra forja, reparo, treino e fusão por tipo de
movimento, então dá para derivar no servidor sem estado novo (ver §3.3).

## 3. Arquitetura

### 3.1 Front (sem dependência nova)

| Peça | Arquivo | Papel |
|---|---|---|
| Roteiros | `web/src/guide/tasks.js` | dados puros: capítulos, tarefas, `done(me, guide)`, `requires`, e `steps[]` com `{ route, target, title, text, figure?, advance, fallback?, placement? }` |
| Provedor | `web/src/guide/GuideProvider.jsx` | estado do tutorial ativo (tarefa, passo), navegação de rota, escuta de `click`/`state`, sai ao trocar de página; exposto em `ctx.guide` |
| Overlay | `web/src/guide/Coachmark.jsx` | máscara SVG com recorte, borda, balão posicionado (`getBoundingClientRect` + `ResizeObserver` + scroll até o alvo), folha inferior < 640 px |
| Página e cartão | `web/src/pages/Guide.jsx`, cartão em `Dashboard.jsx` | lista de capítulos e tarefas; "Próximo passo do guia" |
| Âncoras | atributos `data-guide="decks.autofill"` nos componentes | alvo estável, desacoplado de classes CSS; convenção `pagina.elemento` |

Implementação própria (~300–400 linhas): overlay + balão + provedor. Bibliotecas como driver.js ou
react-joyride resolvem o mesmo, mas são dependência nova (`add.yaml`), trazem estilo próprio que brigaria com a
bíblia e não sabem esperar estados do jogo (`state`).

### 3.2 Bíblia visual

Dois componentes novos na §7 da VISUAL-DOTA86-001 (mudança de canon, segue a §13) e no guia vivo `#/biblia`:

- **Holofote**: overlay `rgba(pedra-950, .72)`, recorte com chanfro de 6 px, borda 2 px `--ouro`, pulso 1,6 s
  (desligado em movimento reduzido).
- **Balão de guia**: Painel pedra-800 com chanfro e seta; título em Barlow Semi Condensed 600, passo "2/5" em
  `--ouro`, texto ≤ 2 frases (≤ 160 caracteres), figura opcional, botões Fantasma (Voltar, Sair) e Primário
  (Próximo, oculto quando o passo pede clique no alvo).

### 3.3 API e dados

- **Conclusão derivada** sempre que possível: `GET /api/guide` devolve, por tarefa, `done` calculado do estado
  (decks, `pve_cleared`, `Match`, `Ledger` por tipo, contadores do dia). Fica testável no servidor e funciona em
  qualquer aparelho.
- **Estado mínimo guardado**: `Player.guide` (JSON: tarefas vistas só por visita, "não mostrar o convite de
  novo", capítulo 1 dispensado). Migração `0008`, `POST /api/guide` com `{ seen | dismiss }`.
- Sem moeda nem recompensa no r1 (ver Q4): a economia calibrada (E2–E5) não muda.
- **Conflito de frente**: o HANDOFF reserva a API para o M2.2 (PvP). O guia toca `views.py`, `urls.py`,
  `models.py` e uma migração; as duas frentes não devem rodar ao mesmo tempo, ou a numeração da migração
  precisa ser combinada antes.

### 3.4 Garantia de que o tutorial não envelhece

- **Teste de âncoras** (Playwright, já aprovado para desenvolvimento na Q7 do PLAN-008; `tools/ui_shots.py`):
  roda cada tarefa do guia com o login de desenvolvimento num jogador novo e falha se algum `target` não
  aparecer ou se um passo `click`/`state` não avançar em 10 s. Gera as capturas da evidência `GUIDE-rN`
  (1440 e 390 px, um print por passo).
- **Teste unitário** em `web/scripts/` (como o `check_card_stats.mjs`): todo `target` de `tasks.js` existe como
  `data-guide` em algum `.jsx`; toda tarefa tem `done` e pelo menos 1 passo; texto ≤ 160 caracteres.
- Testes da API para `GET /api/guide` (derivação de `done` a partir de jogador novo, após deck, após partida etc.).

## 4. Fases

| Fase | Conteúdo | Saída | Critério |
|---|---|---|---|
| **G0. Âncoras** | `data-guide` nos alvos dos capítulos 1 e 2; script de checagem de âncoras | commit pequeno | checagem passa |
| **G1. Fatia vertical** | Holofote + Balão + Provedor + **uma** tarefa ponta a ponta (1.2 Montar o primeiro time), aberta por um botão provisório; componentes no guia vivo | evidência `GUIDE-r1` com prints de cada passo em 1440 e 390 px | o dono vê e aprova o visual e o ritmo **antes** de escrever as outras tarefas |
| **G2. Guia** | `GET/POST /api/guide` + migração + testes; página `#/guia`; cartão no Início; convite no 1º login | testes da API | GT1, GT4 |
| **G3. Capítulo 1** | roteiros 1.1–1.5; teste Playwright do capítulo | `GUIDE-r2` | GT2, GT3, GT5 |
| **G4. Capítulo 2** | roteiros 2.1–2.5 com os casos de custo e destrutivos | `GUIDE-r3` | GT2, GT3, GT6 |
| **G5. Playtest** | ajuste da SPEC-007 (Q6); rodar com novatos; medir uso do guia | `PLAYTEST-M14-*` | PT1, GT7 |
| G6 (r2) | capítulo 3 e o que o playtest pedir | — | — |

## 5. Critérios de aceite propostos

- **GT1** Jogador novo vê o convite do guia no 1º acesso e pode recusar com um clique; recusar não volta a
  perguntar.
- **GT2** Toda tarefa dos capítulos 1 e 2 tem tutorial e passa no teste de âncoras (Playwright) em 1440 e 390 px.
- **GT3** Todo passo pode ser abandonado (Esc, "Sair", trocar de página) sem deixar a tela bloqueada.
- **GT4** O estado "Feita" bate com o servidor (testes da API) e nunca depende só do navegador.
- **GT5** Nenhum tutorial confirma ação destrutiva pelo jogador; ações com custo avisam o custo antes.
- **GT6** Balão e holofote cumprem U1–U3 e U7 do PLAN-008 (foco, não só cor, contraste, movimento reduzido).
- **GT7** No playtest, novatos que usaram o guia fecham o capítulo 1 dentro da meta PT1 (< 15 min) e ≥ 2 de 3
  explicam o que decide a partida (PT3).

## 6. Questões para o dono

- **Q1. Onde fica o Guia.**
  - (a) **Página `#/guia` no menu "Jogar" + cartão "Próximo passo do guia" no Início** enquanto o capítulo 1
    não acabar. **(recomendado)**
  - (b) Só um painel flutuante, aberto por um botão fixo no topo.
  - (c) Só no Início.
- **Q2. Começo automático.**
  - (a) **No 1º acesso, um convite ("Quer que eu mostre como montar seu primeiro time?" · Mostrar · Agora não);
    nada é forçado.** **(recomendado)**
  - (b) Tutorial obrigatório no 1º acesso (mais rápido de medir, mas irrita quem já sabe jogar).
  - (c) Nunca automático; o jogador acha o guia no menu.
- **Q3. Onde guardar o progresso.**
  - (a) **Conclusão derivada do estado no servidor + campo `Player.guide` só para o que não dá para derivar
    (migração 0008).** Funciona em qualquer aparelho e é testável. **(recomendado)**
  - (b) Tudo no `localStorage` (sem API, mas some ao trocar de aparelho e pode mentir sobre o que foi feito).
- **Q4. Recompensa por tarefa.**
  - (a) **Nenhuma moeda no r1**: o Amador já recompensa a 1ª vitória; não mexe na economia calibrada.
    **(recomendado)**
  - (b) Pequena recompensa única por capítulo (exige rodar de novo `economy_sim.py` e conferir E2–E5).
- **Q5. Implementação do overlay.**
  - (a) **Própria, sem dependência nova**, seguindo a bíblia. **(recomendado)**
  - (b) driver.js ou react-joyride (dependência nova, estilo a sobrescrever, sem passos por estado do jogo).
- **Q6. Guia × playtest M1.4.** A SPEC-007 diz "sem explicar o jogo antes"; o guia é explicação *dentro* do
  produto.
  - (a) **O guia faz parte do produto: novatos jogam com o convite ligado e o observador continua sem ajudar;
    registra quem aceitou o guia e onde saiu dele.** Atualizar a SPEC-007 (§1 e §3). **(recomendado)**
  - (b) Metade dos novatos com o guia e metade sem (compara, mas com 3–5 pessoas o número não diz muito).
- **Q7. Escopo do r1.**
  - (a) **Capítulos 1 e 2**; o capítulo 3 depois do playtest. **(recomendado)**
  - (b) Só o capítulo 1.
  - (c) Os três capítulos de uma vez.
- **Q8. Ordem com o M2.2.** Guia e M2.2 mexem na API e criam migração.
  - (a) **Guia primeiro (G0–G5): ele ataca a meta do M1 (PT1) e o M1 fecha antes do M2.** **(recomendado)**
  - (b) M2.2 primeiro e o guia depois.

## 7. Fora do escopo

- Vídeos, GIFs ou prints dentro do jogo (envelhecem a cada mudança de UI).
- Dicas contextuais fora do guia (ex.: balão automático quando um item quebra). Pode virar r2 usando o mesmo
  balão.
- Tutorial do PvP e do mercado: nascem junto com o M2 e o M3, reutilizando `tasks.js` e o overlay.
- Tradução para outros idiomas.
