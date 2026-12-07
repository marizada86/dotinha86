---
id: PLAN-DOTA86-066-r1
title: "Elenco: tela dos pro-players e do Patrocínio"
status: APROVADO pelo dono em 2026-12-07 com as recomendações E1 a E8. Lotes liberados um a um; nenhum liberado ainda. Nada implementado, commitado ou publicado.
---

# PLAN-DOTA86-066 — Elenco

## 1. Pedido

Uma área com as informações de Patrocínio e as opções de evoluir carta de pro-player: uma entrada do menu só para o que se faz com essas cartas.

## 2. O que existe hoje (conferido no código)

| Ação | Onde está | Regra |
|---|---|---|
| Treinar | Oficina, aba Treino (`workshop/Training.jsx`) | 1 Fragmento = 5 XP; 500 XP/dia por carta (750 com Dotinha+); subir de n para n+1 custa 50×n XP (1→20: 9.500) |
| Treinar o deck | mesma aba | Melhoria `train_all` |
| Fundir | Oficina, aba Fusão | 2 cópias iguais da mesma raridade viram 1 da seguinte; custa Fragmentos |
| XP em partida | automático | pros do deck: 30 na vitória, 10 na derrota |
| Teto de nível | automático | 20, menos 5 por degrau de raridade abaixo do requisito do pro |
| Patrocínio | painel no Início, pílula no topo, selo na Coleção | rende por raridade; **nível não conta** |
| Usar, trocar, leiloar, desmontar | Decks, Coleção, Trocas, Leilão | sem mudança |

**Achado:** a fusão apaga as duas cartas e cria uma nova **sem XP** (`services.fuse` → `_new_card`). A tela de Fusão fala do teto de nível, mas não avisa que o XP treinado se perde.

## 3. Decisões (recomendação marcada)

| # | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| E1 | Nome e lugar | **"Elenco"**, no grupo Meu time, entre Coleção e Oficina | "Patrocínio" (estreito para treino e fusão) |
| E2 | Treino | **Muda para o Elenco**; a Oficina fica com Forja, Fusão, Reparo e Bancada, e `#/combate?treino` redireciona | Mostrar nos dois lugares |
| E3 | Fusão de pro | **Atalho no Elenco** usando a mesma lógica da Oficina, que continua com a Fusão de todos os tipos | Tirar pro da Oficina |
| E4 | Patrocínio no Início | **Linha curta** (valor, Resgatar, "ver no Elenco"); detalhes e tabela só no Elenco. A pílula do topo passa a levar ao Elenco | Manter o painel inteiro no Início |
| E5 | Cartas de time | **Entram só no bloco do Patrocínio** (rendem, mas não treinam) | Uma aba própria para times |
| E6 | XP perdido na fusão | **Avisar na confirmação** ("o XP da carta se perde: nv 7 e nv 3"), sem mudar a regra | Carregar o maior XP para a carta nova (mudança de economia, plano próprio) |
| E7 | Nível aumentar o Patrocínio | **Não agora** (mexe em renda; calibração está fora por decisão do dono) | Bônus por nível, plano próprio |
| E8 | Patrocínio desligado | **O Elenco existe do mesmo jeito**, sem o bloco do Patrocínio | Esconder a entrada |

## 4. A tela

1. **Patrocínio** (topo, só ligado): Pontos por dia, janelas prontas, Resgatar, próxima janela, cartas que rendem, antes e depois das faixas, link do Manual.
2. **Pro-players** (lista, os do deck primeiro): carta, raridade, nível e teto, barra de XP, "+X/dia", cópias, e as ações **Treinar** (10/50/100) e **Fundir** (quando há par), com o motivo escrito quando desligada. Filtros: no deck, dá para treinar, dá para fundir.
3. **Treinar o deck** (como hoje, com a Melhoria).
4. Atalhos: usar no deck, ver na Coleção, anunciar em Trocas ou Leilão.

Sem rota de API nova e sem migração: `me`, as cartas, `combat/train`, `combat/train-batch`, a fusão e `sponsorship` já entregam os dados.

## 5. Lotes (aprovação por lote)

| Lote | Entrega | Pronto quando |
|---|---|---|
| **B-001 · Tela e menu** | Rota `#/elenco`, entrada no menu, bloco do Patrocínio, lista de pros com Treinar e Treinar o deck; Treino sai da Oficina com redirecionamento | Treinar funciona pela tela nova; `#/combate?treino` cai no Elenco; build e checagens verdes; vista em desktop e a 375 px |
| **B-002 · Fusão no Elenco e aviso de XP** | Botão Fundir por par e o aviso de XP também na Oficina | Par funde pelos dois caminhos; a confirmação mostra o XP que se perde |
| **B-003 · Início, Manual, Guia e conquistas** | Início enxuto (E4), pílula, tarefas `train` e `sponsorship` do Guia, "Saiba mais", conquista `treinador`, link da Coleção, nota de patch | `test:guide`, `test:manual`, `test:achievements`, `test:workshop` verdes; nenhum link para a aba antiga |
| **B-004 · Playtest do dono** | Roteiro curto | "Tudo passou" ou ajustes |

## 6. Arquivos prováveis

`web/src/main.jsx`, nova `web/src/pages/Roster.jsx` (+ CSS), `pages/CombatShop.jsx`, `pages/workshop/Training.jsx`, `Fusion.jsx`, `plan.js`, `SponsorshipPanel.jsx`, `pages/Dashboard.jsx`, `pages/Collection.jsx`, `achievementsPlan.js`, `guide/tasks.js`, `anchors.js`, `manual.js`, `scripts/check_guide.mjs` (lista de abas), `Bible.jsx`.

## 7. Riscos e gaps

- **BLOCKING:** nenhum.
- **Outra sessão ativa:** há alterações não commitadas em `main.jsx` e `guide/manual.js` (PLAN-062 D e PLAN-065). Começar o B-001 só depois que elas forem commitadas, ou combinar a ordem.
- Quem já conhece a aba Treino na Oficina precisa achar o novo lugar: o redirecionamento e a nota de patch cobrem.
- O badge de "dá para treinar" no menu da Oficina precisa ir junto para o Elenco.
- **DEFERRED:** XP na fusão (E6 alternativa), nível no Patrocínio (E7), bônus de elenco (PLAN-064 D8), heróis e itens numa tela parecida.

## 8. Emenda aprovada em 2026-12-07: B-005 (nível de pro-player)

| # | Decisão do dono |
|---|---|
| C1 | Pro-player Comum não ganha XP, nem em treino nem em partida |
| C2 | (sem efeito) níveis já ganhos não são mexidos; **todas as contas serão resetadas depois do próximo patch** |
| C3 | Bots do Modo Carreira não mudam |
| C4 | A Comum aparece no Elenco sem botões, com "funda para Rara" |
| C5 | A tarefa do Guia explica que é preciso Rara ou melhor |
| F1 | A carta fundida fica com o maior XP das duas (substitui E6 no que diz "sem mudar a regra") |

O reset das contas é uma ação destrutiva à parte, com pedido próprio na hora. Feito e verificado: `.atena/evidence/ELENCO-066-B005.md`.

## 9. Proposta B-006: apresentação do Elenco (2026-12-07, APROVADA: "Sim, liberar B-006"; implementada, ver ELENCO-066-B006)

**Diagnóstico** (medido a 1024×768 com 12 pros): a página tem 2.698 px; cada linha que treina ocupa 200 px e mostra 3 botões o tempo todo (cabe cerca de 1,5 carta na primeira tela);
a arte é uma miniatura de 72×48, embora o jogo seja de cartas; o Patrocínio e um parágrafo de regra vêm antes da primeira carta; a fusão fica no fim, longe da carta a que se refere;
cópias iguais aparecem como linhas repetidas.

**Pedido do dono:** para evoluir, o jogador clica no botão da carta e então evolui.

| # | Decisão | Recomendação | Alternativa |
|---|---|---|---|
| U1 | Lista | Grade de cartas (`Card size="m"`, o mesmo da Coleção) | Linhas mais compactas |
| U2 | Botão na carta | **Evoluir** (Rara+); na Comum, **Fundir** quando há par, senão o motivo | Carta inteira clicável, sem botão |
| U3 | Onde evolui | Janela sobre a página (no celular, folha de baixo): carta grande, nível/teto, XP, 10/50/100 com antes → depois, fusão da carta | Painel lateral fixo |
| U4 | Cópias | Uma carta por cópia, ordenadas (dá para treinar, no deck, resto) | Agrupar iguais com "×3" |
| U5 | Topo | Patrocínio recolhido em uma linha; "Treinar o deck" e filtros (Todos, No deck, Dá para treinar, Dá para fundir) numa barra | Manter como está |
| U6 | Seção "Fundir" no fim | Sai: a fusão vira ação da carta; o lote continua na Oficina | Manter as duas |

Pronto quando: a 1024×768 aparecem ao menos 4 cartas sem rolar; treinar e fundir pela janela funcionam por teclado e a 375 px; foco volta ao botão ao fechar; aviso de XP mantido; Guia (`elenco.train-options`) ajustado; checagens e build verdes.
