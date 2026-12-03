# Bloqueio de conta (`manage.py ban_account`, 2026-12-03)

Pedido do dono: "não gosto da ideia de excluir conta, e sim bloquear/banir"; "Sim, construa". `delete_account` fica
como reserva, só para pedido da própria pessoa. Feito e testado pelo mesmo assistente.

- Bloqueio por `User.is_active` (o login federado já recusava conta inativa); sessão aberta cai; fora do ranking, do
  sorteio e das listas montadas; nada é apagado; `--unban` desfaz; motivo só no Ledger.
- `game.test_ban` 3 OK. Não testado: login federado de uma conta bloqueada de verdade.
- Sem commit; no servidor só depois de um pacote novo.
