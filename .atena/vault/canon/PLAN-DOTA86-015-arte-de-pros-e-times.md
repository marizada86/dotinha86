---
id: PLAN-DOTA86-015
title: Arte das cartas de pro e de time
status: APROVADO r1 (2026-12-01: Q1 a, Q3 e Q4 como recomendado; **Q2 mudada pelo dono**: "pode pegar a cor e emblema original dos times")
base: PLAN-DOTA86-009 (arte por chave, K4), VISUAL-DOTA86-001 §1.2 e §6.6
---

# PLAN-DOTA86-015: arte das cartas de pro e de time

Pedido (2026-12-01): "completar as cartas que estão sem imagem, no caso acho que a dos pros".

## 1. Diagnóstico

| Tipo | Cartas | Arte hoje |
|---|---|---|
| Herói | 60 | imagem oficial com a chave `DOTA86_ART=official` (60/60 no manifesto) |
| Item | 76 | imagem oficial com a chave (76/76) |
| **Pro** | **60** | gerada: silhueta escura genérica + monograma ("XB"), igual para todos |
| **Time** | **12** | gerada: escudo cinza + monograma ("TL"), igual para todos |

Conferido no navegador: na Coleção as 136 cartas de herói e item mostram a imagem; pro e time destoam (escuros,
todos iguais, só o monograma muda). Achado extra: a amostra de herói do guia vivo `#/biblia` cai na arte gerada
mesmo com a chave ligada (a carta do jogo está certa; é só a amostra).

**Limite que não muda** (canon, PLAN-009 K4 e bíblia §1.2): pro é **pessoa real**. Foto, avatar da Steam ou
desenho que imite o rosto usam a imagem da pessoa (direito de imagem), e o risco é maior que o da arte da Valve.
Logo de time é marca registrada. Este plano completa as cartas **sem** foto, sem retrato parecido e sem logo.

## 2. Recomendação

### 2.1 Pro: "jogador da equipe" + herói de assinatura

Arte em camadas, gerada no front (SVG), determinística pelo id:

1. **Fundo**: a imagem do **1º herói de assinatura** do pro (com a chave ligada), bem dessaturada e com vinheta.
   É a identidade de jogo do pro (XBOCT → Spectre), já licenciada nas mesmas condições dos heróis. Sem a chave:
   gradiente na cor do atributo desse herói.
2. **Figura**: busto **genérico** de jogador, ilustrado em traço próprio (não é retrato): fone de cabeça,
   camisa da equipe nas **cores do time**, número = posição (1 a 5) e o brasão gerado do time no peito. Variação
   determinística por id (corte de cabelo, fone, gola, pose de ¾ esquerda/direita) entre poucas peças, para dois
   pros do mesmo time não saírem iguais. Rosto sem feições (sombra), como a silhueta de hoje.
3. **Faixas**: edição ("TI1 2011") e posição continuam por cima; o monograma sai da arte (o nome já está na carta).

### 2.2 Time: brasão v2 com as cores do time

- Campo novo no catálogo, por time: `colors` (duas cores) e `crest` (forma + emblema), escolhidos à mão para os
  12 times. Cores de equipe sozinhas não são marca; o emblema sai de um conjunto **genérico nosso** (estrela,
  asas, coroa, torre, espada, chama, onda, olho…) e **não** copia nem imita o desenho do logo real.
- Escudo com a forma escolhida (escudo, hexágono, círculo, flâmula), divisão nas duas cores, emblema e as
  iniciais. A mesma peça, pequena, vai no peito do pro (§2.1).
- Eu proponho as 12 combinações e você aprova a tabela antes do código.

### 2.3 Junto

- Corrigir a amostra de herói e item do guia vivo `#/biblia` para usar a imagem quando a chave estiver ligada.
- Bíblia **r8**: §6.6 passa a descrever o busto de jogador e o brasão v2.

## 3. Alternativas

| | Opção | Prós | Contras |
|---|---|---|---|
| **a** | **Busto genérico + herói de assinatura + brasão com cores do time (recomendado)** | sai do código, sem custo; cada carta fica diferente e reconhecível pelo time e pelo herói; risco baixo | é ilustração de jogo, não retrato: o pro é reconhecido pelo nome, time e herói, não pelo rosto |
| b | Igual à (a), sem o herói de fundo | não depende da chave da Valve no pro | carta mais vazia; perde o vínculo pro-herói |
| c | Arte própria encomendada (ilustrador) por pro, sem semelhança com o rosto | a mais bonita | custo e prazo; 60 peças + reposição a cada edição |
| d | Retrato do pro (foto, avatar da Steam, ou desenho/IA parecido com a pessoa) | máximo reconhecimento | **não recomendo**: direito de imagem de pessoa real, contra o canon (K4) e o aviso de fan game |

## 4. Etapas

| Etapa | Entrega | Saída |
|---|---|---|
| A0 | tabela das 12 cores e brasões para sua aprovação | proposta no plano (anexo) |
| A1 | `colors` e `crest` no catálogo dos times; teste de que os 12 têm | catálogo + teste |
| A2 | brasão v2 (time) | carta de time S/M/L |
| A3 | busto de jogador e fundo do herói de assinatura (pro); conserto da amostra do guia vivo | carta de pro S/M/L |
| A4 | conferência no navegador (1440 e 390 px, chave ligada e desligada, contraste da camisa e do número), bíblia r8 | evidência `CARD-r4` com as 60 + 12 cartas |

Critérios: **K4 mantido** (nenhuma foto, avatar ou logo; nada baixado de fonte de pro/time); **100%** dos 60
pros e 12 times com a arte nova; dois pros do mesmo time nunca iguais; legível em S (tamanho do deck) e em
360 px; chave desligada → sem imagem da Valve no pro, carta continua completa; nenhuma dependência nova.

## 5. Perguntas

- **Q1**: Pro com busto genérico de jogador na cor do time e o herói de assinatura ao fundo (opção a)?
  **(recomendado)** Ou (b) sem o herói, (c) arte encomendada.
- **Q2**: Time com brasão v2 (cores do time + emblema genérico nosso), sem imitar o logo? **(recomendado)**
- **Q3**: Eu proponho as cores e os emblemas dos 12 times e você aprova a tabela antes do código (A0)?
  **(recomendado)**
- **Q4**: Corrigir junto a amostra do guia vivo e levar a bíblia à r8? **(recomendado)**

## 6. Decisão do dono (2026-12-01) e como fica

**Q2 mudada:** os times usam **cor e emblema originais**. Isso muda o K4 do PLAN-009 e a bíblia §1.2 **só para
times** (pros continuam sem foto, avatar ou retrato parecido). Para manter a mesma segurança das imagens de herói
e item, o logo segue o mesmo caminho:

- **Logo do time atrás da chave `DOTA86_ART=official`**: baixado por `tools/art_fetch.py` do OpenDota
  (`/api/teams/<id>` → `logo_url`, CDN da Steam) para `web/public/art/official/teams/` (fora do git), só PNG,
  hosts conferidos. Ligado em desenvolvimento e no playtest fechado; desligado no beta aberto até a revisão de IP.
  Aviso: "Imagens de heróis, itens e logos de times © Valve Corporation e das respectivas organizações."
- **Cores originais no catálogo** (`colors`, duas por time, tiradas do próprio logo e conferidas): valem com a
  chave ligada ou desligada. Sem a chave, o time mostra o brasão gerado nas cores originais (sem o desenho do logo).
- **Pro**: camisa nas cores originais do time e, no peito, o logo do time (com a chave) ou o brasão gerado.
- A Q3 (tabela proposta por mim) deixa de ser necessária: as cores vêm do logo.

Ids no OpenDota (conferidos em 2026-12-01): NaVi 36, Liquid 2163, OG 2586976, Spirit 7119388, Tundra 8291895,
iG 5, Alliance 111474, EG 8255756 (o id 39 virou "Shopify Rebellion"), Yandex 9823272, Aurora 9467224.
Edições históricas usam o logo atual da organização.

## 7. Execução (2026-12-01)

- **Catálogo**: `teams.json` ganhou `art_key` (id no OpenDota) e `colors` (duas cores, tiradas dos logos); o motor
  valida (`#RRGGBB`, duas) e exporta. Pros sem `art_key` (teste da API trocado: K4 vale só para pro).
- **`tools/art_fetch.py`**: baixa os logos (`/api/teams/<id>` → `logo_url`), só dos hosts da Steam e só PNG;
  manifesto com `teams`. 10/10 logos (12 times; Liquid e Spirit têm duas edições com o mesmo logo).
- **Front**: `art.js` (logo do time, herói de assinatura e logo no peito do pro, cores), `CardArt.jsx` (jogador
  genérico, brasão nas cores originais), `card-art.css` novo; aviso de direitos com os logos.
- **A3 (amostra do guia vivo)**: não era bug. A imagem do herói na `#/biblia` carrega sob demanda (`loading="lazy"`)
  e a captura tinha sido tirada antes; com a imagem carregada, a amostra mostra a arte oficial.
- **Achado nos logos**: o do OpenDota para **Aurora** traz o patrocinador **1XBET** (casa de apostas) num banner, e o
  da **OG** traz a Red Bull; o da **EG** vem num banner escuro. Decisão do dono (2026-12-01): Aurora fica com o brasão gerado (sem `art_key`) até haver um logo limpo; OG e EG ficam.
- Evidência: `.atena/evidence/CARD-r4.md`.

## 8. Foto original dos pros (decisão do dono, 2026-12-01)

Depois da entrega, o dono notou que nenhum pro tinha a imagem do jogador (era o jogador genérico, por K4) e decidiu:
**"vamos usar a foto original enquanto estivermos em testes"**. K4 deixa de valer para pros **só durante os testes**.

- **Fonte**: a foto do infobox da página do jogador na Liquipedia (miniatura de 480 px de `liquipedia.net/commons`),
  baixada por `tools/art_fetch.py` (API com gzip e uma chamada a cada 2 s, só esse host, só PNG/JPEG/WebP até 2 MB)
  para `web/public/art/official/pros/` (fora do git), atrás da chave `DOTA86_ART=official`.
- **Seed**: `pros.json` ganhou `art_key` (pros com o mesmo jogador dividem a foto: 60 cartas, 56 fotos), `photo`
  (título da página na Liquipedia, conferido pelo nome real) e `photo_focus` (altura do rosto, para o corte da carta).
- **Front**: com a foto, ela substitui o jogador genérico e o herói de fundo; sem a chave ou se a foto falhar, volta o
  jogador genérico. Aviso de direitos: "Fotos dos jogadores: Liquipedia, © dos fotógrafos."
- **Antes de lançamento aberto**: tirar as fotos (apagar a pasta ou desligar a chave) e rever esta seção.
- Evidência: `.atena/evidence/CARD-r5.md`.
