# LOJA-FX-r1 — quadrado sólido sobre o baú na abertura

Data do projeto: 2026-12-02. Ambiente local (Docker Compose), Edge via Playwright, 390 × 844. Fecha a pendência
"Quadrado de luz sobre o baú" da LOJA-B001.

## Causa (demonstrada)
`.own-fx` é um grupo isolado: `<img>` cinza sobre preto + `.tint` em `multiply`, o conjunto em `screen` sobre o baú.
Enquanto a imagem não carregou, não há nada para a tinta multiplicar: ela fica com a cor cheia da raridade e aparece
como um quadrado sólido. Se a imagem falhar, fica assim para sempre.

A demora aparece mesmo no servidor local: as imagens de `/art/` vêm com `Cache-Control: no-cache` (Vite e
`deploy/nginx.conf`), são pedidas de novo na abertura e entram na fila junto com as imagens das cartas (efeitos completos
1,2 a 1,7 s depois do clique numa medida; captura com a imagem ainda pendente a 0,82 s).

- Fluxo real, antes: 7 de 60 capturas com o quadrado; nas 7, `img.complete = false` e `naturalWidth = 0`.
- Imagens seguradas ou derrubadas de propósito, antes: quadrado em todas as medidas enquanto a imagem não chegava.
- **Acontece em navegador com janela**, não só no Edge sem janela: com o fundo preto desligado por estilo injetado e as
  imagens seguradas, 8 de 9 medidas com o quadrado. A janela foi posta fora da área visível.

## Correção
- `web/src/own-art.css`: `.own-fx { background: #000 }`. Sem imagem, a tinta multiplica preto, e preto em `screen` não
  altera o baú. Vale também para o atlas da luz (imagem de fundo).
- `web/src/ChestOpening.jsx`: imagem de efeito que falha fica oculta (sobravam o ícone e a borda de imagem quebrada).

## Medido depois
| Verificação | Resultado |
|---|---|
| Imagens seguradas e derrubadas, com e sem janela, com e sem movimento reduzido | 0 quadrados em 32 capturas |
| Fluxo real, sem janela, movimento reduzido | 0 em 80 |
| Fluxo real, sem janela, com movimento | 0 em 60 |
| Fluxo real, com janela, movimento reduzido | 0 em 40 |
| Com as imagens carregadas, com × sem o fundo preto (4 raridades × raios, faíscas, poeira, luz × 1x e 2x) | diferença máxima 0 |
| `npm run test:*` no host | cards, guide, sandbox, trace, report, weekly e account OK; **manual falha** (abaixo) |
| `vite build` (no contêiner `web`) | OK |

`test:manual` acusa algarismo escrito à mão em `web/src/guide/manual.js` ("Baú Dota86", "de 1 a"), linhas que outra
conversa está editando sem commit; este lote não toca no arquivo. O `vite build` rodou no contêiner porque
`web/node_modules` estava vazio no host, e incluiu o trabalho em andamento das outras conversas.

## Não feito
- O efeito ainda pode aparecer atrasado quando a imagem demora (agora entra depois, sem quadrado). Cache longo para
  `/art/` mudaria `deploy/nginx.conf` e a estratégia de versão dos arquivos.
- Commit local, não publicado. Julgamento do dono pendente.

Scripts e prancha em `.atena/generated/loja-fx/` (fora do git). Contas de teste `atena_sq_*` (apagáveis).
