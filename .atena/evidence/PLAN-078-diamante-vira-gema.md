# Evidência · PLAN-DOTA86-078 · Diamante vira Gema · 2026-12-09

Recomendações aprovadas pelo dono em 2026-12-09. Tudo local, **sem commit e sem publicação**.

## Feito

- Lote B: "Diamante/Diamantes" vira "Gema/Gemas" em todo texto visível (web, Manual, mensagens de erro da API,
  `currency` do prêmio mensal, rótulo da carteira, notas de atualização), com concordância no feminino ("uma Gema",
  "nenhuma Gema", "as Gemas", "Porta das Gemas", "Gemas, usadas", "zeradas"). A busca do Manual aceita "gema",
  "gemas" e o nome antigo "diamantes".
- Identificadores intactos: modelos, migrações, rotas (`#/pvp-diamantes`, `#/loja-vip`), chaves de ambiente,
  flags (`diamonds_only`, `wheel_diamonds`), SKUs e contrato com a Central. Docstrings e comentários internos
  podem citar Diamante.
- Notas de atualização reescritas direto (nada de Diamantes chegou a jogador em produção; a estreia não aconteceu).
- Checagem nova em `web/scripts/check_manual.mjs`: falha se "Diamant" (com maiúscula) aparecer no Manual, nas telas
  (fora de comentários) ou em `data/patch_notes.json`.
- Lote C (parcial): glifo `g-gem` em `web/src/icons.svg` (pedra lapidada em engaste), usado no selo do saldo, na
  carteira e no botão de compra; cor `--brasa` no selo e na carteira. Antes, a moeda premium usava o mesmo cristal
  dos Fragmentos. Glifo também na Bíblia visual.
- Lote A (preparado): `art/prompts/GEMA-BASE.md` com 2 prompts e a exceção de brilho só dentro da pedra. **Imagens
  não geradas.**
- Lote D (preparado): `.atena/vault/drafts/AVISO-para-o-site-gema-20261209-r1.md`, para o dono colar no site.

## Verificação

| Check | Resultado |
|---|---|
| `check_manual` (com a checagem anti-Diamante) | ok |
| `check_wheel`, `check_menu`, `check_opening`, `check_workshop`, `check_shop`, `check_battle_lock` | ok |
| `vite build` | ok |
| API: `test_diamond_prizes`, `test_diamonds`, `test_vip_shop`, `test_missions`, `test_diamond_pvp`, `test_diamond_end`, `test_abandon_paths` | 75 testes, OK |
| API: `test_patch_notes` | OK |
| Navegador (API local com `DOTA86_VIP_SHOP_ENABLED=1` e sandbox, conta local `atena_gema`) | Aba "Gemas", selo "0 Gemas" em brasa, "Comprar por 3/9/18 Gemas", ícone distinto do cristal dos Fragmentos; sem erro de console além do login |

## Falta

- Gerar as candidatas de `GEMA-BASE.md` e o dono escolher; depois trocar o ícone grande na Loja, Roleta e abertura do
  baú (lote C completo).
- Dono colar o aviso no site.
- Commit, merge e publicação: aprovação explícita do dono (`.atena/add.yaml`).

## Ajuste pós-playtest (2026-12-09)

Dono aprovou o resto no playtest e pediu: a aba da Loja se chama **VIP**, não "Gemas". A moeda continua Gema.
- Rótulo da aba (`sections.js`, `main.jsx`), título da página, "aba VIP" em telas, Manual, erro da API e a nota
  2026-12-08.7 ("a Loja VIP virou uma aba da Loja").
- `check_manual`, `check_menu`, `check_guide`, `check_wheel`, `check_shop`, `vite build`, `test_vip_shop` e
  `test_patch_notes`: ok. Navegador: abas "Baús · VIP · Dotinha+ · Roleta", título VIP, preços em Gemas.
