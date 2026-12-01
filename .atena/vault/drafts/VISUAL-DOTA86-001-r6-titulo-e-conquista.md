---
id: VISUAL-DOTA86-001-r6-titulo-e-conquista
title: Proposta de r6 da bíblia visual, §7 (Título da conta e Cartão de conquista)
status: APROVADO e aplicado na bíblia r6 (2026-12-01, recomendação 3 do K-DOTA86-013)
target: .atena/vault/canon/VISUAL-DOTA86-001-biblia-visual.md §7 e §5
origin: PLAN-DOTA86-013 (K3)
---

# Proposta: dois componentes novos

Feitos na K3 só com tokens existentes. **Nenhum token novo; nenhuma cor nova na matriz da §2.5.**

| Componente | Regras |
|---|---|
| **Título da conta** | etiqueta com o texto do título na cor da raridade da conquista (`--comum`, `--rara`, `--epica`, `--lendaria`), fundo pedra-900 com 12% da cor, borda com 55% da cor, chanfro de 3 px, Barlow Semi Condensed 600 13 px (12 px na versão pequena). A raridade vai escrita para leitor de tela e na dica (nunca só pela cor). Aparece no topo, na lista de oponentes e no ranking |
| **Cartão de conquista** | painel pedra-800 com borda pedra-600; desbloqueada: borda com 60% da cor da raridade do título e selo "Desbloqueada" em `--luz`; bloqueada: mesmo contraste (sem esmaecer, a condição é texto ativo) e "Bloqueada" por extenso; barra de progresso de 6 px em `--ouro` quando a meta passa de 1; rodapé com o título; secreta mostra "???" até desbloquear |

Contraste: o texto do título fica sobre ~pedra-900, e todas as raridades passam de 4,5:1 nesse fundo (rara e épica
5,9; §2.5). Ícones: o sprite não tem cadeado nem troféu; enquanto não tiver, Arena trancada usa `alert`,
conquista desbloqueada `throne` e bloqueada `chest` (§5).

Correção junto: `achievements.css` usava `--muted` (token que não existe, caía em cinza fixo) e esmaecia o cartão
bloqueado (fere a regra 3 da §2.5). Os dois saíram.
