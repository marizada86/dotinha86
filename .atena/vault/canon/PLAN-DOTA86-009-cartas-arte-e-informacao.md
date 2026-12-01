---
id: PLAN-DOTA86-009
title: Cartas personalizadas — informação de jogo e arte por personagem
status: APROVADO r1 (2026-11-30, dono: "aprovado"; Q1–Q4 conforme as recomendações)
date: 2026-11-30
base: VISUAL-DOTA86-001 §1.2 e §6 (bíblia visual), PLAN-DOTA86-008 Q4 e Fase 1 (moldura nova), PLAN-DOTA86-001 D3 e §9 (IP)
altera_canon: VISUAL-DOTA86-001 §1.2 e §6.6; PLAN-DOTA86-008 Q4 (só se a Q1 abaixo for aprovada como "a" ou "b")
---

# Cartas personalizadas: informação de jogo e arte por personagem

> **Decisões do dono (2026-11-30, "aprovado"):** Q1 (a) híbrido com a chave `DOTA86_ART`: imagens oficiais só
> para heróis e itens, desligadas no beta aberto até a revisão de IP; Q2 (a) imagens baixadas para pasta fora do
> git; Q3 (a) pros com silhueta e times com brasão gerado; Q4 (a) ordem C1 → C2 → C3 (→ C4 com a Coleção).
> Execução em `SPEC-DOTA86-010`.

## 0. Resumo

Duas coisas, independentes:

1. **Informação**: cada carta passa a mostrar os números que decidem a partida, já calculados para a cópia
   que o jogador tem (raridade, nível, potencial), na anatomia da bíblia (§6). Isso não tem risco e vale de
   qualquer jogo — **faço primeiro**.
2. **Arte**: um **slot de arte trocável** na carta, com três fontes possíveis atrás de um único resolvedor:
   procedural (hoje, canon), **imagem oficial do Dota 2 via CDN público** (o que o dono pediu) e arte
   própria (futuro). A fonte escolhida é configuração, não código espalhado.

O ponto de atenção: **o canon atual proíbe retratos e ícones oficiais** (VISUAL-001 §1.2, PLAN-008 Q4 "a").
Usar as imagens públicas exige o dono reabrir essa decisão (Q1). Recomendo um meio-termo (§3.3).

## 1. Estado atual

- `web/src/Card.jsx`: só texto — tipo, nome, raridade, potencial, durabilidade, selos. **Nenhum número de jogo**
  (early/mid/late, atributos de item, assinaturas do pro, tática do time) aparece na carta.
- A moldura da bíblia (§6.1, 168 × 236, gema por raridade, glifo de atributo) ainda não foi implementada
  (Fase 1 do PLAN-008).
- O catálogo (`data/seed/*.json`) já tem tudo o que a carta precisa mostrar; o `cardInfo` do front já
  devolve o `def` de cada carta.

## 2. Informação na carta (o que mostrar, por tipo)

Regra geral: **número efetivo da sua cópia**, não o base. Se a cópia está abaixo do requisito, mostra o valor
reduzido e o motivo ("70% · requer Épica"), como manda a bíblia §6.2.

| Tipo | Topo | Faixa central (o que decide o trunfo) | Rodapé |
|---|---|---|---|
| **Herói** | glifo do atributo (punho/flecha/olho) + gema | **trio early · mid · late** já × potencial, com a fase forte destacada (perfil `early/mid/late`); posições (mini-mapa 1–5); push e farm como 2 ícones pequenos | potencial / requisito |
| **Pro** | posição (mini-mapa) + gema | **nível / teto** com barra de XP; **3 assinaturas** (mini monogramas ou mini retratos dos heróis do `signature_pool`) — é o que dá o bônus de sinergia | time + faixa de edição ("TI1 2011") |
| **Item** | glifo da categoria + tier (inicial/completo) | **atributos** (+12 Força…), **passiva** em texto curto ("+6 no Late"), push se houver | custo em ouro · durabilidade segmentada |
| **Time** | gema | **tática assinatura** (com a fase favorecida) e o bônus por nº de pros do time no deck (1→5) | edição · potencial |

Tamanhos (bíblia §6.3): **S** só gema + nome + um número (o mais relevante: fase forte do herói, nível do pro,
atributo principal do item); **M** a tabela acima; **L** (detalhe) tudo + texto de regra + "combina com"
(pros que têm esse herói como assinatura, itens do atributo dele).

Implementação: uma função pura `cardStats(cat, card)` em `web/src/cardStats.js` devolve os números já
efetivos; o `Card` só desenha. Os valores batem com `engine/dota86/power.py` (teste de paridade com 5 cartas
de exemplo, para o front nunca mostrar um número que o motor não usa).

## 3. Arte por personagem

### 3.1 Fontes públicas conferidas (2026-11-30)

| Fonte | O que dá | Conferido |
|---|---|---|
| **OpenDota `GET /api/constants/heroes`** | por herói: `name` (`npc_dota_hero_antimage`), `img` (retrato horizontal) e `icon` (ícone pequeno) | 200 OK |
| **OpenDota `GET /api/constants/items`** | por item: `img` | 200 OK |
| **CDN da Steam** `cdn.cloudflare.steamstatic.com/apps/dota2/images/dota_react/heroes/{nome}.png` e `/items/{nome}.png` | os PNGs em si (os caminhos acima apontam para cá) | 200 image/png (`antimage`, `heart`) |
| OpenDota `/api/pro_players`, `/api/teams` | avatar da Steam do jogador e `logo_url` do time | **não recomendo usar** (ver 3.2) |
| Liquipedia | fotos de pros e logos | licenças variadas por imagem, exige atribuição; **não recomendo** |

O mapeamento é direto: o importador (`tools/opendota_import.py`) já lê o OpenDota; basta guardar o
`npc_dota_hero_*` / nome interno do item no seed (campo novo `art_key`) para os 60 heróis e 76 itens.

### 3.2 Risco (por tipo de carta)

- **Heróis e itens**: as imagens são **arte da Valve**. São públicas, mas não são livres. Uso em fan game
  sem cobrança é comum e tolerado; com **Marizetes por doação comprando DOTA86+**, o jogo passa a ter
  receita ligada às cartas — é exatamente o ponto que o PLAN-001 §9 marcou para revisão.
- **Pros**: são **pessoas reais**. Foto/avatar = direito de imagem, risco maior que o da Valve e sem ganho
  de jogo. Mantém silhueta + posição (bíblia §6.6).
- **Times**: logo é marca registrada de cada organização. Mantém brasão geométrico gerado.

### 3.3 Opções

| | Opção | Prós | Contras |
|---|---|---|---|
| **a** | **Híbrido com chave**: imagens oficiais só para **heróis e itens**, atrás de `DOTA86_ART=official`; padrão `procedural`. Ligado em dev e no playtest fechado; desligado no beta aberto até a revisão de IP | o dono vê e testa as cartas com cara de Dota já; reverter é trocar uma variável; pros e times ficam sem risco | exige alterar a bíblia §1.2 e a Q4 do PLAN-008 (com a ressalva da chave) |
| b | Oficial em todo lugar, inclusive produção | máximo reconhecimento | contradiz D3 e §9 sem revisão; difícil de desfazer depois que jogadores se acostumam |
| c | Manter só procedural (canon atual) | zero risco | as cartas ficam menos reconhecíveis — é o que motivou o pedido |
| d | Arte própria (encomenda ou IA revisada) | resolve de vez | custo/tempo; IA tem risco de imitar o estilo oficial (PLAN-008 Q4 c) |

### 3.4 Como fica tecnicamente (opção a)

- **Resolvedor único** `artFor(cat, card, size)` → `{ kind: "image", src } | { kind: "procedural", seed, monogram, color }`.
  O `Card` nunca monta URL sozinho; trocar de fonte é mudar o resolvedor.
- **Cópia local, não hotlink**: `tools/art_fetch.py` baixa os PNGs uma vez para `web/public/art/official/`
  (pasta no `.gitignore`, não entra no repositório) e grava `art_manifest.json` com origem e data.
  Hotlink direto da Steam faz o site depender do CDN deles e manda o IP do jogador para terceiros.
- **Fallback sempre**: imagem ausente ou chave desligada → arte procedural. A carta nunca quebra.
- **Tratamento visual** para combinar com "pedra e brasa": recorte dentro da moldura chanfrada, leve
  dessaturação + vinheta na cor do atributo, gema e faixa de edição por cima. Não copiar a moldura do cliente.
- **Aviso** de fan game (bíblia §1.2) permanece; acrescentar "Imagens de heróis e itens © Valve" quando a
  chave estiver ligada.
- Nenhuma dependência nova (Python `urllib` + `json`, front só `<img>`).

## 4. Fases

| Fase | Conteúdo | Saída |
|---|---|---|
| **C1. Números** | `cardStats.js` + teste de paridade com o motor; nova faixa central por tipo no `Card` atual | testes verdes + capturas `CARD-r1` |
| **C2. Moldura** | moldura da bíblia §6.1 (S, M, L), glifos de atributo, gema por raridade, slot de arte com procedural | é a Fase 1 do PLAN-008 para a carta; guia vivo `#/biblia` |
| **C3. Arte** (se Q1 = a) | `art_key` no seed, `tools/art_fetch.py`, resolvedor, chave `DOTA86_ART`, tratamento visual | capturas com e sem a chave; evidência `CARD-r2` |
| **C4. Detalhe L** | painel de detalhe com "combina com" e texto de regra | entra com a Fase 4 (Coleção) do PLAN-008 |

Critérios de aceite: **K1** todo número da carta bate com o motor (teste); **K2** carta legível em S/M/L e em
360 px; **K3** sem imagem → procedural, nunca carta quebrada; **K4** nenhuma foto de pro nem logo de time;
**K5** acessível (U1–U3 do PLAN-008: atributo e raridade nunca só por cor).

## 5. Questões para o dono

- **Q1. Fonte da arte.** (a) **Híbrido com chave: oficial só para heróis e itens, desligado no beta aberto
  até a revisão de IP** **(recomendado)** · (b) oficial em todo lugar · (c) só procedural · (d) arte própria.
- **Q2. Imagens baixadas ou hotlink?** (a) **baixar com `tools/art_fetch.py` para pasta fora do git**
  **(recomendado)** · (b) hotlink do CDN da Steam.
- **Q3. Pros e times.** (a) **silhueta + posição e brasão gerado, sem fotos nem logos** **(recomendado)** ·
  (b) avatar da Steam do pro / logo do OpenDota.
- **Q4. Ordem.** (a) **C1 (números) primeiro, depois C2 e C3** **(recomendado)** · (b) arte primeiro.

Se aprovado, este plano vira canon e gera a **SPEC-DOTA86-010** (C1–C3), e a bíblia ganha a ressalva da
chave em §1.2 e §6.6.
