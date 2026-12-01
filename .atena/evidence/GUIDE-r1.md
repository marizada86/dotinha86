---
id: GUIDE-r1
spec: SPEC-DOTA86-011 (G0 e G1: marcas, Holofote, Balão e a tarefa "Montar o primeiro time")
date: 2026-11-30
tool: tools/guide_shots.py (Playwright + Edge), um jogador novo por tela e tarefa
images: .atena/generated/guide-r1-final e guide-r1-g0 (repetição depois das marcas da Coleção, Loja e Oficina); fora do git; um print por passo, 1440 × 900 e 390 × 844
---

# GUIDE-r1: fatia vertical do modo tutorial

## Resultado do percurso

| Tela | Tarefa | Passos | Falhas |
|---|---|---|---|
| 1440 × 900 | Montar o primeiro time | 7 | 0 |
| 1440 × 900 | Demonstração do guia vivo (`#/biblia`) | 3 | 0 |
| 390 × 844 | Montar o primeiro time | 8 (o 1º passo em duas etapas: abrir o menu, depois Decks) | 0 |
| 390 × 844 | Demonstração do guia vivo | 3 | 0 |

Erros de console: só os 401 do `/api/me` antes do login (esperados). `npm run test:guide`: 54 marcas no código
(inclui as abas da Coleção e da Oficina), 1 tarefa, 7 passos, 0 marcas pendentes. `npm run test:cards` continua ok. Build de produção ok (no contêiner `web`).

## O que os prints mostram

- **Passo 1 (Decks no menu):** no computador, o holofote no item do menu. No celular, primeiro no botão do menu
  com "No celular, abra o menu primeiro."; com o menu aberto, no item Decks.
- **Passo 2 (Preencher com a coleção):** recorte no botão; o clique monta o time de verdade (toast "Time montado").
- **Passo 3 (lanes):** recorte na Pos 1, balão à direita, sobre as lanes seguintes.
- **Passo 4 (linha do tempo):** no celular, o alvo rola para ficar acima da folha do balão.
- **Passo 5 (Poder):** figura "Early + Mid + Late = Poder" com os glifos de torre.
- **Passo 6 (Salvar):** só o botão é clicável; salvar avança.
- **Passo 7:** balão no centro, "Time pronto", Concluir.

## Critérios

| ID | Estado |
|---|---|
| GT2 | parcial: a tarefa da G1 passa em 1440 e 390 px; falta o resto dos capítulos |
| GT3 | ok na G1: Sair, Esc e troca de página fecham; o percurso termina sem tela bloqueada |
| GT5 | ok na G1: a tarefa não tem ação destrutiva; Salvar é feito pelo jogador |
| GT6 | parcial: foco, Esc e setas, texto em `aria-live`, movimento reduzido no CSS; contraste da folha conferido só visualmente |
| GT1, GT4, GT7 | dependem da G2 e da G5 |

## Correções feitas durante a rodada

- Seta do balão cortada pelo `clip-path` do `.panel`: o cartão chanfrado passou para dentro e a seta ficou fora.
- Celular: a linha do tempo ficava atrás da folha do balão; o alvo agora rola para cima dela.
- (Antes da rodada, na revisão do código) passos de rota bloqueariam o próprio item do menu: agora deixam o recorte clicável.
