# PLAN-MZ-PENDENCIAS-20261203 · B-005 (Central rc6g, extrato da carteira), 2026-12-03

Aprovação do dono no chat: "Aprovo o B-005" (inclui commit local). Push e janela na VPS pedem outro sim.

## Correção do plano
O §2 dizia que o histórico mostrava `dota86-purchase:<id>`. Errado: mostrava a coluna `source` (`purchase`, `refund`,
`adjustment`); o código `dota86-…` fica em `reference`, que não aparece.

## Feito
- `release/rc6g`, commit local `efced212` sobre `3d9cc79c` (worktree `workspace/marizverso-2.0/rc6g-clean`).
- Extrato de `/carteira`: "Dotinha+ · 30/90/180 dias" e "Estorno Dotinha+ · N dias". Outras linhas (inclusive Ruth e
  ajustes) continuam como antes, ainda com o código em inglês.
- Texto da carteira na conta cita o Dotinha+. Sem migração.

## Verificação (neste PC)
- `npm run build` saiu 0.
- 14 verificadores passam, incluindo `verify-dota86-wallet` com 3 conferências novas.
- Falham `verify-entrypoint` e `verify-oidc-web`, como já falhavam neste ambiente antes da mudança.
- Não conferido: a tela no navegador; a imagem Docker (só é construída na VPS).

## Pacote
`D:/dev/marizverso.com/workspace/marizverso-2.0/B-D1-Central-rc6g/`
- `Central-rc6g-efced212.tar` · `cd89dbf59bcd328b442e35c91c4fdee411d48e6a71075b043ad45421995bbf58`
- `central-rc6g.sh`, `central-rc6g-rollback.sh`, `central-rc6g-flags.sh`, `SHA256SUMS.rc6g`
- `sha256sum -c` OK e `bash -n` OK. Scripts não executados.
- Depois da rc6g, ligar chaves é com `central-rc6g-flags.sh`.
- O zip de cópia de segurança r3 **não** inclui esta pasta.

## Push (2026-12-03)
Dono: "Sim, pode enviar". `release/rc6g` em `origin` = `efced2129da094794ea0869e6b49b1f3260c41db` (conferido por `ls-remote`), sem merge.
Janela na VPS: comandos entregues; ainda sem saída.

## Publicado pelo dono (2026-12-03, log colado na conversa)
`PASS rc6g em produção` às 23:53:52 UTC. Base conferida, 6 verificadores na imagem (carteira Dota86: 75), ensaio, backup `central-20261203T235326Z.tar` (Drive ok), sondas públicas OK, 10 contas preservadas, vínculos Discord: 0.
Imagem `sha256:2e96d324…`. Anterior: `compose.yaml.rc6f`. Log: `central-rc6g-20261203T235208Z.log`.
Pendente: o dono ler o extrato em `/carteira` (aceite do lote).

Aceite: o dono confirmou a linha "-5 · Dotinha+ · 30 dias" em `/carteira` ("Sim, apareceu assim"). **B-005 concluído.**
