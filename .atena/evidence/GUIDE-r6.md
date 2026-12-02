# GUIDE-r6 — Guia com as mecânicas novas do caminho do colecionador (PLAN-DOTA86-020, 2026-12-01)

Plano aprovado em 2026-12-01 ("Aprovar recomendações": D1–D4), commit `ab56a91`. **Código ainda sem commit** (CP-2 pede
aprovação própria). Nada foi publicado. Nome r6 porque já existe `generated/guide-r5` de outra passada de hoje.

## O que mudou (11 arquivos)

| Lote | Mudança |
|---|---|
| G6-A | 7 marcas `data-guide` (`colecao.tabs.sets`, `colecao.filters`, `colecao.sets`, `colecao.lock`, `combate.fuse-batch`, `pedidos.form`, `nav.pedidos`) em `Collection.jsx`, `CombatShop.jsx`, `Requests.jsx` e `anchors.js`; `TAB_IDS` do `check_guide.mjs` ganha `sets` |
| G6-B | `tasks.js`: "Conhecer suas cartas" (aba Coleções, Filtros, Travar), "Fundir cartas" (Fundir em lote, **antes** do clique de fusão), "Desmontar…" (Sorte acumulada); tarefas novas `sets` ("Completar coleções") e `requests` ("Pedir um personagem") no capítulo "Manter e evoluir"; 15 → **17** tarefas, 64 → 75 passos |
| G6-C | `api/game/guide.py` (`CHAPTERS`, `SEEN_TASKS`, `done`) e teste novo `test_collector_reading_tasks_sets_and_requests` |
| G6-D | `TASK_SECTION`: `sets` → Cartas, `requests` → Progressão (17 "Saiba mais") |
| extra | `Guide.jsx` `findTarget`: alvo que existe mas está fora da tela numa barra rolável é rolado para a vista (achado do percurso, abaixo); `tools/guide_shots.py` inclui as tarefas novas |

## Achados do percurso (e correções)

1. **Mobile, aba Coleções fora da tela** (a barra de abas rola na horizontal): o Guia descartava o alvo (`visible()` recusa
   elementos fora da tela) e o passo "Abra a aba Coleções" caía em "use Próximo". Corrigido com `scrollIntoView({inline})` em
   `findTarget`; reverificado no celular (aba destacada).
2. **Fundir em lote sem alvo**: o passo vinha depois do clique que funde um par de verdade, e sobrava menos de 2 pares.
   Invertido: o lote é explicado antes do clique. Reverificado (PC e celular, alvo presente).
3. Erros de console (4 por percurso): `401` na carga da página, antes do login (2 por tamanho de tela); não vêm do Guia.
4. Passos de Reparo sem alvo (conta sem item gasto) e o passo de fusão sem par: comportamento já previsto (balão com
   "Este elemento não está na tela agora. Use Próximo para seguir."), mesmo de antes.

## Verificação

| Conferência | Resultado |
|---|---|
| `npm run test:guide` | 84 marcas, **17 tarefas**, 75 passos, 0 pendentes |
| `test:manual`, `test:cards`, `test:sandbox`, `test:trace`, `test:report` | ok (17 "Saiba mais" no manual) |
| Motor | 159 OK |
| API (dev, DEBUG=1), suíte completa | **205 OK** (204 + o teste novo) |
| `tools/guide_shots.py` a 1440 e 390 px, conta nova, percurso completo (`guide-r6`) | 182 passos, 0 falhas |
| Tarefas alteradas em contas com 2 pares (`guide-r6b`, `guide-r6c`) | `sets`, `requests`, `know-cards`, `fuse`: alvos presentes no PC; no celular, depois das correções, também (lote, aba Coleções) |
| Progresso no servidor | `sets` e `requests` ficam "feitas" ao ver o roteiro até o fim |

Uma suíte da API falhou uma vez por colisão entre duas execuções minhas no mesmo banco `test_dota86`; reexecutada sozinha, 205 OK.
Capturas em `.atena/generated/guide-r6`, `guide-r6b`, `guide-r6c` (fora do git).

## Não coberto

- A suíte da API **sob DEBUG=0 na imagem de produção** e o `package_prod` (só no CP-2).
- Veteranos com as 15 antigas feitas: passam a ver 15/17 (D3 aceita); não há conta antiga para conferir.
- Dica do colecionador no servidor (`TIP_TASK`): fora do escopo do plano.

## Próximos checkpoints

CP-2: commit local de congelamento (aprovação do dono) e `package_prod.py`, junto com o aceite da `cde908a` no dota86-dev.
CP-3: janela pelo mesmo `dota86-dev-atualizar.sh` (3º e 4º argumentos para a arte).
