---
id: UI-r5
spec: SPEC-DOTA86-009 (fase 5)
date: 2026-11-30
tool: tools/ui_shots.py + roteiro de interação da Loja e da Oficina (Playwright + Microsoft Edge) + roteiro de transbordo
images: .atena/generated/ui-r5 (páginas), ui-r5-int (baú tremendo, virando, resumo, carta avulsa, abas da Oficina, celular). Fora do git.
contas: o baú grátis foi aberto em contas de dev novas (ui_r5_loja, ui_r5_loja2); na conta e2e159567 só se abriu o seletor e se cancelou a compra.
---

# UI-r5: Loja com abertura encenada e Oficina em abas

## O que entrou

| Peça | Arquivo |
|---|---|
| **Abertura de baú como momento** (bíblia §8): baú treme 300 ms com a luz da maior raridade → cartas viradas caem na mesa → cada uma vira (420 ms, 250 ms entre elas; Épica e Lendária param 600 ms) com brilho da raridade; **Pular** sempre; movimento reduzido mostra direto | `web/src/pages/Shop.jsx`, `styles.css` |
| Selo **NOVA** na primeira cópia de cada carta e **resumo** no fim ("7 cartas · 7 novas no álbum · 2 Épica, 3 Rara, 2 Comum · +N itens forjáveis na Oficina") | `Shop.jsx` |
| **Carta avulsa pelo seletor de carta** (um botão por tipo; a carta aparece como a cópia Comum que se compra; motivo "nova para o álbum / você já tem") e modal com o preço; sai o `<select>` de 136 opções | `Shop.jsx` |
| Contadores do dia com anel (grátis, comprados, avulsas); "Gasta Pontos · você tem N" | `Shop.jsx` |
| **Oficina em abas** Forja · Fusão · Reparo · Treino, com contador no rótulo; link direto `#/combate?treino` (o detalhe do álbum já abre a aba certa) | `web/src/pages/CombatShop.jsx`, `Collection.jsx` |
| **Fusão** lado a lado: "Carta + Carta → Carta da raridade seguinte", "2 × Comum → 1 Rara", custo no botão | `CombatShop.jsx` |
| **Reparo**: lista com barra segmentada e "Reparar · N Fragmentos" ou "Queimar outra carta" pelo seletor ("doa 2 → fica 3/4") com modal de prévia | `CombatShop.jsx` |
| **Treino**: "Gastar 10 / 50 / 100" com a prévia "+250 XP → nv 4 (teto 10)"; botão desabilitado com o motivo (Fragmentos ou limite do dia) | `CombatShop.jsx` |
| API: a coleção informa `trained_today` do pro (zera no dia seguinte, mesma regra do treino); o motor exporta `xp_per_level_step` para a prévia | `api/game/views.py`, `engine/dota86/export.py`, teste `TrainingPreviewTests` |

## Critérios

| Critério | Resultado |
|---|---|
| Abertura | baú grátis de conta nova: treme → 7 viradas → ~3 s até o resumo com duas Épicas; selos NOVA 7/7 |
| Carta avulsa | 60 heróis no seletor; modal "Uma cópia Comum de Anti-Mage (Herói) por 40 Pontos"; sem Pontos, os botões ficam desabilitados |
| Oficina | aba aberta pelo link (Treino 8); prévia de treino "+50 XP → nv 3 · +250 XP → nv 4 · +500 XP → nv 5"; Reparo 12 itens |
| U5 360 / 768 / 1440 | sem transbordo em todas as páginas |
| U7 movimento reduzido | abertura vai direto ao resultado |
| Suítes | API 75 OK, motor OK, paridade 9/9, build OK |

## Observações

- A prévia do treino repete no front a regra de `economy.level_from_xp` (com o passo vindo do motor). Se a curva mudar
  de forma (não só de passo), a função `levelFromXp` em `CombatShop.jsx` precisa acompanhar.
- O NOVA da abertura compara com a coleção carregada antes de abrir; o NOVA do álbum (fase 4) segue no navegador.
