# ELENCO-066-B001 — Tela Elenco e menu

PLAN-DOTA86-066 r1, lote B-001, liberado pelo dono em 2026-12-07. **Local, sem commit, sem publicação.**
O dono mandou começar mesmo com o PLAN-065 não commitado em `main.jsx`, `manual.js`, `Dashboard.jsx` e `views.py`.

## Entrega

- Rota `#/elenco` (`web/src/pages/Roster.jsx`), no menu em Meu time, entre Coleção e Oficina: Patrocínio no topo (some sozinho quando desligado), depois os pro-players com Treinar e Treinar o deck.
- Treino saiu da Oficina (abas: Forja, Fusão, Reparo, Bancada); `#/combate?treino` redireciona para o Elenco; a Oficina não abre mais "no Treino".
- Linha do pro ganhou "Patrocínio: +X/dia" (só com o Patrocínio ligado).
- `workshop/useRun.js` novo: a trava contra clique repetido, usada pela Oficina e pelo Elenco.
- Guia: a tarefa `train` aponta para o Elenco; marcas `nav.elenco` e `elenco.train-options`; sai `combate.tabs.treino`. Ajustados `check_guide.mjs` e `check_workshop.mjs`.

## Linhas em arquivos que o PLAN-065 também altera

`web/src/main.jsx`: só o `import Roster` e o item `["elenco", "Elenco", Roster]` no `NAV`. `manual.js`, `Dashboard.jsx` e `views.py` não foram tocados.

## Verificação

- `test:guide` (88 marcas, 18 tarefas, 78 passos), `test:manual`, `test:workshop`, `test:achievements`, `test:collection`, `test:account` OK; `vite build` compila.
- Navegador, `atena_patro`: `#/combate?treino` caiu em `#/elenco`; 13 pros listados; treino de 10 Fragmentos subiu a carta de nv 1 para nv 2 e debitou o saldo (10 → 0); a 375 px sem rolagem horizontal.
- **Não visto:** Treinar o deck (a conta de teste não tem deck), Patrocínio desligado na tela nova, o roteiro "Mostrar como" do Treino.

## Pendências

- B-003: o Manual ainda descreve o Treino na Oficina; a Coleção ("Treinar na Oficina"), a conquista `treinador` e a pílula do topo ainda usam os destinos antigos (o redirecionamento cobre o link do Treino).
- Observado no ambiente local, de outra frente: a migração `0056_match_nonce` não está aplicada no banco local e `/api/matches/unseen` responde 500.
