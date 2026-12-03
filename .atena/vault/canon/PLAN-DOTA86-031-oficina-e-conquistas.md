---
id: PLAN-DOTA86-031
title: Melhorias da Oficina e das Conquistas (jogo, interface e front)
status: APROVADO r1 (2026-12-02, "aprovado por plano": D1 a D4 como recomendado; D5 = por plano, uma aprovação para os quatro lotes).
  B-003 e B-001 implementados, em commit local (evidência OFICINA-CONQ-r1); B-002 em commit local (OFICINA-CONQ-r2); B-004 implementado e aprovado no navegador pelo dono (OFICINA-CONQ-r3); falta o playtest.
base: PLAN-DOTA86-008 §2.5 (Oficina em abas, canon), PLAN-DOTA86-013 (conquistas, canon), PLAN-DOTA86-024 §1.11 (Melhorias,
  canon), PLAN-DOTA86-028 B-003 / SPEC-DOTA86-025 (aba Bancada, em implementação em outra conversa), VISUAL-DOTA86-001 r10
papéis consultados (procedimentos lidos e aplicados em sequência pelo mesmo assistente; não é revisão independente): Atena
  (plano), Miyazaki (jogo), Indiano (front), Prometeus (ícones e bíblia visual). Não há papel nativo de UI/UX: essa lente é
  da própria análise.
origem: pedido do dono em 2026-12-02 ("plano com suas recomendações para melhorar a página da oficina", ampliado para
  "das conquistas também")
---

# PLAN-DOTA86-031 — Oficina e Conquistas

## 1. Conclusão

As duas telas passam nas medições automáticas (sem transbordo, sem contraste abaixo da meta, sem alvo de toque pequeno,
foco visível em 360 e 1440 px). **O problema é de uso**: a Oficina é uma lista longa de botões iguais que não diz o que vale
fazer, e as Conquistas são um catálogo que não leva a lugar nenhum. Há também **um defeito que gasta Fragmentos em dobro**.

Sem mudança de economia, de preço, de limite ou de regra. Sem migração e sem dependência nova.

## 2. Como foi verificado

- Código: `web/src/pages/CombatShop.jsx`, `Achievements.jsx`, `engine/dota86/achievements.py`, `api/game/achievements.py`.
- Telas: **cópia isolada do commit `d0774e6`** (portas e banco próprios, já removida), conta gasta de teste, Edge, 360 e 1440 px.
  Capturas e medições em `.atena/generated/oficina-conquistas-r0/` (fora do git).
- **Não coberto**: a aba Bancada (sem commit, só li o diff), leitor de tela, aparelho de toque real, conta nova e conta
  avançada, e opinião de jogador (nenhum playtest feito).

## 3. Diagnóstico

Prioridade: **P1** atrapalha ou custa ao jogador, **P2** deixa difícil, **P3** acabamento.

### 3.1 Defeitos (confirmados no navegador, salvo indicação)

| Id | P | Achado | Evidência |
|---|---|---|---|
| X1 | P1 | **Clique duplo gasta duas vezes.** `run()` não trava enquanto o pedido está no ar | "Gastar 10" com clique duplo: 600 → 580 Fragmentos (testado só no Treino; as outras abas usam o mesmo `run()`) |
| X2 | P1 | **"Álbum 25%" mostra "11/25"**, que se lê como 11 de 25 cartas; são 11% de uma meta de 25% | captura de Conquistas |
| X3 | P2 | Link para outra aba não troca a aba se a Oficina já está aberta (a aba só é lida na entrada) | `#/combate?reparo` ficou em Treino |
| X4 | P2 | Forja usada no dia: **14 botões desligados, sem motivo nem hora de volta** (o servidor já manda `today.resets_at`) | "Forja 0/1" |
| X5 | P2 | Erro aparece só no topo de uma lista longa e pode ficar fora da vista | leitura do código, não reproduzido |

### 3.2 Oficina

| Id | P | Lente | Achado |
|---|---|---|---|
| O1 | P1 | jogo | Abre sempre em Forja, haja ou não o que fazer. Os contadores misturam coisas: "1/1" são forjas, "13" são itens gastos, "10" é só o número de pros |
| O2 | P1 | UX | Não dá para saber **qual carta importa**: nomes repetidos sem distinção (dois "33", dois "skiter"), Treino em ordem alfabética sem marcar quem está no deck, linhas de item sem a arte do item |
| O3 | P1 | UX | Forja: parágrafo de cinco frases (seis linhas ou mais em 360 px) antes da lista; 14 linhas iguais; nada indica qual item compensa forjar |
| O4 | P2 | UI | Reparo: 3 botões por linha, **mais de 40 botões** com 13 itens; "Forja grátis" não diz quanto repara |
| O5 | P2 | UI | Treino: "Gastar 10" sem a moeda; sem barra de XP; o motivo do botão desligado só aparece ao passar o mouse |
| O6 | P2 | jogo | Fusão não destaca o ganho (o teto de nível vai de 15 para 20) e o resultado é só um aviso: o momento mais raro da Oficina não tem recompensa visual |
| O7 | P2 | UI | Em 360 px a 4ª aba já sai cortada; com a Bancada serão 5 |
| O8 | P3 | UX | Saldo repetido no topo e no cabeçalho; o texto cita "desmontar cartas" sem link (desmontar fica na Coleção) |

### 3.3 Conquistas

| Id | P | Lente | Achado |
|---|---|---|---|
| C1 | P1 | jogo | "Mais perto de desbloquear" **esconde as mais fáceis** (as de um passo são filtradas) e mostra circuitos em cadeia: "Mundial 5/20" aparece antes de o Regional estar vencido |
| C2 | P1 | UX | Nenhuma conquista leva ao lugar onde se faz: é ler e procurar no menu |
| C3 | P2 | UI | 36 cartões iguais, **5.709 px de altura em 360 px**; feitas e não feitas misturadas; categorias sem contagem; as de "perto" aparecem duas vezes |
| C4 | P2 | UX | "Próximas" ordena só dentro de cada categoria, então não mostra de fato as próximas |
| C5 | P2 | jogo | Título é a única recompensa e fica escondido: o painel diz "nenhum" sem oferecer os disponíveis nem mostrar como o nome vai ficar |
| C6 | P2 | jogo | Data do desbloqueio não aparece; conquista nova não se destaca (a tela marca todas como vistas ao abrir) |
| C7 | P3 | UI | Baú como ícone de "bloqueada" parece prêmio para abrir; a raridade do título só se vê pela cor |
| C8 | P3 | UX | Única das duas sem o "?" que abre o Manual |

## 4. Recomendação de desenho

### 4.1 Oficina: manter as abas, mostrar o que fazer

Manter as abas (canon). **Não** criar painel de pendências: isso é a Melhoria paga "Dashboard" (PLAN-024) e seria dada de graça.

- **Abertura inteligente**: sem aba no link, abrir na primeira com algo a fazer (Reparo de item do deck, Fusão, Forja, Treino).
- **Contadores só do que pede ação**: Forja "1" quando há forja livre; Treino conta os pros do deck que ainda podem treinar hoje.
- **Uma linha igual nas quatro abas**: arte · nome · selo "no deck · Pos 3" · estado (barra) · **uma** ação principal · "Mais".
- **Ordem**: no deck primeiro. Reparo e Forja separam "Dos seus decks" e "Resto da coleção".
- **Forja**: regras recolhidas em "Como funciona"; no alto, uma faixa de estado ("1 forja livre hoje" ou "Usada · volta em 17 h").
- **Reparo**: "Forja grátis · +3" e "Queimar outra carta" passam para "Mais"; os botões de lote ficam no topo, **com lugar
  reservado para o estado travado** das Melhorias (a trava em si é da F2 do PLAN-024).
- **Treino**: barra de XP até o próximo nível; botões "10 / 50 / 100" com o ícone de Fragmento; motivo escrito. "Treinar os 5"
  **não entra** (é Melhoria).
- **Fusão**: linha "Teto 15 → 20" (itens: durabilidade) e revelação curta do resultado, reaproveitando o brilho por raridade
  da abertura de baú, desligada com movimento reduzido.
- **360 px**: abas em grade que quebra em duas linhas, sem rolagem escondida.

```
Oficina (?)                      Como se ganham Fragmentos →
[Forja 1] [Fusão 1] [Reparo 7] [Treino 3] [Bancada]
─ Reparar tudo · 128 ◆ ─────────────────────────────
Dos seus decks (7)
 [arte] Mekansm      Pos 5   ▮▯▯▯▯ 1/5   [Reparar 16 ◆] [⋯]
 [arte] Arcane Boots Pos 4   ▮▯▯▯  1/4   [Reparar 12 ◆] [⋯]
Resto da coleção (6) ▸
```

### 4.2 Conquistas: de catálogo a próximo passo

- **Topo**: progresso geral (5/36) e o **título em uso com prévia do nome**, com a lista dos títulos já ganhos para trocar ali.
- **"Próximas"** (bloco e filtro): uma lista única, incluindo as de um passo; em cadeias (Álbum 25 → 50 → 100, Regional →
  Profissional → Mundial) **só o próximo degrau**; cada uma com o botão **"Ir para …"**.
- **Progresso legível**: "11% de 25%" no álbum; nas contagens, a unidade ("5 de 10 etapas").
- **Categorias** como filtros com contagem ("Oficina 2/5"); feitas em linha compacta com data; novas marcadas "Nova".
- **Ícones** próprios de troféu e cadeado (a bíblia já os trata como provisórios; pede revisão r11) e o nome da raridade escrito.
- **"?"** para o Manual.
- Continua valendo: **conquista dá só título** (PLAN-013 D8). Nada de moeda.

## 5. Execução

Pré-requisito: **a SPEC-DOTA86-025 (Bancada) commitada**, porque mexe no mesmo `CombatShop.jsx`. Nenhum lote começa antes.

| Lote | Entrega | Aceitação observável |
|---|---|---|
| **B-001 Defeitos** | X1–X5 e X2; "Gastar N Fragmentos" | clique duplo gasta uma vez em Forja, Fusão, Reparo, Treino e Bancada; o link troca a aba; a Forja usada diz quando volta; álbum em % |
| **B-002 Oficina** | O1–O5, O7, O8; `CombatShop.jsx` dividido em `pages/workshop/` | no Reparo, cada linha tem só a ação principal e "Mais"; toda linha de deck marcada; 5 abas inteiras em 360 px |
| **B-003 Conquistas** | C1–C6, C8 | "Próximas" nunca mostra degrau antes do anterior; toda bloqueada visível ali tem destino; título trocável no topo |
| **B-004 Sensação** | O6, C7 (ícones, revelação da fusão, bíblia r11) | movimento reduzido sem animação; dono aprova ícones e momento da fusão no navegador |

Checks de todo lote: `npm run test:guide` e `test:manual` (âncoras `combate.*` e `conquistas.*` preservadas ou atualizadas
juntas), `tools/ui_checks.py` em 360 e 1440 px, fluxos de gasto numa conta de teste nova. B-003 ganha teste de que toda
conquista não secreta tem destino. Commit, merge e publicação seguem o `add.yaml` (aprovação à parte).

**Playtest** (depois do B-003; roteiro explicado antes de começar): "repare o que importa para o seu deck" e "descubra a
próxima conquista e vá fazê-la", sem ajuda. Observar tempo, cliques errados e dúvidas. A sensação fica pendente até o dono jogar.

## 6. Decisões do dono (D1 a D4 aprovadas como recomendado; D5 = **por plano**, 2026-12-02)

| Id | Pergunta | Recomendação |
|---|---|---|
| D1 | Escopo e ordem | **B-001 → B-002 → B-003 → B-004** (o B-001 vale sozinho) |
| D2 | Estrutura da Oficina | **Manter abas com abertura inteligente**; a alternativa, uma visão geral, esvazia a Melhoria "Dashboard" |
| D3 | Recompensa por conquista | **Continua só título** (canon) |
| D4 | Botões de lote | **Só reservar o lugar do estado travado**; a trava fica na F2 |
| D5 | Aprovação | Recomendado por lote; **o dono escolheu por plano** |

**Pendências.** Nenhuma BLOCKING para aprovar o plano. RESOLVABLE: esperar o commit da SPEC-025; qual deck mostrar quando a
carta está em vários (default: o deck usado por último). DEFERRED: arrumar a Oficina para coleções grandes (busca e paginação),
a medir com uma conta avançada.
