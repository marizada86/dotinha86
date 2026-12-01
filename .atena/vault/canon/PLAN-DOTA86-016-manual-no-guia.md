---
id: PLAN-DOTA86-016
title: Manual do jogo dentro do Guia
status: APROVADO r1 (2026-12-01, "recomendações aprovadas": Q1–Q5 = (a)); pedido do dono: "o Guia deve ter um local com todas as informações do jogo necessárias para o jogador"
related: PLAN-DOTA86-010 (guia tutorial), bíblia visual r8, SPEC-DOTA86-011 (guia)
---

# Manual do jogo dentro do Guia

> **Decisões do dono (2026-12-01):** Q1 (a) aba Manual na lateral do Guia; Q2 (a) números do motor com checagem;
> Q3 (a) fórmula simplificada do duelo com exemplo real; Q4 (a) ícone "?" nas telas; Q5 (a) depois da PT5b e antes
> das observações de UI. Execução em `SPEC-DOTA86-014`.

## 1. Problema

O Guia ensina **o que fazer** (capítulos e tarefas com "Mostrar como"), mas não há um lugar para consultar **como o
jogo funciona**: fases e lanes, como um duelo é decidido, barra e trono, raridade e potencial, nível do pro,
durabilidade, sinergia, tática e time, lojas da partida, moedas, limites do dia, Forja, Fusão, Desmontar, circuito,
conquistas, Arena e DOTA86+. Hoje essa informação está espalhada em textos curtos de cada tela, e uma parte só existe
no código do motor.

## 2. Proposta

Uma aba **Manual** dentro da lateral do Guia (ao lado de **Tarefas**), com seções curtas e busca:

| Seção | Conteúdo |
|---|---|
| A partida | early, mid e late; as 3 lanes e os duelos de cada fase; barra de push, high ground e trono; variação de ±10% por duelo; as três lojas da partida e a ordem de build; como termina (trono, barra no fim, poder) |
| O duelo, passo a passo | poder do herói = (base × potencial + itens + bônus) × passivo × nível × sinergia × tática × time; soma da lane × rolagem; quem empurra e quanto. Com um exemplo de números reais |
| Cartas | pro, herói, item e time; raridade e potencial; nível e XP do pro; durabilidade dos itens; repetidas |
| Montar o deck | 5 posições; sinergia pro × herói; táticas; carta de time; itens iniciais e itens da build |
| Moedas e lojas | Pontos e Fragmentos (de onde vêm, para que servem); baús (comum, grátis, temáticos), carta avulsa; limites do dia (gratuito × DOTA86+) |
| Oficina | Forja, Fusão, Desmontar, Reparar, Treino: custo e o que rende |
| Progressão | circuito PvE (etapas, 1ª vitória, fechar o circuito, desgaste); conquistas e títulos; travas (Primeiro deck, Pronto para a Arena) |
| Arena PvP | defesa congelada, lista de oponentes, índice de força, ranking e patentes, limites contra a mesma pessoa |
| DOTA86+ e Marizetes | o que o DOTA86+ muda, pacotes, carteira Marizverso |
| Glossário | termos em ordem alfabética, com link para a seção |

Regras de conteúdo:
- **Números saem do motor, nunca do texto.** Multiplicadores, custos, limites e recompensas vêm de `rules.py` e
  `economy.py` por uma rota de leitura (ou pelo catálogo já carregado) e entram no texto na hora de mostrar. Uma
  checagem (`npm run test:manual`, no molde do `test:cards`) falha se o Manual citar um número que o motor não tem.
- Linguagem de jogador, frases curtas, um exemplo por seção; nada de nome de variável.
- Cada seção tem um link "Ver na tela" que abre a tela certa (e, quando houver tarefa do Guia, "Mostrar como").

## 3. Etapas

| Etapa | Conteúdo |
|---|---|
| MAN0 Dados | rota de leitura com os números que o Manual cita (ou extensão do catálogo); teste que confere com o motor |
| MAN1 Manual | aba Manual na lateral do Guia, seções da §2, busca, âncoras por seção (`#/guia/manual/<seção>`), checagem `test:manual` |
| MAN2 Ligações | ícone "?" nas telas (Partida/replay, Decks, Loja, Oficina, PvE, Arena, DOTA86+) abrindo a seção certa; "Saiba mais" nas tarefas do Guia; `guide_shots` e `ui_checks` |

## 4. Perguntas ao dono

- **Q1. Onde fica.** (a) aba Manual dentro da lateral do Guia, que já abre em qualquer tela; (b) página própria
  `#/manual`. **Recomendado: (a).**
- **Q2. De onde vêm os números.** (a) do motor, com checagem automática; (b) texto fixo revisado à mão.
  **Recomendado: (a)** (a economia já mudou várias vezes: r5, r6, PLAN-014).
- **Q3. Quanto da conta do duelo mostrar.** (a) a fórmula simplificada com um exemplo real (a conta completa continua
  só no console do playtester); (b) só a ideia, sem números; (c) a conta completa. **Recomendado: (a).**
- **Q4. Ligações nas telas (MAN2).** (a) sim, ícone "?" em cada tela; (b) só a aba. **Recomendado: (a).**
- **Q5. Ordem.** (a) depois do commit da PT5b e antes das observações de UI (topo no celular, pílula de 40 px);
  (b) depois delas. **Recomendado: (a)**, combinando com a outra conversa, que é dona do Guia (87bbc16) e da bíblia r8.

## 5. Riscos

- Texto desatualizado: mitigado pela Q2 (a) e pela checagem.
- Conflito com a outra conversa no Guia (`GuidePage.jsx`, `guide.css`, `tasks.js`): combinar antes quem mexe; o Manual
  pode morar em arquivos próprios (`web/src/guide/Manual.jsx`, `manual.js`) e tocar o Guia só para a aba.
- Spoiler de balanceamento: números de bots e da calibração do circuito ficam fora (só o que o jogador vê na tela).
