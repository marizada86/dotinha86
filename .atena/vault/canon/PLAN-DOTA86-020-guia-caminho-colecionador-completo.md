---
id: PLAN-DOTA86-020
title: Guia com as mecânicas novas do caminho do colecionador
status: APPROVED (dono, 2026-12-01: "Aprovar recomendações": D1–D4 = recomendação; CP-1 cumprido)
date: 2026-12-01
origem: pergunta do dono em 2026-12-01 ("o guia está atualizado com as novas mecânicas do caminho de colecionador?")
relacionado: PLAN-DOTA86-010 (guia), PLAN-DOTA86-013 (colecionador), PLAN-DOTA86-016 (manual), PLAN-DOTA86-019 (cartinha)
papeis: Atena (plano) e Miyazaki (experiência do jogador), em sequência na mesma sessão
---
# PLAN-DOTA86-020 — Guia atualizado (PLAN-019 no passo a passo)

## 1. Diagnóstico (evidência)

O **Manual** (`web/src/guide/manual.js`) já cobre as mecânicas do PLAN-019: aba Coleções, filtros, trava, fusão em lote,
sorte acumulada e Pedir personagem. O **passo a passo** (`web/src/guide/tasks.js`, 15 tarefas em 3 capítulos) não foi
tocado: `git log` mostra que o último commit que o alterou é anterior ao PLAN-019, e a busca por "lote", "trava", "coleções"
e "pedir" em `tasks.js` não acha nada.

| Mecânica (PLAN-019) | Onde está no jogo | No Guia hoje |
|---|---|---|
| Aba **Coleções** e prêmio por resgate (B-003) | Coleção > aba Coleções (`SetsPanel`) | nenhuma tarefa; o texto de "Conhecer suas cartas" diz que as abas são Heróis, Pros, Itens e Times (**desatualizado**) |
| Filtros "Dá para fundir", "Repetidos", "Travadas"; botão Filtros (B-001) | Coleção | nenhuma |
| **Travar** carta (B-001) | Detalhe da carta | nenhuma |
| **Fundir em lote** (B-001) | Oficina > Fusão | "Fundir cartas" ensina só um par |
| **Sorte acumulada** (B-002) | baús | só no Manual |
| **Pedir personagem** (B-007) | menu Cartas > Pedir personagem | só no Manual |

## 2. Objetivo e limites

Fazer o passo a passo ensinar o que o jogo tem hoje, no mesmo estilo (balões curtos, "Saiba mais" para o Manual), **sem**
mudar regra, economia, combate, banco ou variável de ambiente. Fora do escopo: dica do colecionador no servidor
(`TIP_TASK`), Patrocínio/Coringa, aviso da renovação semanal, qualquer mudança no Manual além do necessário.

## 3. Desenho (proposta)

### 3.1 Tarefas

| Tarefa | Mudança | Tipo | "Feita" |
|---|---|---|---|
| `know-cards` (Conhecer suas cartas) | corrige o passo das abas (incluir **Coleções**); acrescenta o botão **Filtros** e a **trava** | passos novos, mesmo id | roteiro lido até o fim (como hoje) |
| `fuse` (Fundir cartas) | acrescenta o passo **Fundir em lote** (só aparece se houver 2 pares ou mais; o tutorial nunca confirma o modal: GT5) | passo novo, mesmo id | `fuse` visto ou ação no Ledger (como hoje) |
| `economy` (Desmontar, carta avulsa e baús temáticos) | acrescenta o passo **Sorte acumulada** (informativo) | passo novo, mesmo id | roteiro lido |
| **`sets`** (nova): "Completar coleções" | Coleção > Coleções: o que conta, prêmio único, resgatar à mão | tarefa de leitura | roteiro lido |
| **`requests`** (nova): "Pedir um personagem" | menu Cartas > Pedir personagem: limites e que o aprovado entra na próxima temporada | tarefa de leitura | roteiro lido |

As duas tarefas novas entram no capítulo **Manter e evoluir**, depois de `economy`; ordem final: `free-chest, forge, fuse,
economy, sets, repair, train, themed, requests`. Total de tarefas: 15 → **17**.

### 3.2 Marcas `data-guide` novas (catálogo em `anchors.js`)

`colecao.tabs.sets` (aba Coleções), `colecao.filters` (botão Filtros), `colecao.lock` (botão Travar no detalhe),
`colecao.sets` (painel das coleções), `combate.fuse-batch` (botão Fundir em lote), `nav.pedidos`, `pedidos.form`.
O `check_guide.mjs` exige que cada marca exista no código e cada `target` esteja no catálogo; as abas precisam entrar na
lista `TAB_IDS` (`colecao.tabs` ganha `sets`).

### 3.3 Servidor

`api/game/guide.py`: `CHAPTERS` ganha `sets` e `requests`; `SEEN_TASKS` também. Sem migração, sem modelo novo
(`Player.guide` já guarda as tarefas lidas). Os testes que leem `G.TASK_IDS` se adaptam sozinhos; acrescentar um teste de
"seen" para os dois ids novos.

### 3.4 Manual

`TASK_SECTION` (Tarefa → "Saiba mais"): `sets` e `requests` apontam para a seção que já os explica (`cartas` e
`progressao`; confirmar na implementação); `test:manual` já confere que todo id existe.

## 4. Lotes

| Lote | O que | Verificação |
|---|---|---|
| G6-A | marcas `data-guide` nas páginas e no catálogo; `TAB_IDS` | `npm run test:guide` |
| G6-B | `tasks.js`: passos novos e as duas tarefas (texto ≤ 160 caracteres, voz da bíblia §9) | `test:guide` |
| G6-C | `guide.py` e testes da API | API 204+ OK (DEBUG=1 e DEBUG=0 na imagem) |
| G6-D | `TASK_SECTION` e Manual | `test:manual` |
| G6-E | percurso numa conta nova: `tools/guide_shots.py` a 360, 420 e 1440 px; evidência `GUIDE-r5.md` | capturas dos novos passos |

## 5. Riscos e cuidados

1. **Alvo ausente.** Filtros ficam atrás de um botão; "Fundir em lote" só existe com 2+ pares; o botão Travar só existe com o
   detalhe aberto. Cada passo precisa de um plano B (balão sem alvo) ou de um passo que abra a tela antes. Conferir como o
   `Guide.jsx` se comporta com alvo ausente antes de escrever os passos.
2. **O tutorial não confirma por você** (GT5): o lote e o resgate de coleção ficam em "ver e entender" (`advance: "next"`),
   nunca em `click: true` no botão de custo ou de recompensa.
3. **Quem já terminou as 15 tarefas** passa a ver 15/17 e o "Próximo passo do guia" volta a aparecer. É coerente, mas muda o
   que veteranos veem (decisão D3).
4. Texto no celular (360–420 px): balões longos cobrem a tela; limite de 160 caracteres e captura em 360 px.
5. A aba Coleções é nova no `check_guide.mjs` (`TAB_IDS`): sem atualizá-lo o teste não vê a marca.

## 6. Decisões do dono

| # | Decisão | Recomendação |
|---|---|---|
| D1 | Duas tarefas novas (`sets`, `requests`) mais passos nas existentes, ou só passos nas existentes? | **Duas tarefas + passos** |
| D2 | Onde ficam as novas no guia | **Capítulo "Manter e evoluir"** |
| D3 | Veteranos: o "Próximo passo do guia" volta a aparecer para quem fechou as 15 | **Aceitar** (o conteúdo é novo para eles) |
| D4 | Janela de entrega | **Pacote próprio e pequeno** (sem migração, sem variável), depois de aceitar a versão `cde908a` no dota86-dev |

## 7. Entrega e política ADD

- Aprovado e promovido a canon em 2026-12-01 (CP-1).
- Implementação por lote, depois de **CP-1** (aprovar este plano).
- **CP-2**: commit local de congelamento (exige sua aprovação, `add.yaml`) e `package_prod.py`.
- **CP-3**: janela no dota86-dev, pelo mesmo `dota86-dev-atualizar.sh` (agora aceita o tar de arte). Sem push, sem merge.
- Sem dependência nova, sem variável nova, sem migração.

## 8. Decisões registradas (2026-12-01)

D1 duas tarefas novas mais passos; D2 capítulo "Manter e evoluir"; D3 veteranos voltam a ver o próximo passo; D4 pacote próprio e pequeno depois do aceite da `cde908a`. Execução: lotes G6-A a G6-E; CP-2 (commit de congelamento e pacote) e CP-3 (janela) pedem aprovação própria.
