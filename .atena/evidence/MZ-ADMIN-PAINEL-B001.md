# PLAN-MZ-ADMIN-PAINEL-20261203 · B-001 (novos admins), 2026-12-03

Aprovação do dono no chat: "o resto está aprovado com suas recomendações" (por lote). Commit, push, pacote e janela
**não** aprovados.

## Feito (sem commit)
Worktree `D:/dev/marizverso.com/workspace/marizverso-2.0/rc6g-clean` (`release/rc6h`, sobre `eee55b48`), `apps/central`:
`domain/admin-lab.mjs` (`admins`, `setAdmin`), `domain/account-lab.mjs` (e-mail `admin-changed`), `site.mjs` (seção
Administradores e rota `/actions/team-admin`, PT e EN), `verify-admin-role.mjs` (novo). Sem migração.

## Regras
Quem concede ou remove: admin com 2 etapas verificadas há até 10 min. E-mail digitado duas vezes na concessão; na
remoção, o e-mail da linha e a digitação. Ninguém altera a própria administração. Admin sem `granted_by` (o da primeira
configuração) não sai pela tela. Auditoria `role.grant.admin` / `role.revoke.admin`; aviso por e-mail aos admins e à
conta afetada (falha de envio não desfaz a mudança). A rota antiga de papéis continua recusando `admin`.

## Verificação
- `verify-admin-role.mjs`: PASS, 30 conferências.
- Demais verificadores, cada um com banco sintético novo: 15 passam; `verify-entrypoint` e `verify-oidc-web` falham como
  antes da mudança. `npm run build` saiu 0.
- Não conferido: a tela no navegador; o envio real do e-mail.
