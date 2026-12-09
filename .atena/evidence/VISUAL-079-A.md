# VISUAL-079-A · Lote A da entrega visual de 2026-12-09

Plano: `vault/drafts/PLAN-DOTA86-079-entrega-visual-2026-12-09-r1.md` (na árvore principal, ainda não rastreado).
Aprovação do dono em 2026-12-09: "Aprovo e libero o A" (D1 a D6 na opção A, Lote A).

## Origem

- Zip: `Dotinha86-entrega-visual-2026-12-09.zip`, 72.495.040 bytes,
  SHA-256 `ade6d28e69a35b3ddafa56d6664ca347e11653e4812774760c3fd697aa88e386`.
- Lotes do autor: 01 (base `59c1405`) e 02 (base `d82dcac`). Os patches aplicam limpos na própria base e não no HEAD;
  o diff real foi medido sem CR (ver plano §2).
- Histórico e metodologia do autor: `art/Dotinha86-entrega-visual/HISTORICO.md` e `METODOLOGIA.md` (pasta não
  rastreada na árvore principal; são os documentos que o README do zip cita e que não vieram dentro dele).

## O que foi feito

Branch `visual-077`, worktree `.claude/worktrees/visual-077`, a partir de `45eef2b`. Nenhum arquivo de `web/src` mudou.

| Destino | O quê |
| --- | --- |
| `web/public/art/own/` | 47 WebP novos: `carreira/` 6, `colecao/` 5 (lote 01); `baus-tematicos/` 10, `baus-tematicos-r2/` 10, `lote-main/` 8, `lote-loja-elenco-trocas/` 6, `abertura/` 2 (lote 02) |
| `web/public/art/own/art_own.json` | regenerado por `python -B tools/art_own_manifest.py` |
| `web/public/art/own/MANIFEST.md` | seções do lote 01 (após o título) e do lote 02 (no fim), inseridas sem alterar o texto existente |
| `art/prompts/` | 7 fichas novas: `CARREIRA-ARENAS-r1`, `INICIO-PRIMEIROS-PASSOS-r2`, `LOTES-VISUAIS-r1`, `BAUS-ROLETA-r2`, `BAUS-TEMATICOS-r1`, `LOTE-MAIN-VISUAL-r1`, `LOTE-MAIN-LOJA-ELENCO-TROCAS-r1` |
| `art/raw/` da árvore principal (ignorado pelo git) | PNG mestres dos dois lotes, em 7 pastas, sem colisão de nome |

## Conferência

- Os 36 WebP e os 12 prompts que o zip repete são idênticos byte a byte aos do repositório; nada existente foi
  sobrescrito.
- `python -B tools/art_own_manifest.py --check`: **83 WebP, 1548 KB no total; abertura 515 KB** (limite 600 KB). Passa.
- O `art_own.json` gerado é igual, entrada por entrada (83 de 83), à união dos manifestos do autor.
- Telas: nenhuma referência nova às imagens; o jogo fica igual até o Lote B. `npm run build` não foi rodado (a
  worktree não tem `node_modules` e nenhum arquivo compilado mudou).

## Não feito

- Sem commit (política `add.yaml`).
- D6: a pasta `art/Dotinha86-entrega-visual/` **não foi apagada**. Ela guarda `HISTORICO.md` e `METODOLOGIA.md`
  desta mesma entrega, que o zip cita e não traz; apagar perderia esse registro.
