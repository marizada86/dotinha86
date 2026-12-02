# ART-r1 · Arte própria importada, componentes da abertura e "clicar fora" (PLAN-DOTA86-022 A1, A2 e U1)

Data: 2026-12-02. Aprovação do dono: "Recomendações aprovadas" (Q1–Q7 como recomendado). **Nada commitado.**

## O que entrou

| Etapa | Entrega | Onde |
|---|---|---|
| A1 | 36 WebP, `MANIFEST.md`, 13 fichas de prompt (`BAU-BASE-fechado.md` atualizada; `README.md` e `_estilo.md` mantidos), brutos em `art/raw/` (fora do git) | `web/public/art/own/`, `art/prompts/`, `art/raw/` |
| A1 | pasta `teste-b003/` renomeada para `objetos/` (links do manifesto corrigidos) | `web/public/art/own/objetos/` |
| A1 | `tools/art_own_manifest.py` (só biblioteca padrão): `art_own.json` com bytes, sha256 e dimensões; confere orçamento e par 1x/2x | `tools/`, `web/public/art/own/art_own.json` |
| A2 | `ownArt.js` (URLs, tempos do manifesto, atlas, preload), `ChestOpening.jsx` (baú com a sequência aprovada e luz por raridade), `own-art.css` | `web/src/` |
| A2 | seção "Arte própria" no guia vivo `#/biblia`: abertura tocável por raridade e as variantes B-003 lado a lado (Q2) | `web/src/pages/Bible.jsx` |
| U1 | `closeOnBackdrop` e `useDismissOutside` em `ui.jsx`; Guia, seletor de carta, modal de confirmação e detalhe da carta fecham ao clicar fora | `ui.jsx`, `main.jsx`, `pages/Collection.jsx` |

`referencias/` do zip **não foi importada**: `_estilo.md` é idêntico ao de `art/prompts/` e `dota86.md` repete o `README.md` das fichas.
O zip original continua em Downloads e é a cópia de segurança dos brutos.

## Conferências

- `python -B tools/art_own_manifest.py --check`: 36 WebP, 1.051 KB; abertura (baú + efeitos + altar) **461 KB** (limite 600); todos os 2x têm o dobro do 1x; baú ≤ 80 KB por 2x; efeitos ≤ 40 KB; cenas 252 KB (limite aplicado 260; o PLAN-018 dizia 250: no limite).
- Bordas dos efeitos (raios, poeira, faíscas, luz) com valor 0: sem moldura clara ao misturar em "screen".
- Navegador (conta de teste, dev): abertura do baú na Lendária termina no baú aberto com luz âmbar do token; variantes e cenários aparecem na bíblia.
- U1 com clique real do mouse: o Guia fecha ao clicar na página; clicar dentro não fecha; botão Guia e "?" não fecham antes de abrir; o seletor de carta fecha ao clicar no fundo escurecido. Para o caso ≥ 1600 px (sem o fundo `.guide-backdrop`), simulado escondendo o fundo: fecha igual.
- `npm run test:guide` (84 marcas, 17 tarefas), `test:manual` e `test:cards` OK; `vite build` no container OK (494 KB de JS, 62 KB de CSS).
- Não rodei a suíte da API nem a do motor: nenhuma linha de Python do jogo mudou.

## Limites e pendências

- **A3 não feita**: a abertura nova ainda **não está ligada à Loja** (continua o ícone que treme, e as cartas ainda aparecem abaixo da dobra). Fica para a próxima rodada junto com U2 (sobreposição e fila baú a baú).
- Não testei movimento reduzido na tela (o código pula a sequência e mostra o baú aberto); falta conferir com a preferência ligada e a 390 px.
- Falta ver o atlas de luz em movimento ao vivo (só o estado final foi capturado); o clarão de 17 quadros precisa de checagem de ≤ 3 clarões por segundo na A5.
- O modal de importar do Modo playtester **não** fecha ao clicar fora de propósito (tem texto digitado; fechar por engano perderia a colagem).
- Outra sessão altera `main.jsx`, `Marizete.jsx`, `api.js`, a API e `WeeklyNotice.jsx` na mesma pasta; minhas edições em `main.jsx` foram duas trocas pontuais e não tocaram nas dela. Ao commitar, separar por assunto.
- Termos de uso comercial do gerador (Q7) seguem por confirmar antes de ir ao dota86-dev.
