---
id: GUIDE-r2
spec: SPEC-DOTA86-011 (G2 e G3; G4 parcial)
plan: PLAN-DOTA86-010 r2 (capítulos da D7 do COORD-DOTA86-001), PLAN-DOTA86-012 (início sem cartas)
date: 2026-12-01
tool: tools/guide_shots.py (Playwright + Edge), contas novas guia_r2a_desktop e guia_r2a_mobile
images: .atena/generated/guide-r2 (fora do git)
---

# GUIDE-r2: o Guia de verdade e o caminho do colecionável

## Como foi medido

`python tools/guide_shots.py --out .atena/generated/guide-r2 --user guia_r2a`

Em 1440 × 900 e 390 × 844, uma conta nova faz o caminho inteiro na ordem do guia. Cada tutorial é aberto pela
página `#/guia` ("Mostrar como"), como o jogador faria. O script fotografa cada passo e avança como o jogador
(Próximo ou clique no destaque). Entre as tarefas ele só abre o resto do pacote inicial. No fim, lê o progresso no
servidor (`GET /api/guide`).

## Resultado

| Medida | Resultado |
|---|---|
| Tarefas percorridas | 13 do guia + a demonstração, nas 2 telas |
| Passos fotografados | **133, nenhuma falha** (nenhum passo deixou de avançar em 10 s, nenhum alvo deixou de aparecer) |
| Console | só os 4 erros 401 de antes do login |
| Progresso no servidor ao fim (as 2 telas) | **8/13 feitas**: pacote, cartas, Forja, Fusão (vista), economia, primeiro time, primeira partida, baú grátis. As outras 5 dependem de jogar mais (vencer o Amador, ter desgaste, treinar, fundir de fato, comprar baú temático), como esperado |
| Convite no 1º acesso | aparece no Início ("Primeira vez no Dota86?" · Mostrar · Agora não), acima da Missão 1 |
| Celular | itens do menu escondido passam primeiro pelo botão do menu; o topo cabe em 2 linhas (F7) |

## Critérios

| # | Situação |
|---|---|
| GT1 | **ok**: convite no 1º acesso; "Agora não" grava `dismiss: invite` no servidor e não volta (teste da API) |
| GT2 | **ok nos Capítulos 1 e 2** (1440 e 390 px). O Capítulo 3 percorre sem falha, mas com conta nova: os alvos de Reparo e Treino caem no "não está na tela agora → Próximo". Falta a passada com conta que tenha desgaste, Fragmentos e repetidas (G4, GUIDE-r3) |
| GT3 | ok (Esc, Sair e troca de página, já medidos na G1; nada mudou nessa parte) |
| GT4 | **ok**: o "Feita" é calculado no servidor (`api/game/guide.py`, 4 testes); os ids são conferidos contra o front em `npm run test:guide` |
| GT5 | ok: Forja e Fusão avisam o custo antes; Reparo, Treino, Queima e baú temático só mostram ("a decisão é sua"), e a compra do temático passa pelo modal |
| GT6 | **ok no teclado** (F9 da UI-r7): o Tab fica preso no balão e, no passo de ação, alterna entre o alvo e o balão |
| GT7 | depende do playtest (G5) |

## Observações

- Na primeira rodada, no celular, o roteiro da Forja pulou da captura do passo 1 para a do passo 3. Repetido em
  seguida (`--tasks open-starter,forge`), passou pelos 4 passos nas duas telas. Fica como ponto a observar: se
  voltar, o suspeito é o tempo entre a troca de página e o clique na aba.
- Depois desta rodada, o botão "Abrir os 5 restantes" passou a dizer "Abrir os 5" quando nenhum baú foi aberto.
