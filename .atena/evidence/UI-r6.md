---
id: UI-r6
spec: SPEC-DOTA86-009 (fase 6: Início, Partidas, DOTA86+)
date: 2026-11-30
tool: tools/ui_shots.py e roteiro de rota (Playwright + Edge), contas e2e159567 (com partidas) e ui_novo_r6 (nova)
images: .atena/generated/ui-r6 e ui-r6-novo (fora do git)
---

# UI-r6: Início, Partidas e DOTA86+

## Início
| Antes | Agora |
|---|---|
| Três painéis iguais; nenhuma ação principal | **Próximo desafio** no topo: etapa, time e heróis do bot, recompensa da 1ª vitória, "Você 616 × Bot 665" e **Desafiar**. Circuito completo vira "Jogar de novo" com o trono |
| Muro de 8 contadores em prosa | **Tarefas do dia** com anéis de progresso (baú grátis, Forja, partidas com recompensa cheia, baús comprados, cartas avulsas); cada uma leva à página certa; o limite DOTA86+ fica na dica |
| Painel "Carteira" repetindo o topo | removido (moedas só no topo, bíblia §7) |
| Linhas "Vitória · bot · replay" | fichas de partida com ícone, motivo, fase e "há 3 min" |
| Tabela de decks | cartões com tática, poder, itens desgastados e Reparar/Editar |
| Jogador sem deck | estado vazio "Montar meu primeiro time" |
| Pré-visualizações pedidas uma a uma | pedidos em paralelo |

## Partidas
| Antes | Agora |
|---|---|
| Tabela com data longa e "trono/barra" | fichas (resultado com ícone, "por pontos · Late", adversário, Pontos e Fragmentos com ícone, "há 9 min") |
| Replay abaixo da tabela | rota própria `#/partidas?id` com "← Partidas"; o link do Início abre direto |
| Sem filtro | Todas / Vitórias / Derrotas com contagem |

## DOTA86+ e Marizetes
| Antes | Agora |
|---|---|
| Limites gratuitos copiados no front (`free = {...}`) e "150%" fixo | vêm da API (`vip_offer.free_limits`, `vip_offer.first_clear_mult`, de `economy.py`) — fecha o G12 do plano |
| Tabela de comparação | dois cartões Gratuito × DOTA86+ (borda dourada), com "seu plano" |
| Estado da compra em texto | etapas Orçamento → Confirmar → Entregando → Ativo e contagem regressiva do orçamento |

## Verificação
- Build ok; API 74 testes ok.
- Navegador: Início com conta cheia e nova (computador e celular), Partidas com filtro e rota de replay (abre, volta,
  filtra), DOTA86+ com a carteira desligada. Sem erro de console além do 401 antes do login.
- Correção durante a revisão: a ficha de partida ocupava 3 linhas e esticava o painel vizinho; resultado e motivo
  agora ficam na mesma linha.

## Não verificado
- Etapas da compra com a carteira ligada: depende do central (SPEC-DOTA86-006); a lógica de estados não mudou.
