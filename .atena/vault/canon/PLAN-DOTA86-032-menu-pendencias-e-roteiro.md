---
id: PLAN-DOTA86-032
title: Menu novo, pendências e roteiro único do que falta (Melhorias, batalha, escada, MMR e social)
status: APROVADO r2 (2026-12-02, "aprovado, faça o lote 1": D1 a D6 e D8 como recomendado; D7 mudada pelo dono, o
  playtest fica para o fim, no dota86-dev.marizverso.com). Aprovação por lote; B-001 liberado (SPEC-DOTA86-026).
base: PLAN-DOTA86-019, -024, -025 (drafts), -026, -028, -029, -030, -031; DESIGN-DOTA86-027; VISUAL-DOTA86-001 r11
papéis consultados (procedimentos lidos e aplicados em sequência pelo mesmo assistente; não é revisão independente): Atena
  (plano), Miyazaki (jogo), Indiano (API e front), Prometeus (cores, ícones, bíblia). Não há papel nativo de UI/UX: essa
  lente é da própria análise.
origem: pedido do dono em 2026-12-02 (conferir pendências, juntar o plano que falta e redesenhar o menu; poder do deck em
  verde no Modo Carreira e MMR em vermelho na Ranked)
---

# PLAN-DOTA86-032 — Menu, pendências e roteiro

## 1. Estado conferido (2026-12-02, `698a154`)

| Item | Resultado |
|---|---|
| Testes do motor | 199 passam |
| Checagens do web (`npm run test:*`) | 10 passam |
| Testes da API | **não repetidos** nesta conferência (último registro: 365 OK, LOJA-B003) |
| No ar no dota86-dev | `bce42e6`, migrações até 0024 (DEV-r5) |
| No local e não publicado | **13 commits** e a migração `0025` |
| Sem commit | uma linha em `evidence/MMR-r3.md` |
| Desligado | partida por lutas (`MATCH_ENGINE = "duels"`); MMR novo só no motor |

## 2. Pendências

### 2.1 Esperam o dono ver ou decidir
- Loja (vitrines, abertura, Mãos extras): critério L7.
- Conquistas e defeitos da Oficina (OFICINA-CONQ-r1).
- Janela da batalha com abates e resumo: assistir de novo (BATALHA-r2).
- Medalhas das patentes no navegador (RANK-r1).
- Lista de palavras bloqueadas dos nicks: **vazia** (`api/game/nick.py`).
- Playtest M1.4 (3 a 5 pessoas): **nunca feito**. Sem ele, diversão e dificuldade seguem sem verificação.

### 2.2 Começado e incompleto
| Frente | Feito | Falta |
|---|---|---|
| Partida por lutas (DESIGN-027) | motor e janela | telas e console no formato do replay 2, índice de força (~6× mais lento e em outra escala), Manual, Guia, ligar |
| MMR (PLAN-025 M5, SPEC-019 DRAFT) | M5.1 no motor | M5.2 API e migração, M5.3 telas e estrelas, M5.4 métricas |
| Oficina (PLAN-031) | B-001 e B-003 | B-002 (Oficina) e B-004 (sensação) |
| Catálogo (PLAN-025) | 16 times do TI, 125 pro-players | escada de 25 etapas (hoje 20), times regionais (R3c), nomes de etapa do Dota, cores/logo/tática dos times novos |
| Economia (PLAN-024 Q14) | regra do E5 aprovada (12 seeds, piso +0,04) | `economy_sim.py` ainda usa 3 seeds |
| Notas de patch | até `2026-12-02.2` (publicada) | nota dos 13 commits; há rascunho `NOTA-DOTA86-001-maos-extras` |

### 2.3 Aprovado e não construído (o "plano que falta": PLAN-024)
| Fase | Falta |
|---|---|
| F1 | escada de entrada (substituída pelos times reais, PLAN-025 §10) |
| **F2 Melhorias** | existe **1 de 21** (`open_all`); faltam 16 ativas e 4 "em breve"; trancar a rotina |
| F3 | Avisos, Perfil, Coleção Colecionador × Combate (só o "último patch" foi feito) |
| F4 | bônus do baú, Pacote de 3 cartas (a vitrine nova já existe) |
| F5 / F6 / F7 | Roleta / Amigos / Chat |
| PLAN-026 B-003 | `replay_skip`, `replay_2x`, versão curta da batalha |

Também adiados (PLAN-019): Patrocínio, Coringa, B-005 (absorvido pelo Perfil) e B-006 (spec do mercado, M3).

### 2.4 Dependem do site (outra conversa)
Planos de 3 e 6 meses do DOTA86+; produtos das Melhorias (1 Marizete) e pacote "Bancada completa"; pacotes de Marizetes;
faixas de MMR; token e cadastro das métricas (conferir se já foi ligado).

### 2.5 Antes de qualquer lançamento aberto
Tirar as fotos dos pros; revisão de propriedade intelectual (nomes, medalhas, logos); termos do gerador de arte.

### 2.6 Arrumação
`README.md` e o topo do `HANDOFF.md` estão velhos (catálogo de 208 cartas, "leia primeiro" de novembro, "sem commit" em
coisas já commitadas). PLAN-025 tem decisões aprovadas mas segue em `drafts/`. Arte pendente: verso da carta e FX-RUNAS
(o dono gera). Em 360 px, o título no topo quebra em duas linhas e vira alvo de 23 px.

### 2.7 Conflitos entre planos
| Conflito | Recomendação |
|---|---|
| Várzea fictícia (024) × times reais (025 §10) | vale o 025 (mais novo) |
| Loja Baú × Pacote (024 F4) × vitrines (028) e pacote avulso (025) | rever a F4 antes de começar: manter as vitrines; Pacote de 3 só com simulação |
| Menu do 024 §1.5 × este plano | este substitui |
| Custos das Melhorias pedem simulação (024) × "não balancear agora" | usar os custos de partida do canon e simular depois |
| Batalha nova muda a escala do índice de força, que o MMR usa (banda 8,0) e os bots | ligar o motor **antes** da escada e do MMR, para calibrar uma vez |

## 3. Menu: auditoria de UI/UX

Visto em 1440×900 e 375×812 com conta de teste local.

| Id | P | Achado |
|---|---|---|
| N1 | P1 | **Ordem sem lógica de uso**: Conquistas e Log (visita rara) no grupo de jogar; Decks, usado antes de toda partida, abaixo da Coleção; "Pedir personagem" no meio de Cartas; a Oficina, que é manutenção do time, em "Gastar" |
| N2 | P1 | **O número do deck não se explica**: "801" cinza, 11 px, no mesmo estilo de "trancada" |
| N3 | P1 | **Ranked sem indicador**, apesar de a decisão Q9 (PLAN-025) pedir o MMR ali |
| N4 | P1 | **No celular o menu começa em 303 px** (cartão da conta, dois contadores e saldo) e mede 1054 px numa tela de 812: DOTA86+ e Sair ficam fora |
| N5 | P2 | DOTA86+ aparece três vezes (cartão, topo e menu) |
| N6 | P2 | Só três itens têm ícone, e são moedas: leem como preço |
| N7 | P2 | Aviso legal de sete linhas dentro do menu |
| N8 | P3 | Loja não avisa que há baú grátis (no computador o contador fica só no topo) |

## 4. Menu proposto

```
DOTA86
nick · Gratuito                    (uma linha; abre a troca de nick)

  Início
JOGAR
  Modo Carreira        poder 801      (número em verde)
  Ranked                MMR 1.000     (número em vermelho)
MEU TIME
  Decks
  Coleção
  Oficina
LOJA
  Loja                        •       (ponto quando há baú grátis)
  DOTA86+                    coroa
MAIS
  Conquistas
  Pedir personagem
  Log
──────
Fan game sem afiliação com a Valve · Créditos ▸
Sair
```

- **Cores** (pedido do dono): poder em `--luz` (6,0 a 6,6 de contraste) e MMR em `--sombra` (5,0 a 5,5), 15 px em negrito.
  O rótulo "poder"/"MMR" fica, para a cor não ser o único sinal e o vermelho não parecer erro. Bíblia r12 registra o uso.
- O poder do deck também fica verde na página do Modo Carreira (hoje branco; o Início já usa verde).
- **MMR antes da M5**: mostrar a pontuação atual da Ranked (1.000 para quem nunca jogou). Com a M5.3 passa a ser o MMR
  novo, com "Calibrando n/10". Trancada continua escrevendo "trancada" (Q9). Pede um campo a mais em `GET /api/me`, sem
  migração.
- **Celular**: conta em uma linha e contadores compactos; o primeiro item começa até 130 px e o menu cabe em 812 px.
- Saem os ícones de moeda; ficam a coroa do DOTA86+ e os números.
- Lugar reservado: Roleta no grupo Loja; grupo "Social" (Perfil, Amigos, Chat) antes de "Mais".
- Rotas e marcas do Guia (`data-guide="nav.*"`) não mudam.

**Aceite**: ordem acima em 1440 e 390 px; verde e vermelho com rótulo; menu sem rolagem em 1440×900 e 375×812; contraste
≥ 4,5:1 e alvos ≥ 40 px no celular; teclado e Esc como hoje; `test:guide`, `test:manual` e `ui_checks` passam. O dono diz
se o menu agradou.

## 5. Roteiro único (nível de aprovação proposto: por lote)

| Lote | Entrega | Base | Tamanho |
|---|---|---|---|
| **B-001** | Menu novo e cores (§4) | este plano | pequeno |
| **B-002** | Fechar o que está aberto: dono revisa as telas (§2.1), corrigir o topo em 360 px, nota de patch, README e HANDOFF, commit do MMR-r3, **pacote do dota86-dev** (publicar é aprovação à parte) | 028, 029, 031 | pequeno |
| **B-003** | Oficina redesenhada, já com o lugar das travas | 031 B-002 | médio |
| **B-004** | Melhorias em Lote: Reparar tudo, Fundir em lote, Triagem, Fornalha, Treinar os 5 (trancar o que hoje é grátis) | 024 F2 | médio |
| **B-005** | Melhorias Quick e "Sim, tenho certeza" | 024 F2 | médio |
| **B-006** | Melhorias de painel e capacidade: Dashboard, selos, Montador, reparo automático, vagas de deck | 024 F2 | grande |
| **B-007** | Partida por lutas ligada: replay 2 em todas as telas, índice de força, Manual, Guia; depois `replay_skip`, `replay_2x`, versão curta e fim da fusão com revelação (031 B-004) | 027, 026 | grande |
| **B-008** | Escada de 25 etapas com times reais, nomes do Dota, R3c e **uma** recalibração dos bots | 025 §10 | grande |
| **B-009** | MMR: M5.2 a M5.4 | SPEC-019 | médio a grande |
| **B-010** | Avisos, Perfil básico e Coleção em dois modos | 024 F3 | médio |
| **B-011** | Loja: bônus do baú e Pacote (revisto, com simulação) | 024 F4 | médio |
| **B-012** | Roleta (com simulação) | 024 F5 | grande |
| **B-013** | Perfil completo e Amigos, depois Chat moderado | 024 F6, F7 | grande |
| **Fim** | **Playtest M1.4** com 3 a 5 pessoas, com tudo publicado no `dota86-dev.marizverso.com` | SPEC-007 | — |

Cada lote ganha spec curta antes de começar, termina com testes, capturas a 1440 e 390 px e evidência, e para.
Commit, merge, publicação e dependência nova seguem o `add.yaml`.

**Dependências**: B-004 a B-006 mexem em `CombatShop.jsx` (depois do B-003). B-008 e B-009 vêm depois do B-007. O caminho
em Marizetes das Melhorias fica escondido até o site entregar os produtos.

**Riscos**: trancar o que hoje é grátis frustra quem já testa (contas de teste recebem tudo, Q21; nota de patch explica).
Ligar o motor novo sem balancear pode deixar etapas fáceis ou impossíveis até o B-008. Publicar o B-002 tira o "Pular
tudo" grátis dos baús (Mãos extras).

## 6. Decisões do dono

| Id | Pergunta | Recomendação | Alternativa |
|---|---|---|---|
| D1 | Menu | o do §4 | pedir outra ordem |
| D2 | Número da Ranked antes da M5 | pontuação atual, rótulo "MMR" | só mostrar depois da M5 |
| D3 | Ordem | **Melhorias (B-003 a B-006) antes da batalha, escada e MMR** | batalha, escada e MMR primeiro |
| D4 | Publicar logo (B-002) | sim, para não acumular mais commits | publicar só depois das Melhorias |
| D5 | Custos das Melhorias | custos de partida do canon, simular depois | simular antes (como diz o 024) |
| D6 | Conflitos do §2.7 | como recomendado | rever um a um |
| D7 | Playtest M1.4 | **decidido pelo dono: no fim do roteiro, no `dota86-dev.marizverso.com`** | — |
| D8 | Aprovação | por lote, começando pelo B-001 | por plano |

**Pendências do próprio plano**: nenhuma BLOCKING para o B-001. RESOLVABLE: textos do cartão de conta compacto. DEFERRED:
detalhes dos lotes B-010 a B-013 (nas specs).
