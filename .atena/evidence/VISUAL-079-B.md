# VISUAL-079-B · Lote B: lote 02 do autor portado

Plano: `vault/drafts/PLAN-DOTA86-079-entrega-visual-2026-12-09-r1.md`. Aprovação do dono em 2026-12-09: "Libero o B".
Branch `visual-077` (worktree `.claude/worktrees/visual-077`), base `45eef2b`, sobre o [Lote A](VISUAL-079-A.md). Sem commit.

## Método

Merge de 3 vias por arquivo com `git merge-file`: base = arquivo em `d82dcac`, nosso = HEAD, autor = `fontes/` do lote
02; os três normalizados para LF e gravados de volta com CRLF, como o resto da árvore. O diff fica só com as mudanças
reais (o `git diff` com e sem `--ignore-cr-at-eol` dá o mesmo: 18 arquivos, +458 −107).

| Resultado | Arquivos |
| --- | --- |
| Novos, sem conflito | `career-world-map.svg`, `region-picker.css` |
| Fundidos sem conflito (17) | `ChestOpening.jsx`, `MatchOutcome.jsx`, `OpeningOverlay.jsx`, `RegionPicker.jsx`, `battle/BattlePlayer.jsx`, `opening.css`, `own-art.css`, `ownArt.js`, `pages/Challenge.jsx`, `pages/PvpPage.jsx`, `pages/Roster.jsx`, `pages/Trades.jsx`, `pages/Wheel.jsx`, `play.css`, `styles.css`, `ui.jsx`, `wheel.css` |
| Conflito resolvido à mão | `pages/Shop.jsx` (2 trechos) |

**Shop.jsx.** O autor trocou o ícone dos temáticos pelo baú temático (`ChestPreview`) no leiaute antigo de ladrilhos;
o HEAD já tinha a Loja em fileiras (PLAN-074 C) com `ChestCard`. Mantido o `ChestCard` do HEAD, com
`art = ChestPreview` (56 px) quando há arte do tema e o ícone antigo como reserva. O import `reducedMotion` do autor
não foi trazido: ele já não é usado na Loja do HEAD.

## Testes

- `vite build`: passa (só o aviso de bloco > 500 kB, que já existia).
- `npm run test:*` (23 roteiros): todos passam, incluindo `opening`, `wheel`, `shop`, `defense` e `lock`.

## Conferência em tela (API real local)

Ambiente isolado: API `visual077` em `127.0.0.1:8077` (Postgres próprio, `DOTA86_WHEEL_ON=1`,
`DOTA86_PUBLIC_URL=http://localhost:5299`, rede Docker reaproveitada `dotinha86-b016-qa_default` porque o Docker não
tinha mais faixas livres) e front da worktree em `http://localhost:5299`. Conta descartável `atena_visual077`.

| Tela | Visto |
| --- | --- |
| Loja | Os quatro temáticos (Pros, Heróis, Itens, Posição) com a arte nova, dentro da Loja em fileiras; Posição mantém os botões 1–5 |
| Abertura do baú | Fechado → entreaberto → aberto → revelação das 7 cartas |
| Roleta | Aro novo, medalhão 86, ponteiro metálico; giro único parou em "1 baú", abriu o baú e mostrou a faixa "Você ganhou"; Pool da semana e chances aparecem |
| Mapa da Carreira | Seis marcadores; o marcador clareia com o mouse; clique seleciona no mapa e na lista; "Começar nesta região" confirma (América do Sul) |
| Preparar desafio | Mesa tática no cabeçalho |
| Resultado | Insígnia de vitória ("Vitória por trono") |

Console: só os 401/403 de antes do login.

## Não conferido

- "Girar todas": trancado pela Melhoria da Oficina na conta nova (regra que já existia), não girado.
- Mapa no celular e seleção por teclado; troca de região depois da escolha.
- Insígnia de derrota, escudo da defesa Ranked, Elenco vazio e vitrine de Trocas (Mercado por convite).
- Movimento reduzido.
