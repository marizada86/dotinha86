# MELHORIAS-MARIZETE-r1 — SPEC-DOTA86-051, B-001 (motor e API), 2026-12-03

Aprovação do dono: "vamos lá" (lido como o sim do B-001). Commit, pacote e publicação não autorizados.

## Entregue
Produtos `dota86_perk_<id>`, chave `DOTA86_WALLET_PERKS_ENABLED` (desligada), entrega pela fila, estorno da compra
repetida, bloqueio do caminho por Fragmentos com compra pendente, `marizetes` em `GET /api/perks`, volta à Bancada
após renovar a sessão. Sem migração (`makemigrations --check`: sem mudanças) nem dependência.

## Testes (2026-12-03)
- Motor: 217 passed.
- API: suíte inteira 441 OK (1 pulado), em PostgreSQL descartável. Depois entrou o teste da volta à Bancada;
  `game.test_perks_wallet` rodou de novo sozinho.
- No contêiner local compartilhado a suíte falhou por variáveis do Fundador ligadas e conexão recusada pelo banco.

## Não verificado
Central real (ainda não conhece os produtos: B-003), tela (B-002), estorno contra a Central de verdade.
