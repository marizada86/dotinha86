# PATROCINIO-064-B003 — Telas, Manual e selo da carta

PLAN-DOTA86-064 r2, lote B-003, liberado pelo dono em 2026-12-06. **Local, sem commit, sem publicação; tudo atrás de `DOTA86_SPONSORSHIP_ON`.**

## Entrega

- **Início**: `web/src/SponsorshipPanel.jsx` (+ `sponsorship.css`, `sponsorship.js`), depois das Diárias. Botão **Resgatar +N**, janelas prontas (guarda no máximo 2), próxima janela,
  detalhe "Cartas que rendem" (tipo, raridade, cópias, Pontos por dia), soma antes e depois das faixas e aviso de que carta nova só rende no resgate seguinte. Só aparece com `me.sponsorship`.
- **`/api/me`** ganhou `sponsorship` (`{windows, points, rates}`; `null` desligado ou playtester).
- **Coleção, detalhe da carta**: selo `+X/dia` em cada cópia de time e de pro (as taxas vêm de `me.sponsorship.rates`; nada hardcoded no front).
- **Manual**: seção **Patrocínio** (`manual.js`, só com `sponsorship_on`, como a Roleta), números vivos de `engine/dota86/manual.py` (`sponsorship.*`), filtro novo `|pts`
  (Pontos com centésimos), `manual_views.py` liga `sponsorship_on`, `check_manual.mjs` cobre ligado/desligado; fixture `tests/fixtures/manual_numbers.json` regenerada
  (`python -B tools/manual_fixture.py`).
- Testes novos: 2 na API (menu ligado e desligado; total 22 do Patrocínio).

## Verificação

- API (banco de teste próprio, `POSTGRES_DB=dota86_sponsor`): `game.test_sponsorship game.test_manual game.test_wheel` = 45 OK. Motor: `tests/test_manual.py` e `tests/test_sponsorship.py` = 31 OK.
- Front: `test:manual` (405 números, 12 "?", 17 "Saiba mais"), `test:guide` (87 marcas, 0 pendentes), `test:cards`, `test:collection`, `test:account`, `test:achievements` OK; `vite build` compila.
- **No navegador, local, DEBUG, interruptor ligado, conta de teste `atena_patro`** (apagável; 16 cartas de time e pro):
  o painel mostrou 16,61 Pontos/dia (bruto 17,64, conferido à mão pelas faixas), clicar em Resgatar creditou 4 Pontos (0 → 4), o botão virou "Nada para resgatar" e a próxima janela apareceu às 00:00;
  o Manual abre em `#/guia/manual/patrocinio` com os números corretos; o selo `+4,3/dia` aparece na Lendária de pro; a 375 px não há rolagem horizontal e o painel cabe.
- Migração `0054` aplicada no banco local de desenvolvimento. **A `0055_duel_replay` (outra frente) já depende da `0054`**: as duas precisam seguir juntas.

## Fica de fora do B-003 (e por quê)

- **Tarefa do Guia**: o Guia não filtra tarefa por interruptor (as 17 tarefas aparecem para todos); com o Patrocínio desligado, uma tarefa sobre ele apontaria para um painel que não existe.
  Precisa de um filtro por recurso ligado em `guide.py`/`tasks.js` (e dos testes de contagem). Proposta: fazer junto da publicação, quando o interruptor for ligado.
- **Nota de patch**: `data/patch_notes.json` aparece no Início para todos; a nota só deve entrar quando o dono ligar o Patrocínio no dev. Texto sugerido:
  "Patrocínio: cartas de time e de pro-player rendem Pontos em 4 janelas por dia. Toque em Resgatar no Início; os detalhes estão no Manual."
- **"?" ao lado do título e marca no menu**: o Patrocínio mora no Início, sem tela própria; o link "Saiba mais" do painel já abre o Manual.
- Teste visual no celular real e com contas diferentes (Dotinha+, playtester): só o 375 px emulado e a conta de teste.

## Limites

- A interface foi vista com uma conta, uma janela de cada vez; o crédito por janela de relógio (00/08/14/20 h) foi exercitado nos testes com relógio simulado, não esperando uma janela real.
- Comparar o painel com a bíblia visual (`#/biblia`) não foi feito; usei só tokens existentes e as classes `panel`, `primary`, `small muted`.

## Próximo

B-004: playtest do dono (roteiro curto na evidência seguinte). Depois: decidir se liga no dev, junto da tarefa do Guia e da nota de patch.
