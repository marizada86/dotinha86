---
id: VISUAL-DOTA86-001
title: Bíblia visual do Dota86
status: APROVADO r12; r13 PROPOSTA aguardando o dono ver no navegador (2026-12-02; r13: troféu, cadeado e resultado da fusão, PLAN-DOTA86-031 B-004; r12: item de menu com número e ponto, PLAN-DOTA86-032; r11: vitrine de produto, seletor de quantidade, aviso de esgotado e barra de ação da abertura, PLAN-DOTA86-028; r10: medalhas oficiais das patentes com chave, PLAN-DOTA86-029; r9: foto original dos pros só em testes, decisão do dono, CARD-r5; r2: ressalva da arte oficial com chave, PLAN-DOTA86-009; r3: universal, fundo do pro e barra de XP, CARD-r2; r4: Holofote e Balão de guia, PLAN-DOTA86-010; r5: §2.5 em matriz cor × fundo, UI-r7, COORD-DOTA86-001 D11; r6: Título da conta e Cartão de conquista, PLAN-DOTA86-013; r7: Lateral do Guia e Painel de trava, UI-guia-lateral-e-travas; r8: arte de pro e logo/cores originais de time, PLAN-DOTA86-015)
date: 2026-12-01
used_by: PLAN-DOTA86-008 (plano de UI/UX) e toda tela nova (M2, M3, M4)
---

# Bíblia visual do Dota86

Referência padrão para qualquer tela, carta, ícone ou animação do Dota86. Quando uma tela nova não souber
"como deve parecer", a resposta está aqui. Quando esta bíblia não responder, a decisão nova entra nela.

## 1. Essência

**"Pedra, ouro e três fases."** O Dota86 é um jogo de cartas sobre uma partida de Dota: cinco lanes, três fases,
torres que caem até o trono. A interface deve parecer **um tabuleiro antigo de pedra entalhada**, iluminado
por ouro e pelas cores dos atributos. Sombrio, mas legível; épico, mas rápido.

### 1.1 Cinco princípios

1. **A lane é a unidade.** Tudo que é time se mostra como 5 posições lado a lado (Pos 1 a Pos 5), na mesma ordem
   em todas as telas: deck, confronto, replay, perfil de bot.
2. **O tempo tem três atos.** Early, Mid e Late aparecem sempre na mesma ordem, com o mesmo marcador
   (1, 2 e 3 torres). Números de herói vêm sempre em trio: early · mid · late.
3. **Você à esquerda, adversário à direita.** Verde para o seu lado, vermelho para o adversário. A barra de push
   anda da sua base (esquerda) para o trono inimigo (direita).
4. **Raridade se vê de longe, mas não grita.** Moldura, gema e brilho mudam com a raridade; só a Lendária tem
   movimento.
5. **Cada cor tem um significado por contexto.** Se uma cor já quer dizer algo, ela não decora outra coisa.

### 1.2 O que é de Dota e o que é nosso (limite de propriedade intelectual)

| Pode usar (convenções do gênero e do jogo) | Não usar (ativos e marcas da Valve e de terceiros) |
|---|---|
| Cinco posições, lanes, torres T1/T2/T3, high ground, trono, fases early/mid/late, ouro, farm, push | Logo, tipografia ou interface do Dota 2; nomes "Radiant" e "Dire" e seus emblemas |
| Três atributos com a convenção vermelho / verde / azul | Retratos, ícones de herói e de item, minimapa, Aegis ou qualquer arte oficial (**exceção r2**: imagens de herói e item atrás da chave `DOTA86_ART=official`, ver abaixo) |
| Nomes reais de heróis, itens e pros (decisão do dono, revisão de IP adiada) | Fotos, avatares ou retratos de pros fora dos testes (**exceção r9**, abaixo; sem a chave, pro é o jogador genérico da §6.6) |
| Clima de fantasia sombria e materiais (pedra, metal, ouro) | Copiar telas, molduras ou layouts específicos do cliente do Dota 2 |

**Exceção r2 (PLAN-DOTA86-009, 2026-11-30):** com `DOTA86_ART=official`, cartas de **herói e item** podem usar as
imagens públicas do Dota 2 (OpenDota + CDN da Steam), baixadas por `tools/art_fetch.py` para pasta fora do git,
com o tratamento da §6.6. A chave fica **ligada só em desenvolvimento e playtest fechado** e **desligada no beta
aberto** até a revisão de IP.

**Times (r8, PLAN-DOTA86-015, decisão do dono 2026-12-01):** logo original do time atrás da mesma chave (baixado por
`tools/art_fetch.py` para a mesma pasta fora do git) e as **cores originais** no catálogo, que valem com a chave ligada
ou desligada.

**Pros (r9, decisão do dono 2026-12-01: "vamos usar a foto original enquanto estivermos em testes"):** a carta de pro
usa a **foto original do jogador** (foto do infobox da Liquipedia, miniatura de 480 px) atrás da mesma chave, baixada
por `tools/art_fetch.py` para a pasta fora do git. Vale **só enquanto o jogo estiver em testes** (desenvolvimento e
playtest fechado); antes de qualquer lançamento aberto, a foto sai e volta o jogador genérico. Sem a chave ou sem a
foto, a carta mostra o jogador genérico (§6.6). Enquadramento: `photo_focus` no seed (altura do rosto, conferida à mão).

**Patentes (r10, PLAN-DOTA86-029, aprovado pelo dono em 2026-12-02):** a Ranked mostra a **medalha oficial** do Dota 2
(e, a partir da M5.3, as estrelas) atrás da mesma chave, extraída da instalação local do jogo por `tools/rank_art.py`
para a pasta fora do git. Sem recolorir nem redesenhar; o nome da patente vai sempre em texto ao lado (96 px no cartão,
32 px na tabela). Sem a chave ou sem o arquivo: ícone de coroa e nome. Só enquanto o jogo estiver em testes.

Aviso fixo (rodapé e tela de entrada): *"Dota86 é um fan game sem afiliação com a Valve. Dota 2 é marca da Valve
Corporation."* Com a chave ligada, acrescentar: *"Imagens de heróis, itens e medalhas de patente © Valve Corporation. Logos de times © das respectivas organizações."*

## 2. Cor

### 2.1 Neutros: pedra

| Token | Hex | Uso |
|---|---|---|
| `--pedra-950` | `#0d0e10` | fundo da página |
| `--pedra-900` | `#14161a` | barra lateral, topo, fundo de modal |
| `--pedra-800` | `#1c1f24` | painel |
| `--pedra-700` | `#252930` | painel elevado, campo de formulário, carta Comum |
| `--pedra-600` | `#343942` | linhas e bordas |
| `--pedra-500` | `#4a505a` | borda em foco suave, divisores fortes |
| `--texto` | `#ece4d4` | texto principal (pergaminho, nunca branco puro) |
| `--texto-2` | `#a69f93` | texto secundário, rótulos |

### 2.2 Cores de significado

| Token | Hex | Significado (único) |
|---|---|---|
| `--luz` | `#4caf63` | **seu lado**, ação principal (Jogar, Desafiar, Confirmar), vitória, sucesso |
| `--sombra` | `#e8654d` | **adversário**, derrota, erro, ação destrutiva |
| `--ouro` | `#e6b450` | **Pontos** (moeda), foco do teclado e seleção |
| `--fragmento` | `#5cc8d6` | **Fragmentos** (moeda da Oficina) |
| `--brasa` | `#e8743b` | destaque de marca (logo "86", títulos de seção com ornamento). Não usar em botão |

Regra: botão primário é sempre `--luz` com texto `#0a1a0e` (contraste 6,5:1). Só um botão primário por área.

### 2.3 Atributos

| Atributo | Token | Hex | Glifo próprio |
|---|---|---|---|
| Força | `--forca` | `#e0634a` | punho fechado |
| Agilidade | `--agilidade` | `#4cb865` | ponta de flecha |
| Inteligência | `--inteligencia` | `#4a9be8` | olho em losango |
| Universal (r3) | `--texto` | `#ece4d4` | triângulo com centro cheio |

Atributo aparece como glifo + cor (nunca só cor). Itens usam o atributo da sua categoria (`category` no catálogo; `universal` no item = `uni` no herói).
Universal usa a cor neutra do texto de propósito: não ganha cor de significado nova (r3).

### 2.4 Raridade

| Raridade | Token | Hex | Moldura | Gema | Efeito |
|---|---|---|---|---|---|
| Comum | `--comum` | `#b4b8bf` | pedra lisa | círculo | nenhum |
| Rara | `--rara` | `#4f93f2` | borda azul, gradiente frio no topo | losango | nenhum |
| Épica | `--epica` | `#a77cf5` | borda roxa, gradiente e cantos entalhados | hexágono | brilho parado |
| Lendária | `--lendaria` | `#ff9a2e` | borda dourada dupla, ornamento nos cantos | estrela | **reflexo que passa** a cada ~6 s (desliga com movimento reduzido) |

A gema tem **forma diferente** por raridade, para quem não distingue cores. O nome da raridade aparece por
extenso no detalhe da carta.

### 2.5 Contraste conferido (WCAG 2.x; matriz da r5)

| cor \ fundo | pedra-950 | pedra-900 | pedra-800 | pedra-700 | pedra-600 | sombra-fundo | luz-fundo |
|---|---|---|---|---|---|---|---|
| texto | 15,3 | 14,3 | 13,1 | 11,5 | 9,2 | 10,9 | 10,5 |
| texto-2 | 7,4 | 6,9 | 6,3 | 5,6 | *4,4* | 5,3 | 5,1 |
| ouro | 10,1 | 9,5 | 8,7 | 7,7 | 6,1 | 7,2 | 6,9 |
| fragmento | 9,8 | 9,2 | 8,4 | 7,4 | 5,9 | 7,0 | 6,7 |
| luz | 7,0 | 6,6 | 6,0 | 5,3 | *4,2* | 5,0 | 4,8 |
| sombra | 5,9 | 5,5 | 5,0 | *4,4* | *3,5* | *4,2* | *4,0* |
| brasa | 6,4 | 6,0 | 5,5 | 4,9 | *3,9* | 4,6 | *4,4* |
| força | 5,6 | 5,2 | 4,8 | *4,2* | *3,3* | *4,0* | *3,8* |
| agilidade | 7,7 | 7,2 | 6,6 | 5,8 | 4,6 | 5,5 | 5,3 |
| inteligência | 6,6 | 6,2 | 5,6 | 5,0 | *3,9* | 4,7 | 4,5 |
| comum | 9,7 | 9,1 | 8,3 | 7,3 | 5,8 | 6,9 | 6,7 |
| rara | 6,2 | 5,9 | 5,3 | 4,7 | *3,8* | 4,5 | *4,3* |
| épica | 6,3 | 5,9 | 5,4 | 4,8 | *3,8* | 4,5 | *4,3* |
| lendária | 9,1 | 8,6 | 7,8 | 6,9 | 5,5 | 6,5 | 6,3 |

Em itálico, os pares abaixo de 4,5:1. Eles **não servem para texto pequeno**, mas servem para ícones e títulos
grandes, porque todos ficam ≥ 3:1.

Regras:
1. Texto pequeno nunca sobre `--pedra-600`, exceto `--texto`, `--ouro`, `--fragmento`, `--comum`, `--lendária`
   e `--agilidade`. Sobre `--pedra-700`, `--sombra` e `--força` só em ícone ou título grande.
2. Combinações fixas: texto do botão primário (`--luz-texto` sobre `--luz`) 6,5 · selo NOVA (idem) 6,5 ·
   tag (`--texto-2` sobre pedra-950) 7,4 · contador da aba (`--texto-2` sobre pedra-700) 5,6 · erro (`--texto`
   sobre `--sombra-fundo`) 10,9 · borda do selo DOTA86+ (ouro a 55%) 3,7 · contorno de foco (`--ouro`) ≥ 7,7
   em qualquer pedra.
3. **Esmaecido a 45%** (botão desativado, carta bloqueada, etapa bloqueada) fica entre 2,3 e 3,7. Só vale para
   o que está **inativo**, que o WCAG 1.4.3 dispensa, e sempre com o motivo visível (selo ou texto). Nunca usar
   esmaecido para conteúdo ativo.
4. Carta não descoberta: "?" e nome em `--texto-2` (6,9 sobre pedra-900), nunca em `--pedra-600` (1,6).
5. Toda cor ou fundo novo entra nesta matriz antes de ir para o código. A medição no navegador é
   `python tools/ui_checks.py --checks contrast`.

## 3. Tipografia

| Papel | Fonte | Peso | Tamanho | Observação |
|---|---|---|---|---|
| Marca e títulos de página | **Cinzel** | 700 | 28 / 22 px | caixa alta só na marca; letras espaçadas 0,02 em |
| Título de seção | Barlow Semi Condensed | 600 | 14 px, caixa alta, espaçamento 0,08 em | cor `--texto-2`, com fio ornamental à esquerda |
| Texto | **Barlow** | 400 / 600 | 15 px, altura 1,5 | — |
| Números de jogo (poder, early/mid/late, moedas) | Barlow Semi Condensed | 700 | 16 a 40 px | `font-variant-numeric: tabular-nums` |
| Rótulo pequeno, tags | Barlow Semi Condensed | 600 | 12 px | mínimo absoluto 12 px |

Fontes OFL em `.woff2` dentro de `web/public/fonts/`, com `font-display: swap` e pilha de reserva
`system-ui, "Segoe UI", sans-serif`. Números em pt-BR (`1.250`), datas relativas ("há 2 h") em listas.

## 4. Forma, espaço e materiais

- **Grade de 4 px**; espaçamentos usados: 4, 8, 12, 16, 24, 32, 48.
- **Cantos chanfrados**, não arredondados: painéis e cartas cortam os cantos em 6 px (`clip-path`). Botões e
  campos usam raio de 4 px. Pílulas redondas só para contadores.
- **Materiais**: pedra (ruído fino a 3% sobre os painéis), metal envelhecido (borda interna de 1 px mais clara
  no topo), ouro (só em detalhes: gema lendária, ornamento, moeda).
- **Profundidade**: no máximo 3 níveis (página, painel, elevado/modal). Sombra só em modal e carta em destaque.
- **Ornamento** com moderação: fio com losango central nos títulos de seção e cantos da carta Épica/Lendária.
  Nunca em tabelas ou formulários.
- Largura máxima do conteúdo: 1280 px. Pontos de quebra: 360, 768, 1024, 1440.

## 5. Iconografia

Conjunto **próprio em SVG** (traço de 1,75 px, cantos vivos, 20 × 20), num único sprite `web/src/icons.svg`.

| Ícone | Uso |
|---|---|
| Moeda com "86" | Pontos |
| Cristal facetado | Fragmentos |
| Baú | Loja, baús |
| Bigorna | Oficina, Forja |
| Torre (1, 2 ou 3 ameias) | Early, Mid, Late |
| Trono | vitória por trono, fim do circuito |
| Espadas cruzadas | duelo, Desafiar |
| Escudo com check / escudo partido | vitória / derrota |
| Punho, flecha, olho em losango, triângulo | Força, Agilidade, Inteligência, Universal |
| Mini mapa de lanes com 1 a 5 pontos | Pos 1 a Pos 5 |
| Coroa com "+" | DOTA86+ |
| Engrenagem quebrada | durabilidade baixa |
| Troféu e cadeado (r13) | conquista desbloqueada / bloqueada, sempre com a raridade do título escrita ao lado |
| Alerta (r6, provisório) | Arena trancada |

Ícone sempre com texto ao lado ou `aria-label`. Nada de bibliotecas de ícones genéricas.

## 6. A carta

A carta é o objeto principal do jogo. Toda tela que mostra uma carta usa a mesma moldura.

### 6.1 Anatomia (tamanho M, 168 × 236 px)

```
┌─╱──────────────────────╲─┐   cantos chanfrados; borda na cor da raridade
│ [glifo atributo]  HERÓI ◆│   tipo + gema de raridade (forma por raridade)
│ ┌──────────────────────┐ │
│ │                      │ │   ARTE (procedural até existir arte própria)
│ │        AM            │ │   monograma + cor do atributo + padrão da posição
│ └──────────────────────┘ │
│ Anti-Mage                │   nome (Barlow 600, 15 px, 1 linha, reticências)
│ Pos 1                    │   posições / time / categoria
│ ┌─────┬─────┬─────┐      │
│ │ 24  │ 47  │ 104 │      │   trio early · mid · late (herói)
│ └─────┴─────┴─────┘      │   ou atributos (item), nível/teto (pro), push (time)
│ ▰▰▰▰▱▱  4/6     NO DECK  │   rodapé de estado: durabilidade, selos
└──────────────────────────┘
```

### 6.2 Faixa de números por tipo

| Tipo | Faixa central | Rodapé |
|---|---|---|
| Herói | early · mid · late | potencial (se < 100%: "70% · requer Épica" em `--sombra`) |
| Pro | posição, nível e teto ("nv 7 / 15"), barra de XP em `--texto-2` (r3: nenhuma cor de significado serve) | assinaturas (3 mini glifos) |
| Item | atributos (+12 Força), custo em ouro, tier (inicial / completo) | durabilidade em barra segmentada |
| Time | push, tática sugerida | edição (ex.: TI1) |

### 6.3 Tamanhos

- **S** (lista, 48 px de altura): gema, nome, um número. Usado no seletor e no replay compacto.
- **M** (grade, 168 × 236): o padrão.
- **L** (detalhe, 320 × 450): tudo, com texto de regra e histórico.

### 6.4 Estados e selos

Selecionada (contorno `--ouro` 2 px, deslocado 2 px) · no deck (selo) · forjada (selo de bigorna; não funde
nem desmonta) · **NOVA** (primeira cópia, some ao abrir o detalhe) · bloqueada para a ação atual (esmaecida a
45% com o motivo na dica) · não descoberta (silhueta, só no álbum).

### 6.5 Edições

Edição histórica (ex.: "Dendi TI1") ganha **faixa de edição** no topo da arte com o ano/evento. É identidade,
não poder (PLAN-003): nunca muda a cor da raridade.

### 6.6 Arte procedural (enquanto não houver arte própria)

Gerada no front, em SVG, a partir do id da carta: fundo em gradiente da cor do atributo (herói/item) ou neutro
(pro e time; r3: não há cor de posição), padrão geométrico de pedra entalhada determinístico pelo id, e monograma de 2 letras em Cinzel.
Pro (r8): **jogador genérico** de frente, rosto sem feições, fone, camisa nas cores originais do time com o número da
posição e o logo do time (com a chave) ou o brasão gerado no peito; ao fundo, o 1º herói de assinatura (com a chave,
dessaturado a 55% e a 50% de opacidade) ou o gradiente do atributo dele. Cabelo, fone, gola e um leve deslocamento
variam pelo id. Nunca foto nem retrato. Time (r8): logo original centralizado sobre a cor escura do time (com a
chave); sem a chave, brasão gerado com a partição nas duas cores originais e as iniciais.

**Arte oficial com chave (r2).** A carta pede a arte a um resolvedor único (`artFor`); com `DOTA86_ART=official` e
a imagem presente, herói e item mostram a imagem recortada na moldura chanfrada, levemente dessaturada, com
vinheta na cor do atributo e gema e faixa de edição por cima. Sem a chave ou sem a imagem, cai na arte
procedural acima; a carta nunca quebra. Nunca copiar a moldura do cliente do Dota 2.

## 7. Componentes padrão

| Componente | Regras |
|---|---|
| **Botão** | Primário (`--luz`), Secundário (pedra-700 com borda), Fantasma (só texto), Destrutivo (borda e texto `--sombra`). Altura 36 px (40 px no celular). Rótulo com verbo: "Desafiar", "Abrir 3 baús" |
| **Moeda** | ícone + número tabular; na cor da moeda; dica explica de onde vem e para que serve |
| **Contador do dia** | "3/10" com anel de progresso; quando o limite DOTA86+ for maior, mostra "3/10 · + 5 com DOTA86+" só na dica, não no texto principal |
| **Painel** | pedra-800, chanfro, título de seção com ornamento |
| **Abas** | sublinhado em `--ouro`; contador do dia no rótulo quando houver |
| **Modal de confirmação** | título com o verbo, o que vai acontecer em números ("7 cartas → +84 Fragmentos"), "Não dá para desfazer" quando for o caso, botão destrutivo à direita. Substitui todo `window.confirm` |
| **Toast** | canto inferior direito, `aria-live="polite"`, ícone + texto, 4 s, pausa ao passar o mouse |
| **Erro** | mensagem em português com o que fazer ("Faltam 12 Fragmentos. Desmonte cartas repetidas na Coleção."); nunca o código da API |
| **Estado vazio** | ícone, uma frase, uma ação ("Você ainda não tem deck. **Montar meu primeiro time**") |
| **Esqueleto** | blocos de pedra-700 pulsando devagar no formato do conteúdo; nunca "nenhum item" durante o carregamento |
| **Seletor de carta** | gaveta lateral (folha inferior no celular) com busca, chips de filtro, lista S com o motivo da sugestão; mesma peça no deck, na loja e na Oficina |
| **Slot de lane** | coluna da posição: cabeçalho "Pos 1 · Safe" com glifo, carta de pro, carta de herói, linha do tempo de build |
| **Linha do tempo de build** | trilho horizontal com três marcos de loja (inicial 600 · fim do early · late); cada item é uma ficha colocada no marco em que chega; "não chega" em `--sombra` no fim |
| **Barra de push (mapa)** | trilho da sua base (esquerda, verde) ao trono inimigo (direita, vermelho); marcas T1/T2/T3 de cada lado; faixa hachurada de high ground a partir de ±50; marcador com rastro |
| **Barra de durabilidade** | segmentada (um segmento por ponto); fica `--sombra` com ícone de engrenagem quebrada em ≤ 1/3 |
| **Etapas de compra** | Orçamento → Confirmar → Entregando → Ativo, com contagem regressiva no orçamento |
| **Holofote** (r4) | modo tutorial: tela escurecida (`--pedra-950` a 72%), recorte com chanfro de 6 px em volta do alvo (+8 px de folga), contorno 2 px `--ouro` pulsando em 1,6 s (parado em movimento reduzido). Fora do recorte o clique é bloqueado; no passo de leitura o recorte também |
| **Balão de guia** (r4) | cartão pedra-800 com chanfro, fio `--ouro` no topo e seta para o alvo; título da tarefa em Barlow Semi Condensed 600 e passo "2/5" em `--ouro`; texto ≤ 160 caracteres; figura opcional feita com componentes reais; Voltar e Sair (fantasma) e Próximo (primário) ou "Clique no destaque". Folha inferior abaixo de 640 px. Nunca confirma ação pelo jogador |
| **Título da conta** (r6) | etiqueta com o texto na cor da raridade da conquista, fundo pedra-900 com 12% da cor, borda com 55% da cor, chanfro 3 px, Barlow Semi Condensed 600 13 px (12 px na versão pequena). Raridade escrita na dica e para leitor de tela, nunca só pela cor. Aparece no topo, na lista de oponentes e no ranking |
| **Cartão de conquista** (r6) | painel pedra-800 com borda pedra-600; desbloqueada: borda com 60% da cor da raridade e "Desbloqueada" em `--luz`; bloqueada: "Bloqueada" por extenso, sem esmaecer (a condição é texto ativo); barra de progresso 6 px em `--ouro` quando a meta passa de 1; rodapé com o título; secreta mostra "???" até desbloquear |
| **Lateral do Guia** (r7) | painel pedra-900 à direita, borda esquerda pedra-600, 400 px (até 420 px ou a tela inteira quando cobre). Abre e fecha pelo botão "Guia" do topo (`aria-expanded`; contorno `--ouro` aberta); X e Esc fecham; foco no X ao abrir e de volta ao botão ao fechar. ≥ 1600 px empurra o conteúdo; abaixo cobre por cima com fundo pedra-950 a 70% que fecha ao clicar. Abaixo do holofote e dos toasts; começar um tutorial fecha a lateral |
| **Painel de trava** (r7) | página trancada por conquista: Painel com borda `--ouro` a 40%, "⚠ Página trancada", a conquista que abre em negrito, barra 6 px em `--ouro` (passos feitos ÷ passos), lista de passos em pedra-800 (feito: escudo em `--luz` e texto `--texto-2`; o que falta: "0/5", "faltam N cartas" ou "falta"), o título que a conquista dá e as ações "Ver o caminho no Guia" (primário) e "Conquistas". O menu escreve "trancada" por extenso |
| **Vitrine de produto** (r11) | painel de largura total; título "Nome · conteúdo · preço"; arte do produto; chances e preço visíveis antes da compra; um botão de compra. Só a vitrine principal tem borda em `--ouro` e botão primário |
| **Seletor de quantidade** (r11) | números lado a lado (no celular, 4 por linha), alvo ≥ 44 px; escolhido com borda dupla em `--ouro`; indisponível tracejado, com o motivo em texto logo abaixo. Para faixas curtas, "− n +" |
| **Aviso de esgotado** (r11) | no lugar dos botões: ícone de alerta, o motivo e quando volta; borda esquerda em `--ouro` |
| **Barra de ação da abertura** (r11) | presa ao pé, um só botão principal no mesmo lugar e tamanho (Pular → Próximo baú → Continuar); ignora cliques por 0,4 s depois de mudar de rótulo; secundários ao lado (no celular, acima do principal) |
| **Item de menu com número** (r12) | à direita do rótulo: rótulo pequeno em `--texto-2` e número 15 px em negrito. Modo Carreira: "DP" (Deck Power) com número em `--luz`; Ranked: "MMR" com número em `--sombra` (pedido do dono: aqui o vermelho não é erro, por isso o rótulo é obrigatório). Loja: ponto de 8 px em `--ouro` quando há baú grátis, com texto para leitor de tela. Sem ícones de moeda no menu; só a coroa do DOTA86+ |

## 8. Movimento

| Token | Duração | Uso |
|---|---|---|
| `--rapido` | 120 ms | hover, foco, abas |
| `--medio` | 220 ms | gaveta, modal, toast |
| `--lento` | 420 ms | virar carta, marcador da barra |

- Curva padrão `cubic-bezier(.2,.7,.2,1)` (sai rápido, assenta devagar, como peça pesada).
- **Abertura de baú**: baú treme (300 ms) → abre com luz da maior raridade que saiu → cartas viradas em leque →
  cada uma vira em 420 ms com intervalo de 250 ms; Épica e Lendária param 600 ms antes de virar.
- **Resultado da fusão** (r13): janela com a carta nova virando em 420 ms e o brilho da raridade da abertura de baú
  (só Épica e Lendária brilham), o ganho escrito e "Continuar". Movimento reduzido: a carta só aparece.
- **Replay**: um duelo por vez por lane; o número vencedor cresce 10%; o marcador da barra anda em 420 ms.
  Velocidades 1× e 2× e pular.
- `prefers-reduced-motion`: troca tudo por aparecer/sumir sem deslocamento e desliga o reflexo da Lendária.
- Toda animação maior que 1 s pode ser pulada.

## 9. Voz e texto

- Português do Brasil, frases curtas, verbo na frente nos botões.
- Termos do Dota em inglês onde a comunidade usa: **early, mid, late, pos 1–5, push, farm, high ground,
  safe/mid/off, suporte**. O resto em português: trono, torre, baú, Oficina, Forja.
- Números sempre com a unidade e o ícone: "60 Pontos", "+4 Fragmentos".
- Nunca jargão interno na tela: "poder efetivo" vira **Poder**; "seed" só na aba Detalhes; "barra" vira
  "por pontos".
- Venda honesta: o DOTA86+ "compra ritmo, não vitória". Sem contagem regressiva falsa, sem culpa, sem convite
  em todas as telas.

## 10. Acessibilidade (obrigatório)

- Contraste ≥ 4,5:1 no texto e ≥ 3:1 em ícones e bordas de estado (§2.5).
- Foco visível em tudo: contorno `--ouro` 2 px com deslocamento de 2 px (`:focus-visible`).
- Carta clicável é `<button>` (ou tem `tabIndex=0` e Enter/Espaço).
- Nenhum estado só por cor: raridade tem gema com forma, vitória/derrota tem ícone e palavra, durabilidade baixa
  tem ícone.
- Alvos de toque ≥ 40 × 40 px no celular.
- Toast e resultado de ação anunciados por `aria-live`.
- Movimento reduzido respeitado (§8).

## 11. Tokens para o código

Ponto de partida de `web/src/styles.css` (substitui o bloco `:root` atual):

```css
:root {
  /* pedra */
  --pedra-950: #0d0e10; --pedra-900: #14161a; --pedra-800: #1c1f24;
  --pedra-700: #252930; --pedra-600: #343942; --pedra-500: #4a505a;
  --texto: #ece4d4; --texto-2: #a69f93;
  /* significado */
  --luz: #4caf63; --luz-texto: #0a1a0e; --sombra: #e8654d;
  --ouro: #e6b450; --fragmento: #5cc8d6; --brasa: #e8743b;
  /* atributos */
  --forca: #e0634a; --agilidade: #4cb865; --inteligencia: #4a9be8;
  /* raridade */
  --comum: #b4b8bf; --rara: #4f93f2; --epica: #a77cf5; --lendaria: #ff9a2e;
  /* forma */
  --chanfro: 6px; --raio: 4px;
  --esp-1: 4px; --esp-2: 8px; --esp-3: 12px; --esp-4: 16px; --esp-5: 24px; --esp-6: 32px; --esp-7: 48px;
  /* tipo */
  --fonte-titulo: "Cinzel", Georgia, serif;
  --fonte-texto: "Barlow", system-ui, "Segoe UI", sans-serif;
  --fonte-numero: "Barlow Semi Condensed", "Barlow", system-ui, sans-serif;
  /* movimento */
  --rapido: 120ms; --medio: 220ms; --lento: 420ms; --curva: cubic-bezier(.2,.7,.2,1);
  color-scheme: dark;
}
@media (prefers-reduced-motion: reduce) {
  :root { --rapido: 0ms; --medio: 0ms; --lento: 0ms; }
}
```

Os nomes antigos (`--accent`, `--panel`…) saem na fase 1 do PLAN-DOTA86-008; nada de cor solta em hex fora do
`:root`.

## 12. Guia vivo

A fase 1 cria a rota interna `#/biblia` com todos os tokens, ícones, cartas (4 raridades × 4 tipos × 3 tamanhos)
e componentes. Ela é a prova de que o código segue este documento; mudança visual nova entra primeiro lá.

## 13. Como mudar esta bíblia

Proposta em `vault/drafts/` → aprovação do dono → atualização deste arquivo em `canon/` com nova revisão e data
→ ajuste do guia vivo. Telas novas que precisarem de algo fora da bíblia trazem a proposta junto.
