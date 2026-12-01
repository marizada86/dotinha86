---
id: SPEC-DOTA86-011
title: Guia do jogador e modo tutorial por tarefa (PLAN-DOTA86-010)
status: EM EXECUÇÃO (G0 e G1 feitas em 2026-11-30)
date: 2026-11-30
---

# SPEC-DOTA86-011: Guia e modo tutorial

Executa o PLAN-DOTA86-010 (aprovado, Q1–Q8 = (a)) seguindo a VISUAL-DOTA86-001 r4 (Holofote e Balão de guia).
Cada fase fecha com evidência `.atena/evidence/GUIDE-rN.md` e os critérios GT1–GT7 que se aplicam.

## Fases

| Fase | Estado | Evidência |
|---|---|---|
| G0. Marcas `data-guide` + checagem | **feita** (2026-11-30): 54 marcas em menu, Início, Coleção, Decks, Jogar PvE, Replay, Loja, Oficina e guia vivo. As da Coleção, Loja e Oficina entraram depois do commit `faf7c0c` (fase 5 da UI), para não colidir com aquela frente | `npm run test:guide` |
| G1. Fatia vertical (Holofote, Balão, provedor + tarefa "Montar o primeiro time") | **feita** (2026-11-30), aguardando o ok do dono sobre visual e ritmo | [GUIDE-r1](../../evidence/GUIDE-r1.md) |
| G2. Guia: `GET/POST /api/guide`, `Player.guide` (migração 0008), página `#/guia`, cartão no Início, convite no 1º acesso | a fazer | — |
| G3. Capítulo 1 (1.1–1.5) + teste Playwright do capítulo | a fazer | — |
| G4. Capítulo 2 (2.1–2.5) | a fazer | — |
| G5. Playtest (SPEC-007 atualizada: guia ligado, registra quem aceitou e onde saiu) | a fazer | — |

## Peças (G0–G1)

| Peça | Arquivo |
|---|---|
| Catálogo de marcas (convenção `pagina.elemento`) e marcas pendentes | `web/src/guide/anchors.js` |
| Roteiros (capítulos → tarefas → passos) e a demonstração do guia vivo | `web/src/guide/tasks.js` |
| Provedor (`ctx.guide.start(id)`), Holofote, Balão, figuras, `BalloonSample` | `web/src/guide/Guide.jsx`, `guide.css` |
| Marcas nos componentes | `main.jsx` (`nav.<id>`, `nav.menu`), `ui.jsx` (Abas com `guide` → `x.<aba>`, ação do Estado vazio com `guide`), `Dashboard.jsx`, `Collection.jsx`, `Decks.jsx`, `Pve.jsx`, `ReplayBoard.jsx`, `Shop.jsx`, `CombatShop.jsx`, `Bible.jsx` |
| Checagem estática (marca existe no código, alvo no catálogo, texto ≤ 160, `advance` válido) | `web/scripts/check_guide.mjs` (`npm run test:guide`) |
| Percurso com jogador novo, print por passo, falha se um passo não avançar em 10 s | `tools/guide_shots.py` |
| Botão provisório "Guia: montar o primeiro time" no Início (sai na G2) | `Dashboard.jsx` |

## Regras do motor do tutorial (decididas na G1)

- O passo de rota já satisfeito é pulado (nos dois sentidos); trocar para outra página fecha o tutorial. A troca é
  lida no ciclo seguinte para respeitar a guarda de "alterações não salvas".
- Item do menu escondido (celular): o holofote vai para o botão do menu e o balão diz "No celular, abra o menu
  primeiro."; ao abrir, passa para o item.
- Passo de clique: só o recorte recebe clique, o tutorial avança depois que o jogo processa o clique. Alvo
  desativado ou ausente por 0,9 s: aparece Próximo com a explicação.
- No celular o alvo rola para ficar acima da folha do balão (reserva de 260 px).
- Teclado: Esc sai, → avança (só em passo de leitura), ← volta; foco vai para Próximo ou para o alvo do clique.
  Com um `<dialog>` do jogo aberto, o teclado fica com ele.
- O overlay expõe `data-guide-step`, `data-guide-target` e `data-guide-via` para os testes.
