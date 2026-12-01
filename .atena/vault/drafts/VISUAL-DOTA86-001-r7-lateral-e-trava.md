---
id: VISUAL-DOTA86-001-r7-lateral-e-trava
title: Proposta de r7 da bíblia visual, §7 (Lateral do Guia e Painel de trava)
status: APROVADO e aplicado na bíblia r7 (2026-12-01, recomendação 2 do UI-guia-lateral-e-travas)
target: .atena/vault/canon/VISUAL-DOTA86-001-biblia-visual.md §7
evidence: .atena/evidence/UI-guia-lateral-e-travas.md
---

# Proposta: dois componentes novos

Só tokens existentes; nenhuma cor nova na matriz da §2.5.

| Componente | Regras |
|---|---|
| **Lateral do Guia** | painel pedra-900 à direita, borda esquerda pedra-600, 400 px (até 420 px ou a tela inteira quando cobre). Abre e fecha pelo botão "Guia" do topo (`aria-expanded`; contorno `--ouro` quando aberta); X e Esc fecham; o foco vai para o X ao abrir e volta ao botão ao fechar. ≥ 1600 px empurra o conteúdo; abaixo disso cobre por cima com fundo pedra-950 a 70% que fecha ao clicar. Fica abaixo do holofote e dos toasts; começar um tutorial fecha a lateral |
| **Painel de trava** | página trancada por conquista: Painel com borda `--ouro` a 40%, título "⚠ Página trancada", a conquista que abre em negrito, barra de 6 px em `--ouro` (passos feitos ÷ passos), lista de passos (pedra-800; feito com escudo em `--luz` e texto `--texto-2`; o que falta com "0/5", "faltam N cartas" ou "falta"), o título que a conquista dá e as ações "Ver o caminho no Guia" (primário) e "Conquistas". O menu mostra "trancada" por extenso (nunca só um ícone) |
