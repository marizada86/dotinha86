---
id: PLAN-DOTA86-018
title: Prompts para gerar a arte própria do site (baús, pacote, verso, efeitos de raridade, ilustrações)
status: APROVADO r1 (2026-12-01, "aprovado": Q1–Q4 e Q6 como recomendado; Q5 (gerador) em aberto, prompts neutros até a resposta)
base: VISUAL-DOTA86-001 r9 (§1.2 IP, §2 cor, §4 materiais, §5 ícones, §6 carta, §8 movimento, §10 acessibilidade),
  PLAN-DOTA86-012 (pacote inicial e baús temáticos), PLAN-DOTA86-008 (UI/UX)
---

# PLAN-DOTA86-018: prompts para a arte própria do site

Pedido (2026-12-01): "elabore um plano com suas recomendações para criar os prompts necessários para a geração
de imagens do site, como ícones, baús, pacote de cartinhas, animação de rasgar a cartinha, animação de quando
pega uma cartinha mais rara, etc". Lembrete do dono: seguir a bíblia visual.

## 1. Como é hoje

| Peça | Hoje | Onde |
|---|---|---|
| Ícones de interface (moeda, cristal, baú, bigorna, torres, trono…) | sprite SVG próprio, traço 1,75 px, 20 × 20 | `web/src/icons.svg`, bíblia §5 |
| Baú na abertura | o **ícone SVG do baú** ampliado, com tremida de 300 ms e brilho na cor da raridade | `styles.css` `.chest-big` |
| Verso da carta | listras de pedra em CSS + "86" em Cinzel | `.card-back` |
| Virada e brilho de raridade | `flip-in` 420 ms; Épica/Lendária com `drop-shadow` na cor | `.flip`, `.burst` |
| Pacote de cartas | **não existe**: a carta sai direto do baú; a carta avulsa aparece sem embrulho | `Shop.jsx` |
| Arte das cartas | herói, item e time com a arte oficial atrás da chave; pro com foto só em testes; sem a chave, arte procedural | bíblia §6.6 |
| Imagem raster própria | só o símbolo Marizete (com `MANIFEST.md` e sha256) | `web/public/marizete/` |

A abertura funciona, mas é "um ícone que treme". O momento mais importante do colecionável (abrir e ver a rara)
ainda não tem peso visual. É aqui que a arte gerada rende mais.

## 2. O que a bíblia já decide (e o plano respeita)

1. **Essência "pedra, ouro e três fases"** (§1): pedra entalhada escura, metal envelhecido, ouro só em detalhe,
   cantos **chanfrados** (nunca arredondados), ornamento com moderação (§4).
2. **IP** (§1.2): nada de logo, interface, baús, Aegis ou arte do Dota 2; nada de "Radiant/Dire"; nenhuma figura de
   herói ou pessoa real. Os prompts **nunca citam** Dota, Valve, nomes de heróis, de jogos ou de artistas.
3. **Ícones de interface são SVG próprios** (§5, "nada de bibliotecas genéricas"). Imagem gerada não substitui o
   sprite (ver §3.1).
4. **Cor tem um significado** (§2): a cor de raridade vem dos tokens (`--rara #4f93f2`, `--epica #a77cf5`,
   `--lendaria #ff9a2e`), não da imagem. `--brasa` é a cor de marca; `--ouro` é moeda e seleção.
5. **Movimento** (§8): a sequência do baú já está escrita (treme 300 ms → abre com a luz da maior raridade →
   leque → vira 420 ms a cada 250 ms; Épica/Lendária param 600 ms antes). Tudo acima de 1 s pode ser pulado;
   `prefers-reduced-motion` troca por aparecer/sumir; só a Lendária tem movimento **na carta**.
6. **Texto na tela é do front** (§3, §9): Cinzel/Barlow, pt-BR. Nenhuma letra ou número desenhado na imagem.

## 3. Recomendações

### 3.1 Gerar ilustração e textura, não ícone de interface

| Gerar com IA | Fazer em SVG/CSS (eu desenho) |
|---|---|
| baús, pacote lacrado, verso da carta, fundos de cena, ilustrações grandes (moeda e cristal de 96 px+, estados vazios), texturas de efeito | os 20 ícones do sprite, o **troféu** e o **cadeado** que a r6 deixou pendentes, gemas de raridade, molduras, chanfros, glifos, o "86" |

Motivo: ícone gerado sai raster, inconsistente entre um e outro e ilegível a 20 px; o sprite já é a identidade e
segue a §5. A IA entra onde o SVG fica pobre: volume, material e luz.

### 3.2 Efeitos de raridade em **tons de cinza**, coloridos pelo CSS

Raios de luz, anel de runas, faíscas e névoa são gerados **brancos sobre preto** e aplicados com
`mix-blend-mode: screen` + tinta do token de raridade. Uma textura serve às 4 raridades, a cor sai **exatamente**
dos tokens (§2.4) e o arquivo fica pequeno. O mesmo vale para a luz que sai do baú: o baú é gerado com o interior
neutro e a luz é camada do CSS.

### 3.3 Animação = camadas paradas + CSS, não vídeo nem GIF

Geradores não fazem quadros consistentes entre si. Gera-se cada **estado** e cada **camada** separados
(corpo do baú, tampa fechada, tampa aberta; metade de cima e de baixo do pacote com a borda rasgada; textura de
faísca) e o movimento é `transform`/`opacity`/`clip-path` com os tokens `--medio`, `--lento` e `--curva`.
Vantagens: leve, pulável, respeita movimento reduzido de graça, a cor segue o token. Vídeo gerado serve só
como **referência de ritmo** para aprovação, nunca vai para o site.

### 3.4 Uma âncora de estilo antes de tudo

A primeira peça (baú comum fechado) sai em 4 variações; o dono escolhe uma, e ela vira a **imagem de referência**
de todos os prompts seguintes (referência de estilo do gerador). Sem isso, cada baú sai de um "artista" diferente.

### 3.5 Um bloco de estilo fixo + sujeito variável

Todo prompt = **[ESTILO]** (fixo, abaixo) + **[SUJEITO]** + **[COMPOSIÇÃO]** + **[SAÍDA]** + **[NEGATIVO]**.
Prompts em inglês (os geradores respondem melhor), com nota em português do uso no site.

**[ESTILO] v1**
> Dark fantasy game asset, painterly digital illustration with crisp readable edges. Materials: carved dark slate
> stone, aged blackened iron with a thin lighter bevel on top edges, small restrained gold inlay details only.
> Angular chamfered corners, no rounded or bubbly shapes. Low-key lighting from the upper left, warm parchment
> highlights (#ece4d4), deep charcoal shadows (#0d0e10), stone greys (#1c1f24 to #4a505a). Muted, heavy, ancient,
> solemn. Strong silhouette readable at small size.

**[NEGATIVO] v1**
> no text, no letters, no numbers, no logo, no watermark, no signature, no characters, no faces, no creatures,
> no existing game or brand references, no MOBA interface, no neon, no lens flare, no glossy plastic, no cartoon
> outlines, no busy background, no colored magic glow (glow is added later).

**[SAÍDA] padrão**: centralizado, vista frontal 3/4 levemente de cima, fundo **transparente** (ou preto puro
`#000000` para texturas de efeito), 2048 px no lado maior, PNG.

## 4. Inventário de imagens

Prioridade: **P1** muda a abertura (o que o pedido destaca), **P2** completa a Loja, **P3** acabamento.

| Id | Peça | Camadas / estados | Uso no site | Tamanho final (1x / 2x) | Pri. |
|---|---|---|---|---|---|
| BAU-BASE | baú de pedra e ferro (o comum) | fechado · entreaberto (fresta escura) · aberto (interior neutro) | Loja e abertura | 200 / 400 px | P1 |
| BAU-PLACA | placa frontal do baú, vazia | 1 | recebe o **glifo do sprite** do tema (Pros, Heróis, Itens, Posição) em ouro via SVG | 64 / 128 | P1 |
| BAU-INICIAL | variação com faixa de couro e selo na cor `--brasa` | fechado · aberto | pacote inicial (PLAN-012) | 200 / 400 | P1 |
| PACOTE | envelope lacrado de pergaminho escuro com selo de cera (selo liso; o "86" é SVG por cima) | inteiro · metade de cima · metade de baixo (borda rasgada) · tira da borda rasgada | rasgar o pacote | 240×340 / 480×680 | P1 |
| VERSO | verso da carta: pedra entalhada, três torres estilizadas, moldura chanfrada | 1 (sem "86"; o CSS escreve) | leque antes de virar, álbum | 168×236 / 336×472 | P1 |
| FX-RAIOS | raios de luz em leque, branco sobre preto | 1 | trás da carta Épica/Lendária e da tampa do baú | 512 / 1024 | P1 |
| FX-RUNAS | anel de runas geométricas (inventadas, sem alfabeto real) | 1 | gira atrás da Épica/Lendária | 512 / 1024 | P1 |
| FX-FAISCAS | 6 faíscas/brasas soltas numa folha | 1 folha | partículas da Lendária e do rasgo | 256 / 512 | P1 |
| FX-POEIRA | poeira de pedra e lascas de papel | 1 folha | tremida do baú, rasgo | 256 / 512 | P2 |
| CENA-ALTAR | mesa/altar de pedra em penumbra onde o baú repousa | fundo opaco, centro vazio | fundo da abertura | 1280×720 / 2560×1440 | P2 |
| ILU-PONTOS | moeda de ouro velho, face lisa (o "86" é SVG) | 1 | cartões da Loja, resumo da abertura | 96 / 192 | P2 |
| ILU-FRAGMENTO | cristal facetado (o ciano `--fragmento` vem do CSS) | 1 | Oficina, resumo | 96 / 192 | P2 |
| CENA-ENTRADA | tabuleiro de pedra com cinco trilhas e torres ao longe, sem personagens | fundo opaco | tela de entrada / login | 1920×1080 / 2560×1440 | P3 |
| ILU-VAZIO | 3 vinhetas: baú vazio, bigorna fria, estante de cartas vazia | 3 | estados vazios (§7) | 160 / 320 | P3 |

Total da P1: ~11 imagens finais (com camadas), o que cabe numa tarde de geração depois da âncora.

## 5. As animações

### 5.1 Abertura do baú (P1; detalha a §8 sem mudar os tempos)

| Passo | Tempo | Camadas | Nota |
|---|---|---|---|
| 1. Baú no altar | — | CENA-ALTAR, BAU fechado | botão "Abrir" |
| 2. Treme | 300 ms | BAU fechado + FX-POEIRA caindo | já existe; troca o ícone pela imagem |
| 3. Fresta | 220 ms | BAU entreaberto + FX-RAIOS estreito, tinta da **maior raridade** que saiu | é o "aviso" da rara, como a §8 manda |
| 4. Abre | 220 ms | BAU aberto + FX-RAIOS cheio | sobe o PACOTE (se Q2 = sim) ou o leque de versos |
| 5. Leque e viradas | 420 ms cada, a 250 ms | VERSO → carta | igual à §8 |

### 5.2 Rasgar o pacote (P1, se Q2 = sim)

1. O PACOTE inteiro sobe do baú e assenta (220 ms).
2. O jogador **toca ou arrasta** na faixa do topo; com o teclado, Enter/Espaço (§10). Sem interação em 1,5 s,
   aparece "Toque para abrir".
3. Rasgo em 420 ms: a metade de cima gira e sai pela direita, a de baixo desce; a tira da borda rasgada fica
   visível na emenda; FX-POEIRA (lascas) + 3 a 5 FX-FAISCAS.
4. Os VERSOS saem em leque de dentro da metade de baixo.

Carta avulsa usa só o pacote (sem baú). "Abrir todos" e o botão Pular vão direto ao resumo.

### 5.3 Quando sai uma carta mais rara (P1)

| Raridade | Antes de virar | Ao virar | Depois |
|---|---|---|---|
| Comum | — | vira | — |
| Rara | — | vira + 1 FX-RAIOS curto em `--rara` (300 ms) | — |
| Épica | verso **para 600 ms** com contorno em `--epica` pulsando 1× | FX-RUNAS gira 1 volta atrás (1,2 s) + FX-RAIOS | brilho parado (§2.4) |
| Lendária | verso para 600 ms, tela escurece a `--pedra-950` 60%, verso treme | FX-RAIOS + FX-RUNAS + onda de choque (anel que expande) + 8 a 12 FX-FAISCAS em `--lendaria` | o reflexo que passa (§2.4) |

Regras: **um só clarão** por carta e nunca mais de 3 por segundo (WCAG 2.3.1); a escalada vem de duração e
camadas, não de piscar. Movimento reduzido: a carta aparece direto, com a moldura e a gema da raridade e uma
frase no `aria-live` ("Lendária: Anti-Mage"). Tudo pulável.

## 6. Exemplos de prompt (modelo para o resto)

**BAU-BASE, fechado (âncora, 4 variações)**
> [ESTILO] A sturdy treasure chest made of carved dark slate blocks bound with blackened iron bands and
> riveted corner plates, chamfered angular silhouette, a flat empty rectangular plaque on the front center
> (left blank for an emblem), a heavy iron latch. Slightly worn, ancient. [SAÍDA] [NEGATIVO]

**BAU-BASE, aberto** (com a âncora aprovada como referência)
> Same chest as the reference image, identical materials, proportions and camera, now with the lid fully open
> tilted back, interior dark and empty with soft neutral grey inner light, no colored glow. [SAÍDA] [NEGATIVO]

**PACOTE, metades rasgadas**
> Same sealed envelope as the reference image, torn horizontally about 20% from the top with a ragged fibrous
> paper edge. Two separate pieces on a transparent background with a clear gap between them: the top strip and
> the bottom body. [SAÍDA] [NEGATIVO]

**FX-RAIOS**
> Soft volumetric light rays radiating upward and outward from a bright point at the bottom center, fan of about
> 120 degrees, pure white and grey on a pure black background, smooth falloff, no color, no particles, no
> objects. Square, 2048 px. [NEGATIVO]

**FX-RUNAS**
> A thin circular ring of invented angular geometric runes and small diamond marks, carved-light look, perfectly
> centered and symmetric, pure white on pure black, no real alphabet, no letters. Square, 2048 px. [NEGATIVO]

## 7. Processo e arquivos

| Passo | Quem | Saída |
|---|---|---|
| 1. Prompt aprovado | eu escrevo, o dono aprova | `art/prompts/<ID>.md` (fonte de verdade: prompt, referência usada, versão do ESTILO) |
| 2. Geração | **o dono** roda no gerador escolhido (eu não gero imagem) | brutos em `art/raw/` (**fora do git**, `.gitignore`) |
| 3. Escolha | o dono marca a escolhida | nome do arquivo no `art/prompts/<ID>.md` |
| 4. Tratamento | `tools/art_pack.py` (novo): recorta transparência, redimensiona 1x/2x, exporta **WebP** (PNG de reserva), confere orçamento | `web/public/art/own/` (no git: arte nossa) |
| 5. Manifesto | o mesmo script | `web/public/art/own/MANIFEST.md` no padrão do Marizete (arquivo, tamanho, sha256) + id do prompt, gerador, data |
| 6. Uso | componentes da Loja e da abertura | conferência no navegador (1440 e 390 px, movimento reduzido ligado e desligado) |

Orçamento: baú ≤ 80 KB por estado em 2x; textura de efeito ≤ 40 KB; cena ≤ 250 KB; a abertura inteira
≤ 600 KB, carregada só ao entrar na Loja.

Gerador, critérios: (1) termos que permitam uso comercial da imagem, (2) fundo transparente ou recorte limpo,
(3) imagem de referência para manter o estilo e editar o mesmo objeto (baú fechado → aberto). Serviço pago ou
dependência nova (ex.: Pillow para o `art_pack.py`) passa pela política `dependencies: explicit-approval`.

## 8. Etapas

| Etapa | Entrega | Saída |
|---|---|---|
| IMG0 | ESTILO v1, NEGATIVO v1 e prompt da âncora em `art/prompts/`; o dono gera 4 baús e escolhe | âncora aprovada |
| IMG1 | prompts da P1 (baú, placa, inicial, pacote, verso, 3 efeitos); geração; `art_pack.py`; troféu e cadeado no sprite SVG | imagens P1 no `MANIFEST` |
| IMG2 | abertura nova (§5.1 a §5.3) na Loja e na carta avulsa; pular; movimento reduzido | evidência `IMG-r1` (capturas + vídeo curto da abertura) |
| IMG3 | P2 e P3 (altar, moeda, cristal, cena de entrada, estados vazios) | evidência `IMG-r2` |
| IMG4 | bíblia **r10**: §5 ganha "Ilustração raster" (regras deste plano), §8 ganha o pacote e a escalada por raridade; guia vivo `#/biblia` mostra baús, verso e efeitos | proposta em `vault/drafts/` |

Critérios: nenhuma imagem com texto, logo ou figura; cor de raridade só pelo token; abertura ≤ 600 KB; tudo acima
de 1 s pulável; movimento reduzido sem deslocamento; ≤ 3 clarões por segundo; contraste do texto sobre a cena
≥ 4,5:1 (§2.5, medido por `tools/ui_checks.py --checks contrast`).

## 9. Alternativas

| | Opção | Prós | Contras |
|---|---|---|---|
| **a** | **Camadas paradas geradas + efeitos em cinza tingidos pelo CSS (recomendado)** | consistente, leve, cor exata, acessível, pulável | exige gerar e recortar camadas com cuidado |
| b | Vídeo ou GIF gerado da abertura | mais "cinematográfico" no primeiro olhar | pesado, cor errada, não pula bem, quadros inconsistentes, um vídeo por raridade |
| c | Gerar também os ícones de interface | estilo único em tudo | quebra a §5, ilegível a 20 px, inconsistente |
| d | Ilustrador contratado | o melhor acabamento | custo e prazo; pode vir depois em cima destes mesmos prompts e camadas |

## 10. Perguntas

- **Q1**: Ícones de interface continuam SVG (eu faço troféu e cadeado), e a IA fica com baús, pacote, verso,
  efeitos e cenas? **(recomendado)**
- **Q2**: Criar o **pacote lacrado** que se rasga: baú abre → sobe o pacote → jogador rasga → leque; a carta
  avulsa vem só no pacote. **(recomendado)** Ou (b) rasgar só na carta avulsa, baú abre direto no leque.
- **Q3**: Efeitos de raridade em tons de cinza tingidos pelos tokens, animação por camadas em CSS (opção a)?
  **(recomendado)**
- **Q4**: Começar pela âncora (4 baús comuns, você escolhe 1) antes dos outros prompts? **(recomendado)**
- **Q5**: Qual gerador você vai usar? Recomendo um só para tudo, que tenha fundo transparente e imagem de
  referência e permita uso comercial; me diga o nome que eu ajusto a sintaxe dos prompts.
- **Q6**: Arte própria no git em `web/public/art/own/` com `MANIFEST.md`, brutos fora do git, e o
  `tools/art_pack.py` com Pillow como dependência só das ferramentas? **(recomendado)**

## 11. Decisão do dono e execução

- **2026-12-01, "aprovado"**: Q1, Q2, Q3, Q4 e Q6 como recomendado (Pillow aprovado só para `tools/`). Q5 em aberto:
  os prompts ficam neutros (texto em inglês, negativo em bloco separado) até o gerador ser escolhido.
- **IMG0**: `art/prompts/README.md` (como montar e registrar), `art/prompts/_estilo.md` (ESTILO v1, SAÍDA, NEGATIVO v1),
  `art/prompts/BAU-BASE-fechado.md` (prompt da âncora, 4 variações, checklist de escolha). `art/raw/` no `.gitignore`.
  Próximo: o dono gera as 4 variações e escolhe; com a âncora, sigo para a IMG1.
