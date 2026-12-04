# MELHORIAS-MARIZETE-r3 — SPEC-DOTA86-051, B-003 (Central e kit), 2026-12-03

Aprovação do dono: "Sim, B-003". Commit, push, publicação e VPS não autorizados.

## Central
Worktree `D:/dev/marizverso.com/workspace/marizverso-2.0/perks-clean`, branch local `feat/dota86-perks` a partir de
`release/rc6h` (`eee55b48`, em produção segundo o PLAN-MZ-ADMIN-PAINEL). **Sem commit.**
- `domain/dota86-perks.mjs` (novo): 19 produtos e nomes PT/EN; preço 1. Ids conferidos contra `perks.py`.
- `domain/0014_dota86_perks.sql` (novo), migração `0021-dota86-perks`: recria `dota86_purchase_intents` com o `CHECK`
  aceitando `dota86_perk_*` (o plano falava em lista; o padrão evita migração a cada Melhoria nova; `PRICES` continua
  sendo o que decide a venda).
- `dota86-wallet-lab.mjs`, `ledger-label.mjs`, `account-lab.mjs`, `verify-dota86-wallet.mjs`.

## Kit do dev (`B-D4-dota86-dev`, fora do git)
- `compose.yaml` passa `DOTA86_WALLET_PERKS_ENABLED` (padrão 0).
- `dota86-dev-carteira.sh`: comando `perks on|off`; `off` da carteira desliga também; a conferência de preços do `on`
  deixou de exigir que a tabela termine nos três planos (quebraria com a Central nova).
- `SHA256SUMS` atualizado; `sha256sum -c` e `bash -n` OK; sem CR. Cópia dos três arquivos anteriores só no scratchpad.

## Verificação
- 16 verificadores da Central, banco novo em cada um: mesmo resultado na base `eee55b48` e na branch. Falham nas duas
  `verify-entrypoint` e `verify-oidc-web`.
- `verify-dota86-wallet` passa com a compra e o estorno de Melhoria, o extrato e a migração sobre banco com compra.

## Falta
- Commit na branch e pacote da Central (imagem sobre a anterior, roteiro de janela e de volta). O nome `rc6i` está
  reservado pelo PLAN-MZ-ADMIN-PAINEL: combinar a ordem.
- Não testado: o `perks on|off` (só sintaxe), a migração sobre cópia do banco de produção (o ensaio da janela faz),
  a imagem Docker.

## Commit (2026-12-03, "Autorizo o commit")
`a6d56fbe` em `feat/dota86-perks`, local, sem push nem merge.

**Pacote não montado.** O painel de admin commitou `490db1d6` em `release/rc6i` (ainda sem pacote; B-002 pendente). Um
pacote montado agora sobre a rc6h perderia uma das duas mudanças na publicação seguinte. `git merge-tree` entre as duas
branches não acusa conflito. Montar o pacote depois da rc6i, com o merge autorizado pelo dono.

Cuidado no pacote: o drift de migração compara o hash do arquivo, e o git avisa conversão LF→CRLF nesta cópia; os
arquivos da imagem precisam sair em LF.

## Pacote rc6j (2026-12-03, depois de "rc6i foi finalizado")
O trecho "Pacote não montado" acima foi superado.
- `release/rc6i` (`03e1e5ea`) juntada em `feat/dota86-perks`: merge local `9d183193`, sem conflito e sem push. Li o aviso
  do dono como liberação para juntar e empacotar.
- Verificadores depois do merge: passam todos, menos `verify-entrypoint` e `verify-oidc-web` (já falhavam antes).
- Pacote `D:/dev/marizverso.com/workspace/marizverso-2.0/B-D1-Central-rc6j/` (fora do git): `Central-rc6j-9d183193.tar`
  (sha256 `ddf8ba1c4d7644d977d732591f6a87598df71202e47557a2ff0a5aa296a62b23`), `central-rc6j.sh`, `-rollback.sh`,
  `-flags.sh`, `SHA256SUMS.rc6j`. Arquivos tirados com `git show` (LF). `sha256sum -c` e `bash -n` OK, sem CR.
- O roteiro confere a base rc6i, roda os verificadores, faz backup, ensaia a migração numa cópia do banco real (passo
  3b; a cópia é apagada também em caso de falha) e só então troca. Confere a `0021-dota86-perks` depois.
- O código do passo 3b foi rodado aqui sobre um banco sintético com uma intenção e uma compra: 1/1 antes e depois,
  nenhuma chave quebrada.
- Não testado: build da imagem Docker, o roteiro na VPS, o banco real, a volta para a rc6i.
- Sobrou `B-D1-Central-rc6j/mk.py` (gerador): a limpeza foi barrada pela trava de segurança da ferramenta. Não vai para
  a VPS.

## Janela da Central rc6j na VPS (2026-12-04 01:24 UTC, rodada pelo dono; log colado na conversa)
- Base rc6i conferida; verificadores da imagem PASS (carteira do Dota86: 86 checagens); ensaio isolado saudável.
- Backup `20261204T012552Z` (com Drive); `mz-keep-central-rc6i` guardado.
- Migração na cópia do banco real: intenções/compras 6/4 antes e depois, nenhuma chave quebrada.
- Troca para `2.0-rc6j healthy`; `0021-dota86-perks` aplicada; sondas ok (home, OIDC, carteira 401 como antes, Ruth e
  dota86-dev 200, métricas 200); 10 contas preservadas.
- Supera o "não testado" do pacote quanto a imagem, roteiro e banco real. A volta para a rc6i não foi exercitada.

## Testes antes do commit (2026-12-03, sobre `d5276aa`; "Autorizo o commit")
Motor e `tests/`: 217 passed. API: 447 OK (1 pulado), PostgreSQL descartável, sem migração nova. Web: 12 `test:*` OK e build OK.
