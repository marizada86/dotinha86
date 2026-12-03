---
id: PLAN-DOTA86-035
title: Janela da batalha com altura fixa
status: APROVADO em 2026-12-03 pelo dono ("Sim, aprovo e libero"), D1 a D4 nas recomendações
data: 2026-12-03
---

# PLAN-DOTA86-035 · Janela da batalha com altura fixa

## 1. Pedido
"Não gosto do campo aumentando e diminuindo de acordo com as lutas, deveria ser fixo."

## 2. Causa (lida no código)
O painel lateral tem altura pelo conteúdo: 0 a 3 lutas juntas no early, abates acumulando um por linha, resultado que
só aparece no fim da luta, compras de até 10 heróis e uma fila que cresce até 240 px. No celular o log fica acima das
escalações e empurra tudo.

## 3. Regra do desenho
**Nada muda de tamanho durante a partida.** O conteúdo troca dentro de caixas de tamanho fixo; só a fila rola.

## 4. Desenho recomendado

### 4.1 Computador (acima de 820 px)
O painel lateral tem a mesma altura do mapa, em três caixas:

| Caixa | Altura | Conteúdo |
|---|---|---|
| Escalações | fixa (como hoje) | 5 linhas por time |
| **Agora** | fixa | a luta, a loja ou a espera |
| **Histórico** | o resto | uma linha por confronto ou loja; rola por dentro |

**Caixa Agora, sempre com as mesmas posições:**
- **Cabeçalho** (1 linha): "Luta 4x4 no meio".
- **Dois lados com 5 lugares fixos** (posições 1 a 5): quem está na luta aparece com retrato e nome; quem não está
  deixa o lugar vazio; morto fica riscado. Ninguém muda de lugar.
- **Abates** (2 linhas): os mais recentes, com "+N" para os anteriores.
- **Resultado** (2 linhas): reservado desde o começo; diz "Luta em andamento…" até haver vencedor.
- **Early** (3 lutas juntas): três faixas fixas, uma por rota, só com ícones e o resultado curto.
- **Loja:** os mesmos 5 lugares por lado, com os ícones dos itens; o nome aparece ao passar o mouse, focar ou tocar.

**Histórico:** cada linha com altura fixa: minuto, quem venceu, dano e ícones à direita. O texto completo (torres que
caíram) abre ao clicar, dentro da própria caixa.

### 4.2 Celular
Mapa em cima e **um painel de altura fixa** com três abas: **Agora** (padrão), **Histórico** e **Times**. Os
controles continuam presos embaixo. A aba escolhida não muda sozinha.

### 4.3 Telas baixas
O mapa e o painel encolhem juntos, uma vez, ao abrir a janela. Abaixo da altura mínima (a definir na implementação,
em torno de 640 px) a janela rola, mas as caixas continuam sem mudar de tamanho.

## 5. Decisões

| # | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| D1 | Organização no computador | **Escalações, Agora fixo, Histórico** | juntar escalações e Agora numa caixa só (sobra mais histórico, mas contraria o "quadrado embaixo dos times") |
| D2 | Nomes dos itens | **Só ícone na loja, nome ao focar ou tocar** | nomes escritos, com rolagem dentro da caixa |
| D3 | Celular | **Três abas** | tudo empilhado em caixas fixas menores |
| D4 | Muitos abates | **2 linhas e "+N"** | todos, com rolagem própria |

## 6. Escopo
**Dentro:** `BattlePlayer.jsx`, `battle.css`, `timeline.js`, `check_battle.mjs`.
**Fora:** motor de lutas, duração das batidas, balanceamento, tela de resultado, revisão de partidas no formato antigo.

## 7. Aceite
- **A1** Um script percorre todas as batidas e a altura do painel, a do mapa e a posição dos controles não mudam
  (diferença de 0 px) a 1440×900, 1280×800 e 390×844.
- **A2** Sem rolagem da janela nesses três tamanhos durante a partida; sem rolagem horizontal.
- **A3** Nada de conteúdo cortado no pior caso: early com 3 lutas, 5x5 com 9 abates ou mais, loja com 10 heróis.
- **A4** Foco por teclado chega às abas, ao histórico e aos nomes dos itens; resultado anunciado a leitor de tela;
  cor nunca é o único sinal.
- **A5** Tutorial da Missão 1 e "rever um confronto" pela lista continuam funcionando (não verificados até aqui).
- **A6** `npm run test:battle`, `test:report` e `test:guide` passam.

## 8. Riscos
- 1280×800 é o caso apertado: o histórico pode mostrar poucas linhas.
- Nomes longos de herói precisam de corte com o nome completo disponível.
- O Guia aponta para `replay.map`, `replay.phase` e `replay.skip`: não renomear.

## 9. Ordem
1. Alturas fixas e caixa Agora no computador. 2. Histórico compacto. 3. Abas no celular. 4. Medição e telas.
Um lote só; commit apenas com autorização.
