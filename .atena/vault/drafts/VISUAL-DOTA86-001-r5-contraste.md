---
id: VISUAL-DOTA86-001-r5-contraste
title: Proposta de r5 da bíblia visual, §2.5 (contraste conferido em todos os fundos)
status: APROVADO e aplicado na bíblia r5 (2026-12-01, COORD-DOTA86-001 D11)
target: .atena/vault/canon/VISUAL-DOTA86-001-biblia-visual.md §2.5
evidence: .atena/evidence/UI-r7.md
---

# Proposta: §2.5 em matriz

Hoje a §2.5 lista o contraste só sobre `--pedra-800`. A fase 7 mediu todos os fundos que existem. Os números abaixo
foram calculados pela fórmula WCAG 2.x a partir dos tokens de `styles.css`, e as misturas foram resolvidas como
`color-mix(in srgb)`. **Nenhum token muda de cor.** A proposta só registra onde cada cor pode ser usada como texto.

## 2.5 Contraste conferido (WCAG 2.x)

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
