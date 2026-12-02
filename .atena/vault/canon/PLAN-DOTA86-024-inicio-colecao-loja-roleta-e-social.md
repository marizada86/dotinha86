---
id: PLAN-DOTA86-024
title: Começo do jogo (raridade dos itens, PvE de entrada, rotina manual e Melhorias da Oficina), Início com avisos, Coleção em dois modos, Loja (baú × pacote), Roleta, Perfil, Amigos e Chat
status: APROVADO r9 (2026-12-02, "recomendações aprovadas": Q1 a Q35 como recomendado; inclui a revisão do PLAN-003 §4.4 e do PLAN-007, Q20). Execução começa pela F0. A r2 acrescentou os itens fortes cedo demais (§1.1) e os times fracos no PvE (§1.2); a r3, o começo mais manual com as Melhorias; a r4 muda a decisão das Melhorias: **comprável com Marizetes (1 por funcionalidade) ou com a moeda do jogo**, e cria o **catálogo de Melhorias** (§1.11); a r5 trata da **assinatura em 1, 3 e 6 meses sem desconto** (§1.12) e dos **pacotes de Marizetes** (§1.13); a r6 acrescenta ao catálogo de Melhorias o **Dashboard** e as ações **quick** (vender, leilão, fundir e reparar); a r7 acrescenta **"Sim, tenho certeza"** (sem confirmações) e **adapta a lista de Melhorias do Farm RPG** (§1.14); a r8 muda os decks (**começa com 1; o próximo se compra com Marizete ou Fragmentos**) e põe **"O que mudou no último patch"** no Início (§1.3)
base: PLANO-DOTA86-022 (auditoria de UX/UI, em andamento), PLAN-DOTA86-019 §3 (linhas 16 e 22: perfil, amigos, chat), PLAN-DOTA86-012
  (baús), PLAN-DOTA86-013 (conquistas), PLAN-DOTA86-003 (raridade), SPEC-DOTA86-005 (PvE), ECON-r11/r12 (Fragmentos), PLAN-DOTA86-007 (VIP), PLAN-DOTA86-004 (Marizetes)
papéis consultados (execução sequencial no mesmo assistente, não revisão independente): Atena (plano), Miyazaki (raridade, PvE, loja e roleta),
  Indiano (API, catálogo, moderação e carga), Prometeus (arte que falta)
origem: dois pedidos por áudio do dono, 2026-12-02 (transcritos; as ambiguidades estão marcadas como "entendi" e viram perguntas em §6)
---

# PLAN-DOTA86-024 (r9, aprovado)

Pedidos do dono (áudio), todos neste plano:
1. **Itens fortes cedo demais**: já nas primeiras cartinhas vem item Épico; item bom tem de ser **raro nas caixas** e o mais forte
   vem de **conseguir e fundir**. "Diminuir os drops das raridades dos itens."
2. **Jogar PvE**: criar **times mais fracos**, porque só há os "nomezões"; ter um deck fraco, **conseguir batalhar com ele**, ir
   melhorando e **ficar feliz com uma carta mais rara**.
3. **Início**: nick (e não e-mail) e **avisos gerais da plataforma** em cima do que é do jogo.
4. **Coleção**: as coleções (nome e as cartas que o jogador tem de cada) em **modo colecionador** e **modo combate**.
5. **Loja**: **baú** (7 cartas aleatórias, com chance de extras) e **pacote** (3 cartas específicas).
6. **Roleta** (5 giros a cada 8 h), **Chat**, **Amigos**, **Perfil** (deck e cartas preferidas, nick editável, e-mail vinculado), conquistas e objetivos na conta.
7. O **menu** fica para depois.
8. **Começo mais difícil e mais manual**: no início o jogador **vai ao lugar e clica** (Forja, reparo etc.); as facilidades (clicar em todos, forjar todos, reparar o item
   de qualquer tela) vêm **depois, com a progressão**, inspiradas no Farm RPG.
9. **Assinatura**: hoje só aparece "1 mês, 5 Marizetes"; tem de aparecer **1, 3 e 6 meses**, **sem desconto** (R$ 5 por mês), só para pagar mais meses de uma vez. E, com as Melhorias compradas em Marizetes,
   um **pacote de Marizetes** à venda (ideia do dono: "10 Marizetes por R$ 8, 20 por R$ 15").
10. **Melhorias do jogo a incluir no catálogo**: **Dashboard**, **quick sell**, **quick leilão**, **quick fundir** e **quick reparar**.
11. **"Sim, tenho certeza"**: Melhoria que **para de pedir confirmação** para fazer as coisas. E a **lista de Melhorias do Farm RPG** (que o dono colou): **o que dá para adaptar** ao Dota86 (§1.14).
12. **Decks**: o jogador **começa com 1 deck**; para ter mais, **paga com Marizete ou com Fragmentos**.
13. **Início com o log do último patch** (o que mudou), ao lado dos avisos.
14. **Rounds em 2x**: Melhoria que acelera o replay das partidas (`replay_2x`, §1.11).
   **Decisão do dono (r4):** um **catálogo de Melhorias** (funcionalidades que facilitam o jogo), compráveis **com Marizetes (1 por funcionalidade) ou com a moeda do jogo**, para quem quiser ganhar sem pagar.

## 0. Onde estamos de verdade (e o que o áudio assume)

| Assunto do áudio | Estado real (código de hoje, commit `3299b33`) |
|---|---|
| E-mail no Início | **Já corrigido no código** (N1). Quem viu estava no **dota86-dev com o pacote antigo (`8c27f2d`)**: só o `DEV-r4` leva a correção. É também um **problema de privacidade visível a testadores** |
| Itens fortes cedo | **Confirmado nos números**: o baú sorteia raridade com **as mesmas chances para todo tipo de carta** (Comum 70 · Rara 22 · Épica 7 · Lendária 1) e **60% das cartas são itens**. Ver §1.1 |
| PvE só com nomezões | **Confirmado**: do degrau 6 em diante os times são campeões reais (Team Spirit TI10, Alliance TI3, OG TI8…) e a **taxa de vitória alvo despenca** de 85% para 65% e 50% em duas etapas. Ver §1.2 |
| Avisos no Início | **Não existe** feed de avisos (só o modal da renovação semanal de Marizetes) |
| Coleção com coleções | **Existe** a aba "Coleções" (28 coleções, prêmio único); falta ser a visão principal e falta a visão de combate |
| Baú de 7 cartas | **Existe** (60 Pontos). Os "baús temáticos" (5 cartas, 80 Pontos) são o que o áudio chama de "pacote" |
| Roleta, Chat, Amigos, Perfil | **Não existem**. No PLAN-019: perfil (B-005) depois do M1.4; amigos e chat "adiar (dependem do site)" |
| Trocar o nick | Existe só no cartão do menu; o áudio pede no **Perfil** |
| Assinatura só com "1 mês" | **Não é falha do Dota86**: o código já tem **1, 3 e 6 meses a 5/15/30 Marizetes, sem desconto** (PLAN-023, canon, 2026-12-02). Os pacotes de 3 e 6 meses ficam **escondidos** (`DOTA86_WALLET_BUNDLES_ENABLED=0`) até a **Central** vender os produtos novos (a versão dela ainda vende 10/27/51/96). Ver §1.12 |
| Começo mais manual | Hoje **tudo já nasce liberado**: Reparar tudo, Forja grátis no reparo, Queimar sugeridas, Fundir em lote, "Abrir os 5" e o modo de selecionar valem na 1ª hora. Não há progressão de facilidades |

## 1. Item por item

### 1.1 Itens fortes cedo demais: baixar a raridade dos itens nas caixas (NOVO)

**O que os números dizem (regras de hoje)**
- Cada carta de baú é item em **60%** (35% completo + 25% inicial) e tem **8% de chance de ser Épica ou Lendária**, igual a qualquer outro tipo.
- Um baú de 7 cartas traz **0,34 item Épico+**: **1 a cada 3 baús**.
- O **pacote inicial** (5 baús, 35 cartas) tem **82% de chance de trazer pelo menos 1 item Épico ou Lendário** e ~6 itens Raros ou melhores.
  É exatamente o que você viu.
- A chance **não se limita ao pacote**: baús comprados, baús temáticos de Itens e os baús do PvE usam a mesma tabela.

**Entendi**: item Épico/Lendário não deve cair fácil; vem de **conseguir a carta e fundir**. Heróis, pros e times continuam com a
emoção da carta rara.

**Recomendo (decisão em seis partes)**
1. **Tabela de raridade só para itens** (iniciais e completos), separada da dos outros tipos, que **não muda** (70/22/7/1).
   Três candidatas para a simulação, **ponto de partida I2**:

   | Tabela de itens (Comum · Rara · Épica · Lendária) | Item Épico+ por baú | Pacote inicial com ≥ 1 item Épico+ | Itens Raros+ no pacote inicial |
   |---|---|---|---|
   | hoje (70 · 22 · 7 · 1) | 0,34 (1 a cada 3 baús) | **82%** | 6,3 |
   | I1 (82 · 15 · 2,5 · 0,5) | 0,13 (1 a cada 8) | 47% | 3,8 |
   | **I2 (90 · 8,5 · 1,3 · 0,2)** | **0,06 (1 a cada 16)** | 27% | 2,1 |
   | I3 (94 · 5,5 · 0,45 · 0,05) | 0,02 (1 a cada 48) | 10% | 1,3 |

2. **Pacote inicial sem item Épico+**: teto de **Rara** para os itens dos 5 primeiros baús (regra, não sorte). Resolve a queixa no 1º minuto.
3. **A sorte acumulada nunca garante item**: a carta "Épica ou melhor garantida" sai de pro, herói ou time. Senão a garantia desfaz o item raro.
4. **O mesmo vale** para o "Baú de Itens" (hoje) e o futuro "Pacote de Itens", para o baú de circuito do PvE e para a roleta (cartas Comuns; a "carta da semana" é a exceção declarada).
5. **O caminho do item forte passa a ser real e visível**: **carta avulsa + fusão** (a Forja só faz Comum e a cópia forjada não funde).

   | Item | Cartas avulsas (Comum, 40 Pontos cada) | Fusões | Fragmentos |
   |---|---|---|---|
   | Rara | 2 (80 Pontos) | 1 | 10 |
   | Épica | 4 (160 Pontos) | 3 | 50 |
   | Lendária | 8 (320 Pontos) | 7 | 190 |

   Com o limite de 4 avulsas por dia (5 no VIP), uma Lendária de item vira **meta de dias**, e a Oficina e o Guia passam a dizer isso
   ("Itens fortes vêm da fusão: faltam X avulsas e Y Fragmentos"; botão "Planejar esta Épica").
6. **Chances visíveis na Loja por tipo** ("Itens: Comum 90% · Rara 8,5% · …; Pros, heróis e times: 70/22/7/1"). O Manual e o fixture de
   números do motor acompanham.

**O que isso mexe (e por isso passa por simulação, ECON-r13, antes de qualquer código)**
- **E2** (dias até o 1º deck a 100%, hoje 49) tende a **subir**, porque o deck-alvo exige itens no requisito de raridade. Se sair da faixa
  30–60, as alavancas são o **limite de avulsas por dia**, o **preço da avulsa** e o **custo da fusão**, na ordem em que o simulador mostrar.
- **E3, E4, E5 e E6** precisam continuar passando; o **E5** depende da decisão da regra (Q14).
- O **PvE precisa ser recalibrado** (os decks de referência dos bots ficam mais fracos): o §1.2 faz isso junto, uma vez só.
- **Cartas que o jogador já tem não mudam.** Só os drops novos.

### 1.2 PvE: times de entrada e uma escada suave (NOVO)

**O que os números dizem**
- Taxa de vitória alvo por etapa: Amador (1–5) **95 · 93 · 90 · 88 · 85%** → Regional **65 · 50 · 60 · 55 · 50%**. Em duas etapas a curva cai
  **20 e 15 pontos** e, a partir da 7ª, o adversário já é campeão real (Team Spirit, Alliance, OG…). Com o item forte cedo cortado (§1.1), esse muro **piora**.
- O "poder" do bot salta de **681** (etapa 5) para **883** (etapa 6, +30%) e **978** (etapa 7).

**Entendi**: criar **times mais fracos** para o jogador começar com o deck fraco, vencer, melhorar e comemorar a carta rara, deixando os
nomezões para depois.

**Recomendo**
- **10 times de entrada fictícios** (só adversários do PvE; **não** são cartas colecionáveis nem entram no álbum, nas coleções ou nos pedidos),
  com herói e item Comuns, tática própria e brasão nas cores deles (o gerador de brasão que já existe, sem arte nova). Nomes **sugeridos** (você aprova ou troca):
  Garagem Gaming, LAN House do Zé, Turma da Quinta, Várzea Esports, Os Calouros, Pastelaria Gaming, Bar do Seu João, Fim de Semana FC, Os Sem Ping, Sétimo Andar.
- **Nova escada** (de 20 para **25 etapas**), sem mexer no Amador (que é o tutorial e destrava a Arena):
  1. **Amador** (5, "Sem time", como hoje).
  2. **Várzea** (5 etapas novas, times de entrada, taxa alvo **84 → 70%**, ~3,5 pontos por degrau).
  3. **Regional** (5 etapas, hoje campeões): passam a ser **times de entrada** (os outros 5), **mesmo poder e mesma calibração** (65 → 50%); só a identidade muda.
  4. **Profissional** e **Mundial** (10 etapas) ficam com os **campeões reais**: eles aparecem quando o jogador já tem um deck para enfrentá-los.
- **Regras novas de calibração** (critério **P5** do `pve_sim`): a queda de taxa de vitória entre etapas seguidas é **≤ 7 pontos** até a 15ª etapa;
  **nenhum campeão real antes da 16ª**; e um **jogador novo** (pacote inicial já com o novo teto de itens) vence **≥ 60% do Amador** e **≥ 45% da Várzea**.
  P1–P4 continuam (o P4, recompensas únicas ≤ 10% dos Pontos de 90 dias, é recalculado com as 5 etapas novas).
- **Ferramenta de medição nova**: `tools/new_player_curve.py` (curva de vitória do jogador novo, etapa por etapa), para a calibração e para
  o playtest M1.4 conferirem a mesma coisa.
- **Dados e código** (Indiano): `data/seed/bot_teams.json` com os 10 times (id, nome, cores, tática, pool de heróis, 5 posições genéricas) e um
  marcador `bot_only` que **exclui** esses times dos drops, do álbum, das coleções e do "Pedir personagem"; `pve.STAGES` com 25; recalibração por
  `pve_sim.py --calibrate --apply`.
- **Migração do progresso**: `Player.pve_cleared` é uma contagem. Inserir a Várzea no meio desloca as etapas; para as contas de teste,
  quem já venceu mais de 5 passa a contar **+5** (Várzea marcada como vencida, **sem recompensa de 1ª vitória**). Conquistas de circuito e os textos
  "20 etapas" passam a vir do número que a API devolve (`me.pve.total`).
- **Interface**: Início e Jogar PvE mostram o time de entrada pelo nome e brasão; o Guia e o Manual trocam "20 etapas" pelo número vivo.

### 1.3 Início: nick e avisos primeiro
- **Recomendo**: tabela `Notice` (título, texto curto, tipo `novidade | manutenção | evento | aviso`, início e fim, fixo, público `todos | DOTA86+`)
  escrita no **Django admin**; `GET /api/notices` e uma seção "Avisos" no topo do Início (até 3, o fixo primeiro; "Entendi" marca como lido **por jogador**;
  histórico em `#/avisos`). Texto simples, sem HTML. O modal da renovação semanal continua e também entra na lista. É um quadro do dono, não um feed social.
- **"O que mudou no último patch" (NOVO, r8)**: logo abaixo dos avisos, o **log do último patch** em linguagem de jogador, por tipo (**Novidade · Ajuste de balanceamento · Correção · Em breve**), com a **versão e a data**; o
  patch mais novo aberto e os anteriores recolhidos, "ver todos" em `#/novidades`. Diferente dos **Avisos** (o dono escreve na hora, no admin): o **patch** é o registro **do que foi publicado**.
  - **Fonte**: um arquivo versionado no repositório (`data/patch_notes.json`: `versão`, `data`, `título` e itens com `tipo` e `texto`), **escrito junto de cada pacote publicado**, servido por `GET /api/patch-notes` (somente leitura, sem migração para o conteúdo).
    O Dota86 não gera o texto sozinho: eu redijo cada entrada em português claro a partir das evidências do pacote (sem jargão de commit) e você aprova.
  - **"Novo desde a sua última visita"**: um selo e a entrada aberta enquanto o jogador não tiver clicado "Entendi" (guarda `Player.patch_seen`, 1 campo e 1 migração pequena).
  - **Mudanças de economia aparecem aqui sempre** (preço do reparo 5 → 4, nova tabela de raridade dos itens, Forja que exige a posse), com o antes e o depois: o jogador sabe por que algo ficou diferente.
  - **Primeira entrada** (já pode sair com o `DEV-r4`, §4 F0): nick no lugar do e-mail, abertura de baú nova, excluir deck, reparar tudo e a Forja grátis no reparo, Forja que exige a posse, reparo a 4 Fragmentos, DOTA86+ no menu, janela que fecha ao clicar fora.
- **Custo**: pequeno. Sem economia.

### 1.4 Coleção: Modo Colecionador × Modo Combate
- **Colecionador (padrão)**: grade das 28 coleções com nome, "X/Y", barra, miniaturas (as que tem coloridas, as que faltam em silhueta), prêmio e "resgatar";
  clicar abre as cartas da coleção. O álbum completo vira a 2ª subvisão ("Todas as cartas").
- **Combate**: só o que o jogador **tem**, por **posição (1 a 5)** e tipo, ordenado pela **contribuição de poder** (as contas do motor e de `deck.js`), com as 3 fases,
  durabilidade, "no deck" e "melhor para esta posição"; serve de banco para o Decks ("Usar no deck").
- Um interruptor que lembra a escolha; desmontar, trava e filtros continuam. **Custo**: médio (front; talvez `GET /api/collection/combat`).

### 1.5 Menu (adiado, como você disse)
Depois do Perfil: **Jogar** (Início, PvE, Arena, Partidas) · **Cartas** (Coleção, Decks, Pedir personagem) · **Gastar** (Loja, Oficina, Roleta) · **Social** (Perfil, Amigos, Chat) · **Conta** (DOTA86+).

### 1.6 Loja: Baú (aleatório) × Pacote (específico)
- **Entendi**: **Baú** = **7 cartas aleatórias**, mais barato por carta, com chance de **extras**; **Pacote** = comprado, **3 cartas de um tema**, mais caro por carta.
  (Li "o pacote de 7 é mais barato" como "o baú de 7 é mais barato por carta"; Q5.)
- **Recomendo**: *Baú* 7 cartas (60 Pontos, 8,6 por carta) · *Pacote* 3 cartas de Pros, Heróis, Itens ou uma Posição (**48 Pontos**, 16 por carta, a mesma relação que o ECON-r5 calibrou; a
  confirmar) no lugar dos baús temáticos · *Carta avulsa* (1 Comum escolhida, 40 Pontos) continua. O **Pacote de Itens usa a tabela de itens do §1.1**.
- **Abertura** (a arte que já veio): o baú abre e **sobe o pacote** de 7, que se rasga (Q3 do PLANO-022); o pacote comprado abre direto com o estojo.
- **Extras do baú**: uma rolagem de bônus por baú, com chances públicas: ~10% de uma **8ª carta** de Rara ou mais (**nunca item** de raridade alta, §1.1) e ~8% de
  **Fragmentos pequenos**. **Nunca Pontos.** Os Fragmentos extras só entram **depois do sumidouro de Fragmentos** (o VIP já junta ~30 mil parados).
- **Custo**: médio a grande; economia (E2–E6) e simulação.

### 1.7 Roleta
- **Entendi**: **5 giros a cada 8 horas**; Fragmentos, Pontos, carta, baú ou pacote; **cartas específicas mudando toda semana**.
- **Recomendo (rascunho a calibrar)**: janelas 00h, 08h e 16h (Brasília), **5 giros por janela**, guardando no máximo **uma janela** (até 10); no pior caso 15 por dia.
  **Sempre grátis** (nem Marizetes compram giro); **VIP** 6 por janela. Prêmios: Fragmentos pequenos ~45% · Pontos pequenos ~28% · 1 carta **Comum** ~15% · Pacote ~6% ·
  Baú ~2% · **Carta da semana** ~0,5%. Sem prêmio negativo. **Orçamento**: ≤ ~9% dos Pontos de partidas (como o Patrocínio ×0,13 provou), ≈ 1,2 Ponto por giro.
  Chances visíveis. Carta da semana: 3 cartas Rara+ de tipos diferentes, trocadas toda segunda (admin edita; entra nos Avisos). Roleta **desenhada em SVG**, 1 clarão, Pular, movimento reduzido.
- **Custo**: grande; **ECON-r14**.

### 1.8 Perfil (e a conta)
`#/perfil` (o seu) e `#/perfil/<nick>`:
- **Vitrine**: até 3 cartas favoritas e **1 deck favorito** (as 5 lanes e o poder, pelo mesmo retrato congelado da defesa do PvP, sem expor a coleção).
- **Título, patente, partidas e até 6 conquistas**; **Objetivos** = tarefas do dia, próximo passo do Guia e "mais perto de desbloquear" (o que já existe).
- **Conta (só o dono vê)**: **nick** (troca aqui, 1 a cada 30 dias), **e-mail mascarado** (`g***@gmail.com`, gerenciado na conta Marizverso, sem editar), plano DOTA86+ e validade, sair.
  O e-mail **nunca** sai do servidor para ninguém.
- **Privacidade**: público (padrão) · só amigos · privado; o ranking respeita. O cartão do menu vira atalho do Perfil.

### 1.9 Amigos
Lista **local por nick** (independente do site): pedir, aceitar, remover, **bloquear**; até 100; ver o perfil do amigo; "visto por último" desligado por padrão. Sem feed.

### 1.10 Chat
Chat dá **moderação, risco de assédio e dado pessoal (LGPD)**:
1. **Fase 1: conversa 1 para 1 entre amigos**, até 200 caracteres, limite por minuto, histórico de 30 dias, **silenciar, bloquear e denunciar**, lista de palavras bloqueadas (a mesma dos nicks) e
   **tela de denúncias no admin**; sem imagens e sem links.
2. **Fase 2** (só com a 1 rodando e a moderação definida): canal geral em português com modo lento.
3. **Consulta periódica** a cada 10–15 s (sem WebSocket e **sem dependência nova**; `add.yaml` pede aprovação para dependência).
4. Apagar a conta apaga as mensagens.

### 1.11 Começo mais manual e catálogo de Melhorias (NOVO)

**Qual é a moeda do jogo? (confirmação)** O Dota86 tem **duas moedas do jogo** e uma terceira que **não é do jogo**:

| Moeda | O que é | Vem de | Gasta em |
|---|---|---|---|
| **Pontos** | moeda de **colecionar** | partidas (30 por vitória, 10 por derrota), 1ª vitória no PvE, prêmios de coleção | baús (60), pacotes, carta avulsa (40) |
| **Fragmentos** | moeda da **Oficina** (combate e ferramentas) | desmontar cartas (a maior parte), vitórias, PvE | reparo, fusão, treino |
| **Marizetes** | moeda da **conta Marizverso** (doações), **fora do jogo** | doação ao Marizverso | hoje só o DOTA86+ (5 por mês) |

Então **Pontos não são "a" moeda do jogo**: são uma das duas. Para as Melhorias, **minha recomendação é Fragmentos** (as Melhorias são ferramentas da Oficina e os Fragmentos hoje sobram, o ECON-r12 mostrou
~30 mil parados no VIP); **Pontos** também funcionam, mas as Melhorias passariam a **competir com os baús** e a atrasar a progressão de cartas (o E2 depende dos Pontos).

**Entendi (decisão do dono, r4)**: fazer um **catálogo** das funcionalidades que melhoram como o jogador joga (reparar tudo, reparar o item de qualquer tela etc.). Cada uma pode ser **comprada com Marizetes
(1 Marizete por funcionalidade) ou com a moeda do jogo**, para quem prefere ganhar sem pagar. No começo o jogador faz as coisas **à mão**, e as facilidades vêm depois.

**Como fica (rascunho)**
- **Duas formas de liberar, a mesma funcionalidade**:
  1. **Jogando**: cumprir o **pré-requisito de uso** (ter feito a tarefa N vezes à mão) **e pagar** o custo em moeda do jogo (Fragmentos, recomendado; Q16).
  2. **Com Marizetes**: **1 Marizete** por Melhoria, **liberação imediata**, sem pré-requisito e sem custo em moeda do jogo. É o que o Marizete compra: **tempo e conveniência, nunca poder de combate**.
- **Toda Melhoria é conquistável de graça** (nenhuma é exclusiva de quem paga), é **permanente, presa à conta e não negociável** (os dois caminhos).
- **Fricção só na rotina, nunca no primeiro combate**: pacote inicial, "Preencher com a coleção", deck e o Amador continuam diretos (meta do M1.4: deck e 1ª vitória em < 15 min, critério P2).
  Ficam manuais no começo as **tarefas de manutenção**: reparar, forjar, fundir, desmontar, treinar, **um item por vez**, indo à Oficina. No começo são poucas cartas, então à mão não dói; as facilidades
  chegam **quando a tarefa começa a pesar**.
- **Servidor decide**: `Player.perks` (migração) e `require_perk` em cada endpoint que a Melhoria libera, com teste por endpoint; a interface mostra o botão **travado com o motivo**
  ("Faça 10 reparos para liberar, ou libere com 1 Marizete"). Contas de **dev, playtester e as contas de teste de hoje** recebem **todas**.
- **Marizetes = carteira do site**: cada Melhoria vira um **produto** do Dota86 na Central (`dota86_perk_<id>`, 1 Marizete), no mesmo fluxo de orçamento e confirmação do DOTA86+. Isso exige a
  **passagem ao site** (produtos e preço) e a **carteira ligada** (PLAN-021). **Até lá, só o caminho da moeda do jogo funciona**, e o botão de Marizetes fica escondido (como os pacotes de meses).
- **Sem desconto de VIP**: o DOTA86+ já progride 1,5×. Ponto a conferir: com 1 Marizete cada, **as 17 Melhorias ativas custam 17 Marizetes, mais que 3 meses de DOTA86+ (15)**; vale um pacote "Bancada completa" (p. ex. **8 Marizetes**, metade do preço avulso e abaixo de 2 meses de DOTA86+) para não
  inverter o que é mais vantajoso (Q19).

**O catálogo de Melhorias** (ids estáveis; é a fonte única: dados em `engine/dota86/perks.py`, `GET /api/perks`, aba "Bancada" e Manual saem dele; custos e pré-requisitos são **ponto de partida** que a simulação ajusta):

As Melhorias se agrupam em **três famílias** (o nome ajuda o jogador e a interface):
**Quick** = ação de **1 clique** direto no cartão, **sem janela de confirmação**, em **qualquer tela**; **Lote** = **tudo de uma vez**; **Painel** = **ver o que está pendente** num lugar só;
**Conforto** = o jogo faz ou deixa de perguntar por você; **Capacidade** = mais vagas (decks, vitrine, amigos).

| Id | Família | Melhoria | O que libera | Pré-requisito de uso | Custo (moeda do jogo) | Marizetes |
|---|---|---|---|---|---|---|
| `dashboard` | Painel | **Dashboard** | no Início, um **painel de pendências com atalhos** (ver abaixo) e, no nível 2, **selos de contagem no menu** | cumpriu as tarefas do dia em 3 dias | ~200 Fragmentos | 1 |
| `quick_repair` | Quick | **Quick reparar** | botão **Reparar · custo** no cartão do item (Coleção, detalhe, Decks, Início): **1 clique, sem janela**, em qualquer tela | `repair_all` | ~300 | 1 |
| `quick_fuse` | Quick | **Quick fundir** | botão **Fundir** no cartão de uma pilha com par: **1 clique** (1 par), sem ir à Oficina | fundiu 5 pares à mão | ~250 | 1 |
| `quick_sell` | Quick | **Quick sell** (venda rápida) | botão **Vender** no cartão: **desmonta em Fragmentos com 1 clique** (v1); no M3 passa a poder **vender no mercado** (v2) | desmontou 15 cartas | ~250 | 1 |
| `quick_auction` | Quick | **Quick leilão** | no M3: **pôr a carta em leilão com 1 clique** (preço e prazo sugeridos) | **reservada ao M3** (vendeu 3 cartas) | a definir | 1 |
| `repair_all` | Lote | Bancada de reparo | **Reparar tudo** e **Reparar o que couber** (Oficina) | reparou 10 itens à mão | ~150 | 1 |
| `fuse_batch` | Lote | Prensa | **Fundir em lote** | fundiu 8 pares | ~250 | 1 |
| `triage` | Lote | Triagem | **Selecionar as repetidas** e **Queimar sugeridas** | desmontou 30 cartas | ~250 | 1 |
| `open_all` | Lote | Mãos extras | **Abrir todos os baús** de uma vez e **resgatar todas as coleções** | abriu 20 baús | ~200 | 1 |
| `train_all` | Lote | Treino em grupo | **Treinar os 5 do deck** de uma vez | treinou 10 vezes | ~300 | 1 |
| `forge_repair` | Lote | Fornalha | **Forja grátis no reparo** e **forjar vários** (quando o limite diário passar de 1) | forjou 5 vezes | ~200 | 1 |
| `deck_helper` | Painel | Montador | **Preencher só os itens** e o planejador "Planejar esta Épica" (§1.1) | salvou 3 decks | ~250 | 1 |
| `sure` | Conforto | **Sim, tenho certeza** | **para de aparecer a janela de confirmação** nas rotinas seguras (grupos, abaixo) | confirmou 50 ações | ~150 | 1 |
| `quick_open` | Quick | Quick abrir | **abrir o baú grátis do dia** de **qualquer tela**, direto pelo contador do topo | abriu 10 baús | ~150 | 1 |
| `auto_repair` | Conforto | Reparo automático | o jogo **repara sozinho os itens do deck em uso** antes da partida, com **reserva mínima** de Fragmentos (opt-in) | `repair_all` e reparou 30 itens | ~400 | 1 |
| `card_marks` | Painel | Monitor de cartas | **selos nos cartões**: desgastada, pronta para fundir, repetida segura para vender, falta no seu deck | `dashboard` | ~150 | 1 |
| `deck_slots` | Capacidade | **Novo deck** | **+1 deck salvo** por compra (de **1** até **10**): o jogador **começa com 1 deck** e cada vaga a mais se **compra** | ter 1 deck completo salvo | **2º ~300 · 3º ~600 · 4º ~1.000 · 5º em diante ~1.500** Fragmentos | **1 por deck** |
| `replay_2x` | Conforto | **Rounds em 2x** | o **replay das partidas** passa a tocar em **2×** (duelo a duelo) e **lembra a escolha**; o botão 1× volta quando quiser | assistiu 20 replays até o fim | ~100 | 1 |
| `wheel_multi` | Quick | Motor da roleta | **girar tudo** (5 ou 10 giros de uma vez) e a **roleta rápida** (animação curta) | **F5**: girou 50 vezes | ~250 | 1 |
| `showcase` | Capacidade | Vitrine maior | **+3 cartas** na vitrine do Perfil (de 3 para 6 e 9) | **F6**: ter perfil | ~100 por nível | 1 por nível |
| `friends_cap` | Capacidade | Lista de amigos | **+50 amigos** por nível (de 100 para 150…) | **F6**: ter 50 amigos | ~100 por nível | 1 por nível |

**Como cada uma da r6 funciona**
- **Dashboard** (o "painel"): no Início, uma lista de **pendências**, cada uma com a **contagem** e um **atalho**: itens desgastados (**Reparar**), pares que dão para fundir (**Fundir**), repetidas para desmontar, baú grátis do dia,
  Forja do dia, coleções prontas para resgatar, giros da roleta e avisos novos. Cada linha leva à tela da tarefa; quando o jogador **tem** a Melhoria da tarefa, o atalho já **faz** a ação. Sem a Melhoria o Início mostra só os
  contadores simples de hoje (as "Tarefas do dia"). **Nível 2**: selos de contagem no menu (Oficina 17, Loja 1). É a Melhoria que **mostra**; não executa nada que o jogador não tenha liberado.
- **Quick reparar**: é o antigo "reparar de qualquer tela" (`repair_anywhere`), agora com o nome **quick**; **um item por clique**, o custo no próprio botão, sem janela; respeita saldo e o item inteiro some o botão. Convive com o **Reparar tudo** (lote).
- **Quick fundir**: **1 par por clique** a partir do cartão da pilha (ou do detalhe), com o custo no botão; só pares **fora de deck, sem trava e sem cópia da Forja** (as mesmas regras de hoje). Convive com **Fundir em lote** (todos os pares).
- **Quick sell**: **desmonta uma carta com 1 clique**, com o ganho no botão ("Vender · +30 Fragmentos") e um aviso com o resultado. **Guardas**, porque desmontar não volta: só vale para **repetida** (fica pelo menos 1 cópia), fora de deck, sem trava e sem cópia da Forja;
  **Rara ou melhor** e **a última cópia de um item** (que tira o direito de forjá-lo, regra da Forja com posse) pedem **segurar o botão** por meio segundo, não uma janela. No **M3**, o mesmo botão passa a oferecer **vender no mercado** (em Pontos).
- **Quick leilão**: **reservada ao M3** (o leilão não existe ainda, PLAN-019 linha 19). Faz **uma coisa só**: põe a carta em leilão com **preço e prazo sugeridos** (pelo histórico de vendas, 24 h). **Não muda taxa, não dá prioridade de lance e não dá desconto**
  (princípio 3 do PLAN-019: VIP e Melhoria nunca vencem no leilão). Entra no catálogo agora, **marcada como "em breve"**, para a aba Bancada já mostrar o caminho e o preço em Marizetes ser decidido uma vez.

**"Sim, tenho certeza" (`sure`)**: para de pedir a **janela de confirmação** nas rotinas. Cada janela hoje é uma pergunta de "tem certeza?"; com a Melhoria, **o clique já vale**, e o resultado aparece num aviso.
- **Em grupos que o jogador liga e desliga** em Configurações (como no Farm RPG, que lista exatamente quais confirmações some): **compras com Pontos** (baú, pacote, carta avulsa), **reparos** (inclui Reparar tudo), **fusões** (1 par e lote),
  **queimas sugeridas** e **desmontar repetida Comum**.
- **Nunca some a confirmação** de: **excluir deck**, **trocar o nick**, **mudar a defesa da Arena**, **desmontar Rara ou melhor** ou **a última cópia de um item** (continua o "segurar o botão"), **queimar cópia que não é da Forja** e **qualquer compra com Marizetes**
  (dinheiro real: a confirmação do orçamento é parte do contrato da carteira e da lei do consumidor).
- **Com `sure` + as ações quick**, o jogo fica de "clique e pronto"; sem elas, o jogador confirma tudo, como hoje.

**Configurações das Melhorias**: uma página (no Perfil) com **um interruptor por Melhoria** (ligar e desligar), como o Farm RPG faz com "pode ser desligado em Configurações". Reparo automático, `sure` e os selos
dos cartões **começam desligados** até o jogador ligar.

Cada entrada do catálogo guarda: `id`, **família**, nome, descrição curta, o que liberta (lista de endpoints e botões), pré-requisito (tipo de ação e quantidade), custo em moeda do jogo, preço em Marizetes, dependência, **níveis** opcionais
(p. ex. `repair_all` nível 2: de 60 itens por pedido para ilimitado; `fuse_batch` nível 2: de 20 para 50 pares; `dashboard` nível 2: selos no menu) e o **estado** (`ativa` ou `em breve`).
Soma de partida das **17 ativas na F2** ≈ **3,7 mil Fragmentos** (as 4 de **fases futuras** — `quick_auction`, `wheel_multi`, `showcase`, `friends_cap` — entram "em breve" e somam o que custarem quando existirem); com níveis, a soma que vira **sumidouro de Fragmentos** de verdade sai da simulação (ECON-r15).

- **O que muda no que já foi feito (U3, B-001)**: Reparar tudo, Forja grátis no reparo, Queimar sugeridas, Fundir em lote e Selecionar as repetidas ficam **atrás das Melhorias**. Nada se refaz, só ganha a trava.
- **Onde aparece**: aba **"Bancada"** na Oficina (catálogo com pré-requisito em barra, custo, "Comprar com Fragmentos" e "Liberar por 1 Marizete") e um selo discreto "libere com a Bancada" onde o atalho faria falta.
  O **Guia** ganha a tarefa "Libere sua primeira Melhoria" e o Manual lista o catálogo.
- **Canon que muda (precisa da sua aprovação)**: o **PLAN-003 §4.4** ("Marizetes nunca compram Pontos, Fragmentos, cartas, raridade ou vantagem de combate") **continua valendo**, e ganha a exceção escrita de
  **Melhorias de conveniência**; o **PLAN-007** ("DOTA86+ é a única forma de pay-to-win") passa a dizer "**DOTA86+ e Melhorias de conveniência**, sempre sem poder de combate e sempre conquistáveis jogando".
- **Custo**: médio a grande (catálogo, modelo, migração, travas no servidor, aba, produtos na carteira, textos) mais a simulação do sumidouro. Risco principal: **frustrar** o começo, por isso o
  critério "primeiro combate sem fricção" e a 1ª Melhoria ao alcance em ≤ 4 dias de jogo ativo.

### 1.12 Assinatura DOTA86+: 1, 3 e 6 meses, R$ 5 por mês, sem desconto (NOVO nesta r5; já é canon)

- **Decisão (PLAN-023)**: **5 Marizetes por mês** (30 dias); dá para pagar **1, 3 ou 6 meses** de uma vez, **5, 15 e 30**, **sem desconto**; sem pacote de 12 meses; soma ao que restar; sem renovação
  automática e sem reembolso. Com o preço-base de **1 Marizete = R$ 1** (a sua conta: "R$ 5 por mês"), isso dá **R$ 5, R$ 15 e R$ 30**.
- **Por que você vê só "1 mês"**: o Dota86 **já oferece** os três (`economy.py`, `Marizetes.jsx`, testes), mas esconde os de 3 e 6 meses enquanto a flag `DOTA86_WALLET_BUNDLES_ENABLED` estiver desligada, e ela só pode ligar quando
  a **Central vender os produtos `dota86_vip_3m` (15) e `dota86_vip_6m` (30)** e tirar o de 12 meses (pedido ao site, §4 do PEDIDO). Ligar antes faria o jogador pedir um produto que a Central ainda não conhece.
- **Recomendo duas coisas**:
  1. **Mostrar os três planos já**, mesmo com a carteira desligada, como **informação** ("1 mês · 5 Marizetes", "3 meses · 15", "6 meses · 30", "Sem desconto: o mês custa o mesmo") e o botão **"Em breve"** desligado. Na U4 eu escondi a oferta toda
     enquanto a carteira não liga; isso ficou **contra** o que você quer ver. Mudança pequena, só de interface, e a compra continua só com a Central.
  2. **Fechar o pedido ao site numa passagem só** (§1.13 e o catálogo de Melhorias): produtos `dota86_vip` 5, `_3m` 15, `_6m` 30 e `dota86_perk_<id>` 1.
- **Custo**: pequeno (interface). O resto é do site.

### 1.13 Pacotes de Marizetes à venda (NOVO)

**Entendi**: vender **pacotes de Marizetes** em reais, p. ex. "10 Marizetes por R$ 8" e "20 por R$ 15", já que agora os Marizetes compram o DOTA86+ e as Melhorias.

**De quem é isso**: os Marizetes são **da conta Marizverso**, e a carteira, o pagamento e as doações são do **site/Central**, não do Dota86 (hoje os Marizetes vêm de **doações**, PLAN-004). O Dota86 **só gasta** Marizetes (DOTA86+ e Melhorias) e
**mostra o saldo**. Vender pacotes é, então, uma decisão e uma implementação **do site**; o plano do Dota86 entra com o **pedido** e com um botão **"Obter Marizetes"** que leva à página do site.

**Contas de preço** (1 Marizete = R$ 1 no preço-base):

| Pacote (ideia) | Preço | Por Marizete | Desconto |
|---|---|---|---|
| 5 | R$ 5 | R$ 1,00 | 0% |
| **10** | **R$ 8** | R$ 0,80 | 20% |
| **20** | **R$ 15** | R$ 0,75 | 25% |
| 50 (sugestão) | R$ 35 | R$ 0,70 | 30% |

**O que eu recomendo e o que preocupa**
- **Pacote com desconto por volume é prática comum e eu aceito**, com um aviso: ele **cria desconto de fato na assinatura**. Com o pacote de 20, 1 mês de DOTA86+ (5 Marizetes) sai por **R$ 3,75** e 6 meses (30) por **~R$ 22,50**, ou seja,
  a regra "sem desconto" vale **em Marizetes**, não em reais. Se você quiser **sem desconto também em reais**, o pacote só pode ser 1:1 (R$ 1 por Marizete). Decisão sua (Q23).
- **Marizetes continuam sem comprar Pontos, Fragmentos, cartas ou poder** (PLAN-003 §4.4): o pacote só vende **Marizetes**, e eles só compram **DOTA86+ e Melhorias de conveniência** (§1.11).
- **Pagamento, nota, estorno e idade são do site**: Pix e cartão, comprovante, **arrependimento em 7 dias** (venda pela internet), estorno (se o pagamento voltar, o Marizete volta e a Central precisa dizer o que acontece com
  a assinatura ou a Melhoria já entregue), menores de idade e o enquadramento **"doação" × "venda de moeda virtual"**. Isso pede o **site e orientação jurídica** antes de abrir; **não é código do Dota86**.
- **Teste**: durante a fase de testes o saldo volta a 100 toda quinta (SPEC-018); a venda só abre **depois** dessa fase.
- **No Dota86**: botão **"Obter Marizetes"** ao lado do saldo (abre a página do site), o saldo já mostrado no topo, e o aviso de que **Marizete não compra Pontos nem cartas**. Nenhuma tela de pagamento dentro do jogo.

**Pedido ao site (a escrever numa passagem só, quando você aprovar)**: (1) produtos `dota86_vip` 5, `dota86_vip_3m` 15, `dota86_vip_6m` 30, sem `_12m`; (2) `dota86_perk_<id>` a 1 Marizete e o pacote "Bancada completa" (Q19);
(3) decidir e construir os **pacotes de Marizetes** (tabela acima) com pagamento, estorno e regras; (4) página "Obter Marizetes" para onde o Dota86 aponta.

### 1.14 O que adaptamos das Melhorias do Farm RPG (NOVO; a lista veio colada pelo dono)

O Farm RPG vende **centenas** de melhorias em **dinheiro real** (o "Gold"), em famílias como conforto, lote ("fazer tudo de uma vez"), capacidade, velocidade, XP e ganho de moeda. Para o Dota86 só serve o que **facilita mexer no app**; o que **dá vantagem de ganho** é exatamente o que o nosso canon proíbe vender.

| Família do Farm RPG (exemplos) | O que é lá | Para o Dota86 | Decisão |
|---|---|---|---|
| **Quick** (vender, fabricar, abrir, guardar, presentear nos detalhes do item) | ação de 1 clique no cartão do item | **Quick sell, Quick fundir, Quick reparar, Quick abrir, Quick leilão** (§1.11). "Guardar" e "presentear" não existem aqui | **Adotar** |
| **"Yes I'm Sure"** | some a confirmação de uma lista de ações | **`sure`**, em grupos, com lista do que **nunca** some (§1.11) | **Adotar** (pedido do dono) |
| **Bulk / "-o-Matic" / "all at once"** (cozinhar em todos os fornos, coletar tudo, vender tudo, tratar todos os animais) | o botão que faz tudo de uma vez | **Reparar tudo, Fundir em lote, Triagem, Abrir todos, Treinar os 5**, **Resgatar todas as coleções**, **Girar tudo** | **Adotar** (família Lote) |
| **Farm Dashboard / Mastery Tracker** | valores e progresso à vista | **Dashboard** e o **Rastreador** (progresso de coleções, do "plano de Épica" e das conquistas mais perto) como **nível 2 do Dashboard** | **Adotar** |
| **Inventory Monitor / Bulletin Board** | realces e avisos nos itens | **`card_marks`** (selos nos cartões) e realce do que **falta no seu deck** na Loja e no seletor de carta (`deck_helper`) | **Adotar** |
| **Iron Depot / Auto-Explosives / Raptor Refresher** | o jogo faz sozinho, com insumo | **`auto_repair`**: repara o deck em uso antes da partida, **opt-in**, com reserva mínima de Fragmentos e teto por dia | **Adotar** com guardas |
| **Capacidade** (inventário, caixa de correio, mais animais, mais árvores, mais garrafas, destaques do perfil) | mais vagas | **Vagas de deck, vitrine do Perfil, lista de amigos** (`deck_slots`, `showcase`, `friends_cap`), com preço crescente por nível | **Adotar**, as sociais só na F6 |
| **Roda de Borgen: motor (x10, x20) e graxa (mais rápida)** | girar várias vezes e animação rápida | **`wheel_multi`**: girar tudo e roleta rápida | **Adotar na F5** |
| **Roda: bônus, crédito, quantidade** | mais prêmio e giro mais barato | **aumenta o que se ganha** | **Rejeitar** |
| **Almanaques, fertilizante, irrigação, "boost", botas, fornos** | +XP, +preço de venda, +velocidade, -custo | **vantagem de ganho**: o canon só permite o **DOTA86+ (1,5×)** (PLAN-007) | **Rejeitar** |
| **Resource Saver, Pickaxe Saver, Keymaster** | chance de **não gastar** o insumo | **economia por sorte**; estragaria E2–E6 e viraria vantagem paga | **Rejeitar** |
| **Banco** (juros e teto) | renda parada | **gera moeda** | **Rejeitar** |
| **Minijogos** (Lost+Found, Buddyjack, Casa de Cartas, Poço, Cofre) com tentativas extras | mais jogadas diárias | o **jogo da memória** do cartinha foi **adiado** (PLAN-019 linha 21); sem minijogo, sem Melhoria | **Adiar** |
| **"Em promoção" (muda toda segunda)** | uma melhoria com desconto na semana | **"Melhoria da semana"**: −20% no custo em **Fragmentos** (nunca em Marizetes, que é 1), anunciada nos **Avisos** | **Adotar** (opcional) |
| **Níveis "I, II, III…" com preço crescente e "requer a anterior"** | a mesma melhoria em degraus | **níveis** nas Melhorias que cabem (Reparar tudo, Fundir em lote, Dashboard, vagas) | **Adotar** |
| **"Artifact Upgrades"** (só se ganha, não se compra) | melhorias de **marco** | **Melhorias de marco**: ganhas ao **fechar um circuito do PvE** (p. ex. o nível 2 do Reparar tudo ao fechar o Regional); **não compráveis** | **Adotar** (opcional, dá motivo para jogar) |
| **Marketplace de Gold** | moeda premium **negociável** | decisão do dono: **Marizetes não se negociam** (Q20); o mercado do M3 é só em Pontos | **Rejeitar** |

**Regra que vale para tudo**: **conveniência sim, ganho não**. Nenhuma Melhoria aumenta Pontos, Fragmentos, XP, chance de raridade, poder de combate ou prêmio da roleta; **toda** pode ser liberada jogando, e o Marizete só **antecipa**.

**Resultado no catálogo**: de 12 para **21 Melhorias** (17 ativas na F2 e 4 que esperam M3, roleta e social), com **níveis** e **interruptores**.

## 2. O que muda no PLANO-022

- **U0** (auditar o resto) vira **a última**: as telas que mudam aqui (PvE, Loja, Início, Coleção, Conquistas, menu) só são auditadas **depois** da sua fase. Continua valendo para Partidas,
  Playtest, Bíblia, replay e o celular, e o celular é checado a **cada fase**.
- **Guia**: as tarefas novas (nick, excluir deck, Reparar tudo, Forja com posse, **caminho do item forte**, **Várzea**, **primeira Melhoria**) esperam a F1 e a F2, para escrever uma vez.
- **A4/A5 de arte**: roleta (SVG), ícones novos (perfil, amigos, chat, roleta) e o **pacote rasgando** (agora parte da F3).
- **economy_sim**: ganha a tabela de itens por tipo, o teto do pacote inicial, a garantia sem item, o **sumidouro das Melhorias**, o bônus do baú e a roleta. **Regra do E5** precisa ser decidida (Q14).

## 3. Dependências e riscos

| Risco | Efeito | Resposta |
|---|---|---|
| Item raro: E2 sobe e a progressão fica lenta | jogador acha que "não evolui" | simular antes (ECON-r13); alavancas (avulsas por dia, preço, custo da fusão); mostrar o caminho (avulsa + fusão) na Oficina e no Guia |
| Recalibrar o PvE | bots mudam; P1–P4 e o novo P5 podem falhar | uma só calibração junto com os times de entrada; `new_player_curve.py` para conferir |
| Times fictícios no catálogo | podem vazar para drops, álbum, coleções e pedidos | marcador `bot_only` e testes que garantem a exclusão |
| Progresso `pve_cleared` | deslocamento ao inserir a Várzea | mapeamento (+5 para quem passou do Amador), sem recompensa retroativa; só há contas de teste |
| Economia: roleta e bônus de baú somam Pontos e Fragmentos | podem estragar E2–E6 e o excedente de Fragmentos do VIP | orçamento declarado, simulação antes, **sumidouro de Fragmentos** antes dos extras em Fragmentos |
| Começo mais manual | frustra o jogador novo e atrasa o 1º combate | fricção **só na rotina**; pacote, deck e Amador intocados (P2, < 15 min); 1ª Melhoria em ≤ 4 dias; medir no playtest M1.4 |
| Melhorias compráveis com Marizetes | segundo caminho pago além do DOTA86+; se algo ficasse **só** pago, viraria pay-to-win | só **conveniência**, **nenhum poder de combate**, **toda Melhoria conquistável jogando**, presa à conta e **não negociável**; canon do PLAN-003 §4.4 e do PLAN-007 revisto com a sua aprovação |
| Produtos novos na Central | a carteira do Dota86 está desligada e a Central ainda vende só o DOTA86+ | passagem ao site (`dota86_perk_<id>`, 1 Marizete); até lá, só o caminho da moeda do jogo (botão de Marizetes escondido) |
| Venda de pacotes de Marizetes | pagamento, estorno, nota fiscal, arrependimento, menores, "doação × venda"; desconto de fato no DOTA86+ | é do **site**: pedido na passagem; abrir só depois da fase de testes; orientação jurídica; o Dota86 só mostra saldo e o botão "Obter Marizetes" |
| Preço relativo (17 Melhorias = 17 Marizetes > 3 meses de DOTA86+ = 15) | inverte o que mais compensa | pacote "Bancada completa" (Q19) ou preço por Melhoria menor |
| Quick sell e Quick fundir (1 clique, sem janela) | desmontar ou fundir por engano; tirar o direito de forjar sem querer | só pares e repetidas seguros, **segurar o botão** para Rara+ e última cópia, aviso com o resultado; testes de que as regras de trava, deck e Forja valem em cada endpoint |
| "Sim, tenho certeza" e Reparo automático | gastar Fragmentos ou apagar carta sem perceber | grupos e lista do que **nunca** some (excluir deck, nick, defesa, Rara+ e última cópia, Marizetes); reparo automático **opt-in** com reserva e teto por dia; tudo com interruptor; aviso com o resultado e o gasto |
| Copiar o Farm RPG demais | virar cassino de melhorias que dão ganho | regra "conveniência sim, ganho não" (§1.14); rejeitadas as de XP, preço, velocidade, "chance de não gastar" e juros |
| Vagas de deck (começa com 1) | tirar do jogador o que ele tem hoje; o jogador novo achar o jogo apertado | só **nas contas novas e a partir da F2**; contas de teste e quem já tem decks ficam com **todas** as vagas que usam; o limite **nunca apaga** deck existente; **excluir deck libera a vaga** (a compra não se perde); o 1º deck e o Amador continuam diretos |
| Quick leilão antes do M3 | prometer o que não existe | marcada **"em breve"**; não é compra nem entrega até o M3; sem efeito em taxa ou prioridade |
| Dashboard | virar uma tela pesada e duplicar as Tarefas do dia | é **a mesma lista** com atalhos; sem a Melhoria, o Início mostra só os contadores de hoje |
| Travas só na interface | dá para burlar chamando a API | `require_perk` no servidor, com teste por endpoint |
| Moderação do chat | assédio e carga sobre o dono | só entre amigos, denúncias no admin, sem links e imagens; canal geral depois |
| Privacidade (LGPD) | mensagens e perfil são dados pessoais | e-mail fora de qualquer resposta; privacidade do perfil; retenção de 30 dias |
| Pacote antigo no dota86-dev | o e-mail continua à vista dos testadores | **publicar o `DEV-r4` antes** (F0) |
| "Pacote" já nomeia os planos de meses do DOTA86+ | confusão | chamar os de meses de "plano de 1, 3 ou 6 meses" |

## 4. Fases e ordem (cada fase termina com testes, capturas a 1440 e 390 px e evidência; commits só com autorização)

| Fase | Entrega | Tamanho | Economia? |
|---|---|---|---|
| **F0** | **Publicar o `DEV-r4`** (nick, arte, reparo a 4, Forja com posse): acaba com o e-mail na tela dos testadores. Precisa da sua janela. **Junto**: mostrar os planos de **1, 3 e 6 meses** na tela DOTA86+ (informativo, "Em breve", §1.12) e o **"O que mudou no último patch"** no Início com a primeira entrada (§1.3) | pequeno | não |
| **F1** | **Raridade dos itens e PvE de entrada** (§1.1 e §1.2): **ECON-r13** (tabelas I1 a I3, teto do pacote inicial, garantia sem item) → escolha da tabela → 10 times de entrada → recalibração do PvE (**PVE-r7**, critério P5) → código, Manual, Guia, textos e migração → `new_player_curve.py` | grande | **sim** |
| **F2** | **Catálogo de Melhorias e rotina manual** (§1.11): **ECON-r15** (o sumidouro de Fragmentos e os custos) → catálogo (`perks.py`), `Player.perks`, travas no servidor, aba "Bancada" (**caminho da moeda do jogo**), Guia e Manual; trava U3 e B-001. **Caminho dos Marizetes** (produtos na Central) entra quando a carteira estiver ligada (PLAN-021) | médio a grande | **sim** (Fragmentos) |
| **F3** | Avisos e **histórico de patches** (`#/novidades`) no Início · Perfil básico (nick, conta, e-mail mascarado) · Coleção Colecionador × Combate (§1.3, §1.4, §1.8 parte 1) | médio | não |
| **F4** | Loja: Baú × Pacote, pacote rasgando, bônus do baú (§1.6) · **simulação primeiro** | médio a grande | **sim** |
| **F5** | Roleta (§1.7) · **simulação primeiro** (os Fragmentos da roleta só depois do sumidouro da F2) | grande | **sim** |
| **F6** | Perfil completo (vitrine, deck favorito, privacidade) e Amigos (§1.8 e §1.9) | médio | não |
| **F7** | Chat entre amigos, com moderação (§1.10); o canal geral se decide depois | grande | não |
| Menu | reagrupar (§1.5) depois da F3 | pequeno | não |
| **Site** (em paralelo, fora do Dota86) | **passagem ao site** (§1.13): produtos 5/15/30 e das Melhorias, **pacotes de Marizetes** com pagamento e regras, página "Obter Marizetes"; só então ligar `DOTA86_WALLET_BUNDLES_ENABLED=1` e o caminho dos Marizetes da F2 | depende do site | não (é do site) |

**Por que a F1 vem logo depois da F0**: é a primeira impressão de todo jogador novo (item Épico no pacote inicial, muro no PvE) e ela **muda a base** de todo o resto: a tabela de
itens vale no Pacote de Itens (F4) e na roleta (F5), e a calibração do PvE sai uma vez só. **A F2 (Melhorias)** completa o "começo" e já entrega o **sumidouro de Fragmentos** de que os extras
em Fragmentos (F4, F5) dependem. **Avisos, Perfil e Coleção (F3)** não mexem em número nenhum. **Amigos e Chat (F6, F7)** vêm por último porque dependem do Perfil e da moderação.

## 5. Critérios de aceite por fase (resumo)
- **F1**: **nenhum item Épico+ no pacote inicial** (regra, 100% das contas novas); item Épico+ em baú comum raro como a tabela escolhida; a carta garantida da sorte acumulada nunca é item;
  E2 a E6 passam (com as alavancas, se preciso); PvE: P1–P5 passam, **nenhum campeão real antes da 16ª etapa**, jogador novo vence ≥ 60% do Amador e ≥ 45% da Várzea; os 10 times não aparecem em drops, álbum, coleções nem pedidos;
  Manual, Loja e Guia com os números vivos; `pve_cleared` migrado sem perder progresso.
- **F0**: o Início mostra o patch mais novo com versão e data; o selo "novo" some no "Entendi"; o texto só tem linguagem de jogador; as mudanças de economia mostram **antes e depois**.
- **F2**: **o jogador novo começa com 1 deck e o 2º se compra** (Fragmentos pelo preço crescente ou 1 Marizete), sem perder o que já tem; **excluir deck libera a vaga**; o **primeiro combate segue sem fricção** (deck e 1ª vitória em < 15 min no playtest); cada Melhoria só funciona com o pré-requisito e o pagamento, **verificado por endpoint no servidor**; a 1ª Melhoria é comprável em ≤ 4 dias de jogo ativo e todas em ~60;
  **"Sim, tenho certeza" nunca remove a confirmação de excluir deck, nick, defesa, Rara+, última cópia nem compra com Marizetes** (teste por ação); **o reparo automático só gasta acima da reserva e dentro do teto diário**; cada Melhoria tem interruptor;
  **cada ação quick respeita trava, deck, cópia da Forja e saldo** (teste por endpoint); o Quick sell só desmonta repetida segura e pede "segurar" em Rara+ e na última cópia; o **Dashboard** só atalha o que o jogador liberou;
  E2 a E6 passam e o excedente de Fragmentos do dia 90 cai (gratuito ativo e VIP); **nenhuma Melhoria altera o poder de combate**; **toda Melhoria é liberável jogando**; com a carteira ligada, **1 Marizete libera na hora** (sem pré-requisito) e a compra é confirmada pela Central
  (testada com a Central de mentira); contas de dev e de teste recebem todas.
- **F3**: nenhum e-mail em tela nem na API; avisos do admin aparecem, somem no "Entendi" e voltam no histórico; o interruptor lembra a escolha; contraste ≥ 4,5:1 a 1440 e 390 px.
- **F4**: E2 a E6 passam com baú (7 + bônus) e pacote (3 por 48); chances visíveis; pacote rasga e some com movimento reduzido.
- **F5**: valor esperado por giro dentro do orçamento (≤ ~9% dos Pontos de partidas); giro idempotente; sem compra com Marizetes.
- **F6/F7**: perfil privado não aparece; bloqueio impede mensagem e pedido; denúncia chega ao admin; apagar a conta apaga mensagens.

## 6. Perguntas (a opção recomendada vem marcada; "recomendações aprovadas" vale para todas)

- **Q1** Ordem F0 → F1 (raridade e PvE) → F2 (Melhorias) → F3 (avisos, perfil, coleção) → F4 (loja) → F5 (roleta) → F6 (perfil e amigos) → F7 (chat)? **(recomendado)** Ou roleta antes da loja.
- **Q2** Publicar o `DEV-r4` **agora** (F0)? **(recomendado)** (só você abre a janela)
- **Q3** **Itens**: tabela própria para itens, começando pela **I2** (Comum 90 · Rara 8,5 · Épica 1,3 · Lendária 0,2) e **escolhida pela simulação**; pros, heróis e times ficam como estão? **(recomendado)**
- **Q4** **Pacote inicial sem item Épico+** (teto Rara) e **sorte acumulada nunca garantindo item**? **(recomendado)**
- **Q5** **PvE**: **10 times de entrada fictícios** (Várzea de 5 etapas novas + os 5 do Regional trocados), campeões reais só do Profissional em diante, **25 etapas**? **(recomendado)**
  Alternativas: só trocar os nomes do Regional (sem etapas novas) ou só inserir a Várzea.
- **Q6** Os **nomes sugeridos** (§1.2) servem, ou você troca? E os times de entrada **só adversários**, sem carta colecionável? **(recomendado)**
- **Q7** Progresso das contas de teste: quem passou do Amador conta **+5** (Várzea marcada, sem recompensa)? **(recomendado)**
- **Q8** Avisos escritos por você no Django admin, 4 tipos, "Entendi" por jogador, até 3 no Início? **(recomendado)**
- **Q9** Coleção abre em **Colecionador**, com o interruptor para **Combate**? **(recomendado)**
- **Q10** Loja: **Baú** = 7 aleatórias (60) com bônus de 8ª carta e Fragmentos pequenos (nunca Pontos); **Pacote** = 3 de um tema (**48 Pontos**, a confirmar)? **(recomendado)** Confirme se "o pacote de 7 é mais barato" quis dizer "o baú de 7".
- **Q11** Roleta: **5 giros por janela de 8 h** (00h, 08h, 16h), guardando uma janela, sempre grátis, VIP com 6, chances visíveis e carta da semana? **(recomendado)** Ou **5 giros por dia**?
- **Q12** Perfil público por padrão (opção só amigos ou privado), e-mail só mascarado e só para o dono; Amigos locais por nick? **(recomendado)**
- **Q13** Chat só entre amigos primeiro, por consulta periódica, com denúncias no admin; **você** modera? **(recomendado)** (se for outra pessoa, preciso do papel de moderador no admin)
- **Q14** Decidir agora a **regra do E5** (média de 12 seeds, piso +0,04), para as simulações da F1, F3 e F4 não oscilarem? **(recomendado)**
- **Q15** "Objetivos" no Perfil = tarefas do dia + Guia + conquistas próximas, sem missões novas; menu reagrupado só depois da F3? **(recomendado)**
- **Q16** **Moeda do jogo das Melhorias: Fragmentos**? **(recomendado)** (ferramentas da Oficina e sumidouro do excedente; Pontos são a moeda de colecionar e competiriam com os baús). Alternativas: **Pontos**, ou
  o jogador escolhe a moeda de cada compra. **Confirmação**: o jogo tem **duas** moedas, **Pontos** (colecionar) e **Fragmentos** (Oficina); Marizetes são da conta Marizverso, fora do jogo.
- **Q17** **Catálogo de Melhorias** como fonte única (`perks.py`), cada uma liberável **jogando** (pré-requisito de uso + moeda do jogo) **ou com 1 Marizete** (liberação imediata, sem pré-requisito)? **(recomendado)**
- **Q18** **Fricção só na rotina** (reparar, forjar, fundir, desmontar, treinar um por vez), **nunca no primeiro combate**; pacote, deck e Amador intocados? **(recomendado)**
- **Q19** Preço em Marizetes: **1 por Melhoria** como você disse, **mais um pacote "Bancada completa"** (p. ex. **8 Marizetes**, metade do preço avulso das 17 ativas) para não ficar mais caro que a assinatura? **(recomendado)**
- **Q20** Marizetes e moeda do jogo valem para **a mesma** Melhoria; **nenhuma** é exclusiva de quem paga, **nenhuma** dá poder de combate, **todas** presas à conta e **não negociáveis**? **(recomendado)** E posso revisar o
  **PLAN-003 §4.4 e o PLAN-007** com a exceção das Melhorias de conveniência? **(recomendado; é canon)**
- **Q21** Contas de dev, playtester e as contas de teste de hoje recebem **todas** as Melhorias? **(recomendado)**

- **Q22** **Mostrar já os três planos** (1, 3 e 6 meses, 5/15/30 Marizetes, "Sem desconto") na tela DOTA86+, com o botão **"Em breve"** até a Central vender? **(recomendado)**
- **Q23** **Pacotes de Marizetes**: aceitar **desconto por volume** (10 por R$ 8, 20 por R$ 15, talvez 50 por R$ 35), sabendo que o DOTA86+ passa a custar menos que R$ 5 por mês para quem compra pacote grande? **(recomendado)**
  Ou **1:1** (R$ 1 por Marizete), para o "sem desconto" valer também em reais.
- **Q24** A **venda de Marizetes é do site**: o Dota86 só mostra saldo e o botão **"Obter Marizetes"**, e eu escrevo a **passagem ao site** (preços, produtos, pacotes, estorno); **você** decide com o site e com orientação jurídica quando abrir? **(recomendado)**

- **Q25** **Dashboard** = painel de **pendências com atalhos** no Início (e selos no menu no nível 2), e **sem a Melhoria** o Início mostra só os contadores de hoje? **(recomendado)** Ou você tinha outra ideia de "dashboard" (por exemplo, uma tela só com números de coleção e combate)?
- **Q26** **Quick sell v1** = **desmontar com 1 clique** (repetida segura; **segurar o botão** em Rara+ e na última cópia), e a **venda no mercado** só no M3? **(recomendado)** Ou você quis dizer vender **no mercado** já (não existe)?
- **Q27** **Quick leilão** **reservado ao M3**, entra no catálogo como **"em breve"**, só com preço e prazo sugeridos e **sem mudar taxa nem prioridade**? **(recomendado)**
- **Q28** **Quick reparar** = o "reparar de qualquer tela" (1 item por clique) e **Quick fundir** = 1 par por clique, **separados** do Reparar tudo e do Fundir em lote? **(recomendado)**
- **Q29** Ler **"quick leião"** como **quick leilão** (a mensagem veio com a palavra cortada)? **(confirme)**

- **Q30** **"Sim, tenho certeza"** em **grupos** (compras com Pontos, reparos, fusões, queimas sugeridas, desmontar Comum repetida), **sem nunca** remover a confirmação de excluir deck, nick, defesa, Rara+, última cópia e **qualquer compra com Marizetes**? **(recomendado)**
- **Q31** **Reparo automático** do deck em uso, **opt-in**, com reserva mínima de Fragmentos e teto por dia? **(recomendado)**
- **Q32** **Adaptar do Farm RPG** só a **conveniência** (quick, "tenho certeza", lote, painel, selos, capacidade, roleta rápida) e **rejeitar** as de ganho (XP, preço, velocidade, "chance de não gastar", juros, bônus da roleta) e a moeda negociável? **(recomendado)**
- **Q33** **Decks**: o jogador **começa com 1**; cada deck a mais **se compra**, com **Marizete (1 por deck)** ou **Fragmentos (preço crescente: ~300, ~600, ~1.000 e ~1.500 dali em diante)**, até **10**; excluir um deck libera a vaga? **(recomendado)** Contas que já têm decks mantêm todos. O 1º deck é sempre de graça.
- **Q34** **Melhoria da semana** (−20% em Fragmentos, anunciada nos Avisos) e **Melhorias de marco** (ganhas ao fechar um circuito, não compráveis)? **(recomendado como opcional; entram depois da F2)**

- **Q35** **"O que mudou no último patch"** no Início, vindo de um **arquivo versionado** (`data/patch_notes.json`) que eu **redijo** a cada pacote e você aprova, com "ver todos" e o selo "novo desde a sua última visita"? **(recomendado)**
  A **primeira entrada sai já no `DEV-r4`**. As mudanças de economia sempre entram com antes e depois.

## 7. Estado
- Aprovado r9; **sem BLOCKING**. Todas as perguntas (Q1 a Q35) respondidas com as recomendadas; faltam só as decisões de **números** que as simulações vão fechar. DEPENDÊNCIAS EXTERNAS: o caminho dos Marizetes (assinatura 3 e 6 meses, Melhorias) espera a carteira ligada e os produtos novos na Central; os **pacotes de Marizetes** são do site (pagamento, estorno e regras). DEFERRED: canal geral do chat, cartas especiais de evento no baú, missões.
- Checkpoint antes de executar: aprovação do dono. **Nenhuma linha de código ou de dados foi mexida por este plano.**
- Relação com outros planos: reordena as frentes de UX do PLANO-022 (U0, Guia, restos da U3; **põe atrás das Melhorias** o que a U3 e o B-001 entregaram); **resolve a pendência do sumidouro de Fragmentos** do ECON-r12; **revisa o PLAN-003 §4.4 e o PLAN-007** (Melhorias de conveniência compráveis com Marizetes); **antecipa** o B-005 (perfil) e parte do que o PLAN-019 adiou (amigos e chat); mexe em regra de raridade
  do **PLAN-003** e na escada do **SPEC-DOTA86-005**, o que exige a sua aprovação por serem canon.
