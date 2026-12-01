---
id: CARD-r2
spec: SPEC-DOTA86-010 (fase C2)
date: 2026-11-30
tool: tools/ui_shots.py + captura por seção (Playwright + Microsoft Edge), conta de teste e2e159567
images: .atena/generated/card-r2c2 (guia vivo #/biblia por seção e grade da Coleção, 1440 px e 390 px). Fora do git.
---

# CARD-r2: moldura da bíblia, arte procedural e guia vivo

## O que entrou

| Peça | Arquivo |
|---|---|
| Tokens da bíblia (§11) no `:root`, ao lado dos nomes antigos; `prefers-reduced-motion` zera as durações | `web/src/styles.css` |
| Fontes OFL locais (Cinzel 700, Barlow 400/600, Barlow Semi Condensed 600/700, subconjunto latin) + licenças | `web/public/fonts/` |
| Ícones próprios em sprite único: atributos (punho, flecha, olho em losango, triângulo universal), torres 1–3, mini mapa de posição, bigorna | `web/src/icons.svg`, `web/src/Icons.jsx` |
| Resolvedor único da arte (`artFor`), pronto para a C3 | `web/src/art.js` |
| Arte procedural em SVG: gradiente do atributo, pedra entalhada pelo id, monograma em Cinzel; pro com silhueta; time com brasão heráldico; faixa de edição | `web/src/CardArt.jsx` |
| Moldura chanfrada S / M / L: borda por raridade (Comum em pedra lisa), gema com forma própria, gradiente no topo (Rara+), brilho parado e ornamentos de canto (Épica+), borda dourada dupla e reflexo a cada 6 s (Lendária), durabilidade segmentada, selo de forjada com bigorna, texto de regra no L | `web/src/Card.jsx`, `web/src/styles.css` |
| Guia vivo `#/biblia` (fora do menu): ícones + 4 tipos × 4 raridades × 3 tamanhos com dados reais do catálogo | `web/src/pages/Bible.jsx`, `web/src/main.jsx` |
| `rules.rarity_durability` exportado pelo motor (o guia não inventa durabilidade) | `engine/dota86/export.py` |

## Critérios

| Critério | Resultado |
|---|---|
| **K1** números batem com o motor | 9/9 (`npm --prefix web run test:cards`); motor 71 OK, API 66 OK, build OK |
| **K2** legível em S/M/L e 360–390 px | Coleção no celular: 2 colunas de 168 px; trio inteiro; L com 320 px no guia |
| **K3** carta nunca quebra | sem imagem nesta fase: arte sempre procedural |
| **K4** sem foto de pro nem logo de time | pro = silhueta genérica; time = brasão gerado |
| **K5** nada só por cor | raridade por extenso no topo + gema com forma; atributo com glifo e sigla; fase forte com borda e dica |
| Movimento | só a Lendária se move (reflexo); some com `prefers-reduced-motion` |

## Achados

| # | Achado | Estado |
|---|---|---|
| C2-1 | Itens com `category: "universal"` (22) não mostravam atributo: o herói usa `uni` | Corrigido: normalizado para `uni` em `cardStats` e `attrOf` |
| C2-2 | Heróis de perfil `push` (12) destacavam o Late como fase forte | Corrigido: sem fase destacada; o push fica em destaque e aparece "perfil push" |
| C2-3 | No L, o viewBox fixo dobrava monograma e brasão | Corrigido: viewBox segue a proporção de cada tamanho |
| C2-4 | Brasões do mesmo time em tamanhos diferentes dividiam o `id` do recorte e a partição sumia | Corrigido: `id` único por instância |

## Lacunas da bíblia

> **Aprovadas pelo dono em 2026-11-30** e registradas na VISUAL-DOTA86-001 r3 (itens 1–3; o 4 fica como está).

1. **Universal**: a §2.3 só define Força, Agilidade e Inteligência. Usei glifo de triângulo e a cor `--texto`
   (neutra, sem significado novo). Proposta: registrar isso na §2.3 e na §5.
2. **Cor da posição** (§6.6 fala em "fundo da cor da posição" para o pro): não há tokens de posição. Usei o fundo
   neutro com silhueta. Proposta: manter neutro e tirar a menção da §6.6.
3. **Barra de XP do pro** em `--texto-2` (nenhuma cor de significado serve). Proposta: registrar na §6.2.
4. O contorno de seleção (`--ouro`, 2 px, deslocado 2 px) é retangular em volta da carta chanfrada.

## Fica para depois

- O resto da fase 1 da SPEC-009 (navegação, componentes base, migração das cores antigas do site).
- Selo **NOVA** e estado "não descoberta" (silhueta do álbum) dependem da Coleção (fase 4).
- O tamanho S ainda não é usado em nenhuma tela (entra no seletor de carta dos Decks).
