---
id: PLAN-DOTA86-022
title: Arte completa no site (Dota86-arte-completa.zip) e auditoria de UX/UI e cadência, tela por tela
status: APROVADO r1 (2026-12-02, "recomendações aprovadas": Q1–Q7 como recomendado). Feitas A1, A2, U1, A3 (parcial), U2, U3, U4 (U4-ajustes-das-telas), E0 e E1 (ECON-r11: a Forja não é a alavanca; o preço do reparo é; ECON-r12: preço do reparo 5 → 4 APLICADO em 2026-12-02, sem commit) (U3-reparo-e-forja; falta o que está
  listado em "Não feito desta frente") e o adendo §9 inteiro (N1, N2 e N3; evidências ART-r1, ART-r2, N1-nick, N2-excluir-deck e N3-dota86plus-no-menu, sem commit; Q8 a Q10 aprovadas). Próximas: U0, A4 (verso da carta e FX-RUNAS), pacote rasgando (Q3), U3 (Oficina
  R1–R3, Início, Decks, PvE), E0/E1 (R4 em simulação), A5.
sequência: o PLAN-DOTA86-024 (2026-12-02, APROVADO, em vault/canon) reordena as frentes de UX que faltam (U0, Guia, restos da U3) e acrescenta Início com avisos, Coleção em 2 modos, Loja baú × pacote, Roleta, Perfil, Amigos e Chat
base: PLAN-DOTA86-018 (prompts de imagem, §3–§8), PLAN-DOTA86-008 (UI/UX), PLAN-DOTA86-005 (Forja), PLAN-DOTA86-003 (economia),
  bíblia visual r7, evidências DUR-r3, ECON-r10
papéis consultados (execução sequencial no mesmo assistente, não revisão independente): Atena (plano), Prometeus (prontidão
  dos assets), Miyazaki (integração e fluxo de jogo), Indiano (código e contratos da web)
---

# PLAN-DOTA86-022

Pedido (2026-12-01): "elabore um plano com suas recomendações para colocar as novas imagens do
`Dota86-arte-completa.zip`; passe página por página verificando UX/UI e o fluxo de cada função, a cadência e opções de
recuperar/forjar itens mais fáceis". Pedido adicional: **menus como o Guia só fecham no X; devem fechar ao clicar fora**.

## 0. O que foi feito para este plano (e o que não foi)

- Zip aberto numa pasta nova no scratchpad (nada executado, nada no projeto). 101 arquivos, 53 MB.
- Site local (Docker já no ar) percorrido no navegador do app com duas contas de teste criadas no banco **local**:
  `atena_auditoria1` (conta nova) e `atena_auditoria2` (conta desgastada, via `dev_worn_account`). Vistas: Início, Loja (inclusive
  abrir o baú 1), Coleção, Decks, Oficina (Forja), Jogar PvE, Arena PvP, Conquistas, Pedir personagem, DOTA86+ e Marizetes. Código
  lido: `main.jsx`, `Shop.jsx`, `CombatShop.jsx`, `art.js`, `ui.jsx` (CardPicker), `guide.css`, `economy.py`.
- **Não auditado ainda** (entra na etapa U0): Partidas, Modo playtester, Bíblia visual, tela de login com arte, replay,
  Oficina > Fusão/Reparo/Treino em uso, e todas as telas no celular (390 px). A janela do navegador do app tinha ~800 px, então o
  que digo de telas largas (≥ 1600 px) vem do CSS, não de captura.
- Código e dados do projeto não foram alterados. Só este arquivo foi criado.

---

## 1. Arte: o que veio no zip

| Pasta | Conteúdo | Situação |
|---|---|---|
| `web/public/art/own/` | 36 WebP (1x e 2x) + `MANIFEST.md`: baú fechado/entreaberto/aberto, pacote (envelope 01 e estojo 02 r3), moeda 01/02, cristal 01/02, vinheta 01/02, faíscas (comum e maior raridade), raios 03, poeira 03, **atlas de luz de abertura** (5×4, 17 quadros úteis, 25 fps), cenários **Altar 01** e **Entrada 01** (2560×1440) | pronto para integrar; "teste em jogo pendente" em tudo |
| `art/prompts/` | 13 fichas (prompt, referência, geração, escolhida) | o projeto tem 3 arquivos aqui; `BAU-BASE-fechado.md` difere (a do zip é a versão com o registro da geração) |
| `art/raw/` | PNGs brutos, pranchas de comparação, GIFs de prévia | **fora do git** (`.gitignore` já cobre); só guardar |
| `referencias/` | `_estilo.md`, `BAU-BASE-fechado.md`, `dota86.md` | parece duplicata de `art/prompts/`; conferir com `diff` antes de decidir |

Pesos (orçamento do PLAN-018 §7): baú 169 KB para os 3 estados em 1x+2x (limite 80 KB por estado: ok), efeitos 40 KB (ok), cena
252 KB cada (limite 250 KB: **no limite**), abertura completa ≈ 461 KB com altar (limite 600 KB: ok). Os cenários são PNG de
1672×941 **ampliados** para 2560×1440; em tela grande vão ficar macios (aceitável para fundo escuro e desfocado).

### 1.1 Lacunas em relação ao PLAN-018 (o que o zip não traz)

| Id do plano | Estado | Recomendação |
|---|---|---|
| VERSO da carta (P1) | **não veio**; segue CSS (listras + "86") | gerar; é o que aparece no leque antes de virar |
| FX-RUNAS (P1) | há 2 brutos e uma prévia GIF, **sem WebP final** | escolher uma e empacotar (Épica/Lendária) |
| PACOTE metade de cima/baixo e tira rasgada | **não veio**; só o pacote inteiro | rasgar com `clip-path` em borda irregular sobre a imagem inteira (sem gerar nada novo); metades geradas ficam como melhoria |
| BAU-PLACA, BAU-INICIAL | não vieram | placa: glifo do sprite por cima do baú; inicial: **tingir com CSS** na cor `--brasa` (sem imagem nova) |
| ILU-VAZIO (baú vazio, bigorna fria, estante vazia) | veio outra coisa: `VINHETA-BASE` é um **canto/ferragem de moldura** | usar como canto de painel destaque; estados vazios continuam com o ícone SVG até gerar |
| `tools/art_pack.py` e sha256 no manifesto | **não existe**; o manifesto foi escrito à mão, sem hash | script curto (hash + dimensões + peso), sem Pillow |

---

## 2. Onde cada imagem entra (recomendação)

| Imagem | Onde | Como |
|---|---|---|
| Baú fechado | Loja: cartões "Baús", "Pacote inicial" e "Baús temáticos"; abertura | ilustração no topo do cartão (96–128 px), no lugar do texto puro |
| Baú entreaberto → aberto + atlas de luz | **abertura do baú** | tempos do próprio manifesto: entreaberto 280 ms, luz a partir de 320 ms, aberto 480 ms, luz sai em 1.000 ms; mesma posição e escala; `mix-blend-mode: screen` tingido pelo token da **maior raridade** que saiu |
| Faíscas comum/maior raridade, raios, poeira | abertura e viradas | comum: 1 leque; Rara+: raios; Épica/Lendária: faíscas amplas; tudo pulável, 1 clarão por carta, ≤ 3/s |
| Cenário Altar | fundo da abertura | em tela cheia **por cima** da Loja (ver §3, Loja) |
| Cenário Entrada | tela de login e convite do primeiro acesso | fundo do `<Login>`; centro já é "vazio" para a UI |
| Pacote (estojo 02 r3) | carta avulsa e "Abrir o pacote inicial" | sobe do baú; rasgo por clip-path |
| Moeda | resumo da abertura, cartões da Loja, estados vazios | ilustração de 96 px; o **ícone de 20 px do topo continua SVG** (bíblia §5) |
| Cristal | cabeçalho da Oficina, resumo do desmontar | idem |
| Vinheta (canto) | painéis de destaque (Pacote inicial, Próximo desafio, abertura) | 4 cantos por CSS, uma imagem espelhada |
| Verso da carta | leque da abertura, álbum | **depende de gerar** (lacuna) |

Regras mantidas do PLAN-018: nenhuma imagem com texto/logo/figura; cor de raridade só pelo token; movimento reduzido = aparece
direto com `aria-live`; carregar a arte **só ao entrar na Loja/Login** (lazy); contraste do texto sobre a cena ≥ 4,5:1.

### 2.1 Etapas de arte (cada uma com checkpoint)

| Etapa | Entrega | Pronto quando |
|---|---|---|
| A0 | decisões Q2–Q4 | respondidas |
| A1 | **higiene do repositório**: copiar `web/public/art/own/` (+ renomear `teste-b003/` para o nome final depois da escolha), unir `art/prompts/` sem apagar `README.md`/`_estilo.md`, manifesto com sha256 por script, confirmar que `package_prod.py`/Dockerfile.web levam `art/own` para o pacote (a arte oficial vai em tar à parte) | `git status` mostra só arte nossa; `art/raw/` segue ignorado |
| A2 | componentes: `OwnArt` (URLs 1x/2x), `ChestOpening` (sobreposição com a sequência do manifesto, atlas por `steps()`), tinta por raridade, movimento reduzido | `npm run test:*` verde, build ok |
| A3 | aplicar nas telas da tabela acima (Loja, Login, Oficina, resumo) | capturas 1440 e 390 px, com e sem movimento reduzido |
| A4 | gerar e empacotar o que falta (VERSO, FX-RUNAS; opcional ILU-VAZIO) | prompts em `art/prompts/` aprovados antes de gerar |
| A5 | evidência `ART-r1` (capturas, pesos, contraste via `tools/ui_checks.py`), bíblia r10 em `vault/drafts/` | dono aprova no navegador |

---

## 3. Auditoria tela a tela

Legenda: **Achado** (visto), **Sugestão**. Prioridade P1 (atrapalha o fluxo), P2 (melhora), P3 (acabamento).

### Global
- **P1 · Guia só fecha no X** (pedido do dono). O fundo de fechar (`.guide-backdrop`) só existe em `max-width: 1599px`
  (`guide.css`); a partir de 1600 px o Guia empurra a página e **não há como fechar clicando fora**. O `CardPicker` (`<dialog>`,
  `ui.jsx`) também só fecha pelo X e por Esc. O menu lateral do celular já fecha pelo fundo.
  Sugestão: **todo painel flutuante fecha ao clicar fora e com Esc**: Guia (todas as larguras; com tutorial ativo não fecha),
  `CardPicker` (clique no `::backdrop`), e verificar o modal de confirmação e os detalhes de carta. Um hook único
  (`useDismissOutside`) em `ui.jsx`. Em ≥ 1600 px, fechar o Guia ao clicar na página pode atrapalhar quem segue as tarefas
  olhando a página; ver Q5.
- P2 · Toasts e contadores do topo: "Baú grátis 0/1" é link para a Loja; "Partidas cheias" não leva a nada. Sugestão: levar ao PvE.

### Início
- **P1 · Dois chamados na conta nova** (convite do Guia + "Abrir o pacote inicial"): a ordem está certa, mas o convite
  ("Mostrar / Agora não") vem acima do botão do pacote que é a ação real. Sugestão: o pacote primeiro; o Guia vira linha secundária.
- **P1 · Desgaste só aparece no fim da página** ("Seus decks … 21 itens desgastados · Reparar tudo"). Quem clica em "Desafiar"
  não vê. Sugestão: aviso no cartão "Próximo desafio" ("21 itens desgastados · Reparar tudo · 310 Fragmentos").
- P2 · "Tarefas do dia" são só contadores. Sugestão: cada linha com a ação (Baú grátis → Loja, Forja → Oficina) e a
  hora em que reiniciam.

### Loja
- **P1 · A abertura acontece abaixo da dobra.** Testado: clicar "Abrir o baú 1" não mostra nada na tela; as cartas ficam no fim
  da página, depois dos três cartões. O momento principal do jogo passa despercebido. Sugestão: abertura em sobreposição de tela
  cheia sobre o Altar (§2), com Pular; ao fechar, volta ao ponto de onde saiu.
- **P1 · "Abrir os 5" despeja as 35 cartas de uma vez** (e "Abrir 2 baús grátis" idem). Sem cadência. Sugestão: fila baú a baú
  ("Baú 2 de 5 · Próximo"), com resumo final; "Pular tudo" leva ao resumo.
- P2 · A página é só texto: sem ilustração de baú, sem preço no próprio botão de comprar baú temático (o preço só aparece na
  confirmação). Sugestão: ilustração + preço no botão.
- P2 · "Sorte acumulada" dentro do texto cinza; é a informação que mais motiva abrir mais um baú. Sugestão: barra de progresso.

### Coleção
- P2 · O botão vermelho "Desmontar cartas" tem o melhor lugar da barra, ao lado da busca; é a ação destrutiva. Sugestão: modo
  de seleção ("Selecionar") em vez de um botão de destaque.
- P2 · Aba "Todas" mistura 208 cartas, 170+ "não descobertas" iguais. Sugestão: "Só as minhas" como padrão; as ocultas
  ficam na contagem e no filtro.
- P3 · Cartas com durabilidade baixa não têm atalho para reparar. Sugestão: chip "Desgastadas" (como "Travadas").

### Decks
- P2 · Página longa e densa: cinco pistas, cada uma com três listas e botões ↑ ↓ × por item. "Preencher com a coleção" já
  ajuda. Sugestão: "Preencher só os itens" por pista e destaque dos avisos "não chega".
- P3 · Arrastar (⋮⋮) e setas coexistem; em teclado as setas bastam. Manter.

### Oficina (ver §4 para recuperar e forjar)
- **P1 · Reparo não tem "Reparar tudo"** (existe só no Início), nem "Reparar o que couber nos Fragmentos". Com 21 itens são 21
  cliques.
- **P1 · Queimar é um seletor por carta**; não há sugestão do que vale queimar (cópias forjadas sem uso, repetidas Comum).
- P2 · Forja: 12 linhas iguais com o mesmo botão grande; depois do 1º uso do dia todos os botões ficam desabilitados sem dizer
  "volta amanhã às…". Sugestão: ordenar por "falta no deck / está desgastado" e mostrar o reinício.
- P2 · Treino: três botões por pro; não há "treinar os 5 do deck".

### Jogar PvE
- Bom: "Desafiar" no topo, etapa e recompensa à vista.
- P2 · Circuitos concluídos ocupam meia tela (Amador 5/5). Sugestão: recolher concluídos.
- P2 · Na conta de teste a etapa 6 tem bot **883 contra 772**: o "poder" explica pouco ("é um sinal"). Sugestão: link
  "Como subir o poder" (Treino, itens, fusão). Validar com conta de jogo real antes de mexer em números (PVE-r6).
- P2 · Depois da 10ª partida cheia a recompensa cai para 25 %: mostrar a recompensa prevista **antes** de Desafiar.

### Arena PvP
- P2 · Três painéis competindo (patente vazia, defesa, desafiar) quando não há defesa. Sugestão: com defesa ausente, "Definir
  como defesa" primeiro e "Desafiar" abaixo; o ranking recolhido até a 1ª partida.

### Conquistas
- P2 · 36 linhas em lista única. Sugestão: ordenar por "mais perto de desbloquear" e filtro "Próximas".

### Pedir personagem
- Simples e claro. P3: o formulário tem três campos soltos; mostrar um exemplo preenchido no placeholder.

### DOTA86+ e Marizetes
- P2 · "A compra com Marizetes ainda não está ligada neste ambiente" é ruído para o testador. Sugestão: esconder a carteira
  enquanto o site central não entrega (PLAN-021) e deixar só a tabela de comparação.

---

## 4. Cadência e recuperação/forja mais fáceis

### 4.1 Cadência hoje (do código e das evidências)
- Dia 1: 5 baús do pacote + kit de 160 Pontos e 10 Fragmentos; depois **1 baú grátis/dia**, até 5 comprados (60 Pontos), 10
  partidas cheias (30 Pontos na vitória, 4 Fragmentos), Forja 1/dia (VIP 2), Treino até 500 XP por pro.
- Fragmentos vêm de desmontar (10/30/90/270), de vitórias (4 + 2 por trono) e do PvE. Reparo custa **5 Fragmentos por ponto**; a
  fusão custa 10/30/90 e a queima é "a via barata".
- A simulação diz que o reparo por partida é estável (DUR-r3, ±5 %). Mas na conta desgastada de teste o reparo do deck inteiro
  (21 itens) custa **310 Fragmentos, perto de oito dias do máximo que uma conta gratuita ganha por vitórias**. Isso é um estado
  extremo de teste; o que importa é o valor **por partida real**: extrair `repair_frag_spent ÷ partidas` do ECON-r7 antes de
  decidir (etapa E0).

### 4.2 Propostas (da mais segura para a mais mexida)

| Id | Proposta | Muda economia? | Recomendação |
|---|---|---|---|
| R1 | **Reparar tudo** e **Reparar o que couber** na Oficina; aviso de desgaste no Início, no cartão do próximo desafio e em Decks; atalho "Desgastadas" na Coleção | não (só UI; o endpoint de reparo do deck já existe) | **fazer** |
| R2 | **Reparo grátis do dia em um fluxo**: forjar a cópia Comum e já queimá-la no item gasto escolhido (hoje são duas telas e um seletor). Usa só regras existentes (Forja grátis + queima) | não | **fazer** |
| R3 | Queima assistida: sugerir primeiro cópias forjadas e repetidas Comuns fora do deck, mostrando "doa X → fica Y/Z" e um botão "Queimar sugeridas" | não | **fazer** |
| R4 | **Forja acumulativa** (guardar até 3 forjas de dias sem jogar) ou limite 1 → 2 para todos | **sim**: mexe em E2/E3/E6 (a Forja grátis só economiza reparo, PLAN-005) | simular antes (ECON-r11); só depois decidir |
| R5 | Cadência do pacote/baú: fila baú a baú, barra da Sorte acumulada, aviso de reinício das tarefas do dia | não | **fazer** (junto da arte da abertura) |

Regra de ouro mantida: economia e limites são canon; **R4 só entra depois do simulador** (`tools/economy_sim.py`, E2–E6, E5 pela
regra de média das 3 seeds) e da aprovação do dono.

---

## 5. Execução (por plano e por etapa, conforme `add.yaml`)

| Frente | Etapas | Depende de |
|---|---|---|
| **Arte** | A0 → A1 → A2 → A3 → A4 → A5 (§2.1) | Q1–Q4 |
| **UX** | U0 (completar a auditoria: Partidas, Playtest, Bíblia, Login, 390 px, Fusão/Reparo/Treino em uso) → U1 (Guia e painéis fecham ao clicar fora) → U2 (Loja: abertura em sobreposição e fila) → U3 (Oficina R1–R3; Início; Decks; PvE) → U4 (demais P2/P3) | Q5, Q6 |
| **Economia** | E0 (medir reparo real) → E1 (R4 em simulação) | Q6 |
| **Conta e decks** (adendo, §9) | N1 (nick do jogador) → N2 (excluir deck salvo) → N3 (DOTA86+ no menu) | Q8–Q10 |
| **Fechamento** | evidência `ART-r1` e `UX-r1`, Manual e Guia atualizados (tarefas e `HELP_PLACES`), `docker compose run --rm api python manage.py test game` e `npm run test:*` | tudo |

Cada etapa termina com testes e captura. **Nenhum commit, merge, push ou publicação** sem a sua autorização por rodada; o pacote
do `dota86-dev` (arte nova na Loja) só com a sua janela e uma nova rodada `DEV-r4`. Sem dependência nova (o `art_pack` usa a
biblioteca padrão).

## 6. Riscos
- **Licença/uso comercial** da imagem gerada ("ImageGen integrado" no manifesto): confirmar os termos antes de levar ao
  dota86-dev ou a qualquer lugar público (o PLAN-018 já pedia isso no Q5, que ficou em aberto).
- **Sensibilidade a luz**: o atlas de luz e os raios precisam respeitar ≤ 3 clarões/s e movimento reduzido (WCAG 2.3.1).
- **Peso e carregamento**: a abertura tem de ficar ≤ 600 KB e carregar só ao entrar na Loja.
- **Cenário ampliado**: imagem de 1672 px esticada; verificar nitidez em tela grande.
- **Guia fechando ao clicar fora** pode atrapalhar o acompanhamento de tarefas em telas largas (Q5).

## 7. Perguntas

- **Q1** Fazer em duas frentes separadas (Arte primeiro, depois UX) em vez de tudo junto? **(recomendado)**
- **Q2** Qual variante usar? Recomendo **estojo 02 r3** (pacote; combina com a paleta escura), **moeda 01** e **cristal 01** (silhuetas
  simples a 96 px). Trocar depois é só mudar a URL.
- **Q3** Rasgar o pacote com `clip-path` na imagem inteira (sem gerar nada novo)? **(recomendado)** Ou gerar as metades.
- **Q4** Gerar já o **VERSO da carta** e escolher o **FX-RUNAS**; deixar BAU-INICIAL (tintura CSS) e ILU-VAZIO para depois?
  **(recomendado)**
- **Q5** Guia: fechar ao clicar fora **em todas as larguras**, com Esc, e sem fechar durante tutorial **(recomendado)**; ou só
  abaixo de 1600 px, com um botão "fixar" nas telas largas.
- **Q6** Recuperar/forjar: entram R1, R2, R3 e R5 agora (só UI) e R4 vai para simulação antes? **(recomendado)**
- **Q7** Confirmar os termos de uso comercial do gerador antes de publicar no dota86-dev? **(recomendado)**

## 8. Estado
- Rascunho; sem BLOCKING. Pendências RESOLVABLE: Q1–Q7. DEFERRED: Patrocínio e Coringa (PLAN-019), carteira (PLAN-021).
- Checkpoint antes de executar: aprovação do dono ("recomendações aprovadas" vale para Q1–Q7 como recomendadas).
- Contas de teste criadas no banco local: `atena_auditoria1`, `atena_auditoria2` (apagáveis; só local).

---

## 9. Adendo (2026-12-02): três pedidos do dono

Pedidos: (1) "No rank está aparecendo Jogador 3 e Jogador 4. No início está aparecendo 'Olá, usuario@email.com'; em ambos os
casos deveria ser o nick do jogador." (2) "Deve ser possível excluir um deck salvo." (3) "Apresentar no menu esquerdo a informação
quando o usuário é Dota86+." Verificado no código; nada implementado.

### N1 · Nick do jogador (P1: privacidade e identidade)

**Achados**
- `GET /api/me` devolve `request.user.email` como `username` para conta Marizverso (`api/game/views.py`, função `me`). Esse campo
  aparece em **"Olá, …" no Início** e em **"Sair (…)" no rodapé do menu**: o e-mail do jogador fica à vista (e em captura de tela).
  A Coleção também usa `me.username` como chave do "já vi" no `localStorage`, então o e-mail vai parar no navegador.
- O nome público do ranking, da Arena e das defesas é `display_name()` (`api/game/pvp.py`): para conta Marizverso (usuário interno
  `mz_…`) devolve **"Jogador {id}"**. A regra foi feita para o e-mail nunca aparecer, mas não existe um nick.
- A federação (`federation.py`) só lê `sub`, `email` e `email_verified`; **não pede nem recebe apelido**. O modelo `Player` não tem
  campo de nick. Logo, a solução não depende só da tela.

**Recomendação** (nick pertence ao jogo; o e-mail nunca sai do servidor)
1. Campo `Player.nick` (3 a 16 caracteres; letras, números, `_` e `-`; **único sem diferenciar maiúsculas**; sem formato de e-mail,
   sem "Jogador N", sem palavras de uma lista de bloqueio curta; migração nova, aditiva).
2. **Primeiro acesso**: a conta Marizverso sem nick vê uma tela/modal "Escolha seu nick" antes do Início (com sugestão a partir
   do usuário do e-mail só **no cliente**, nunca gravada sem confirmação). Contas de dev usam o próprio login como nick.
3. **Troca** na página "DOTA86+ e Marizetes" ou num cartão "Conta" no menu: 1 troca a cada 30 dias, histórico no admin (anti-abuso).
4. `me.username` passa a ser o nick (e `me.email` deixa de existir no JSON); `display_name()` usa o nick (fallback transitório
   "Jogador N" só enquanto não houver nick); Início, rodapé do menu, ranking, desafios, defesas, replays e conquistas leem o nick.
5. Chave do `localStorage` da Coleção passa a usar o id do jogador, não o nome.
6. Se o site central passar a mandar um apelido (`preferred_username` ou similar), vira **sugestão** no passo 2, nunca o nick
   final automaticamente (pedir na passagem do site, SPEC-DOTA86-006, como melhoria opcional).

**Critério de aceite**: nenhum e-mail em nenhuma resposta `/api/*` nem na tela; ranking e Arena mostram nicks; dois jogadores
não têm o mesmo nick; testes de API para unicidade, validação, troca limitada e ausência de e-mail.

### N2 · Excluir um deck salvo (P1)

**Achados**: não existe exclusão de deck de jogador. A API só tem `DELETE` para o deck do sandbox do playtester
(`playtest_deck`). Em `Decks.jsx` há "Novo deck" e "Salvar", sem excluir. `Match.deck` e a defesa do PvP usam `Deck` com
`on_delete=SET_NULL` e a defesa é um **retrato congelado** (`snapshot.py`), então apagar um deck não quebra histórico nem defesa.
O Guia deriva "montar deck" de `p.decks.exists()` (`guide.py`) e a trava do PvE vem da **conquista** "Primeiro deck", que não
se desfaz.

**Recomendação**
- `DELETE /api/decks/<id>` (só do dono), devolvendo as cartas ao "fora de deck" (o estado `in_deck` é calculado dos decks).
- Botão **"Excluir deck"** (estilo destrutivo, fora do caminho do "Salvar") com **confirmação** que diz o nome, "as cartas
  voltam para a coleção" e "partidas antigas continuam no histórico"; nome do deck de defesa avisa que **a defesa do PvP
  continua como está** (retrato) e sugere definir outra.
- Último deck: **permitido**; a tela de Decks cai no estado vazio ("Montar meu primeiro time") e o PvE avisa "precisa de um
  deck", sem destravar nem travar nada (a conquista fica).
- Limite de segurança: não apagar enquanto houver **partida PvE/PvP em andamento** com o deck (não existe hoje; só conferir).
- Tarefas do Guia que dependem de "ter deck" devem mostrar "Feita" pela conquista, não pela existência do deck, para não
  "desfazer" tarefa ao excluir (a conferir em `guide.py`: `draft-deck` usa `p.decks.exists()`).

**Critério de aceite**: excluir, cancelar na confirmação, excluir o último, excluir o deck de defesa; testes de API (dono,
outro jogador, deck inexistente) e `npm run test:*`; `tools/ui_checks.py` cobre o botão.

### N3 · DOTA86+ no menu esquerdo (P2)

**Achados**: hoje a assinatura aparece só no **topo** (selo "DOTA86+" na barra) e no item "DOTA86+ e Marizetes", que é igual
para assinante e não assinante. `/api/me` já traz `vip` e `subscriber_until`.

**Recomendação**: no menu lateral, abaixo do nick, um **cartão de conta**: assinante → coroa + "DOTA86+ ativo" + validade
("até 12/01 · 41 dias", ou "cortesia · 2 dias"); não assinante → "Plano gratuito" + link "Conhecer o DOTA86+". O item do menu
passa a se chamar **"DOTA86+"** quando assinante (com a coroa em ouro) e mantém "DOTA86+ e Marizetes" para quem ainda não é.
Aviso de **validade perto de vencer** (3 dias) com botão para renovar (só quando a compra com Marizetes estiver ligada;
PLAN-021). Sem cor de raridade: ouro é o token da assinatura/seleção (bíblia §2).

**Critério de aceite**: capturas 1440 e 390 px (o menu vira gaveta no celular; o cartão cabe), contraste ≥ 4,5:1, leitor de tela
anuncia "Assinante DOTA86+, até …".

### Ordem e perguntas

Ordem sugerida: **N1 primeiro** (corrige exposição de e-mail e valor de ranking), depois N2 e N3, todos antes da U3 por serem
pequenos e visíveis. N1 e N2 tocam a API e criam uma migração (N1); nada de dependência nova.

- **Q8** Nick do jogador próprio do jogo, escolhido no 1º acesso, único, troca a cada 30 dias, e o e-mail sai de toda
  resposta da API? **(recomendado)** Alternativa: pedir o apelido ao site central e esperar a resposta dele.
- **Q9** Excluir deck liberado também para o **último deck** e para o deck da **defesa do PvP**, com confirmação clara?
  **(recomendado)** Alternativa: bloquear a exclusão desses dois casos.
- **Q10** Cartão "DOTA86+" no menu com validade e aviso a 3 dias do vencimento? **(recomendado)**
