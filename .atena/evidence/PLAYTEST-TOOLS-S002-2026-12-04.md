---
id: PLAYTEST-TOOLS-S002-2026-12-04
spec: SPEC-DOTA86-057 (S-002: API and persistence)
date: 2026-12-04
state: DRAFT evidence for implementation
---

# S-002 — operações de conta Playtester

## Implementado

- `Player.progress_generation`; `Ledger.generation` e UUID `operation_id`; migração 0043 preserva Ledger anterior na geração 0 e garante idempotência por jogador.
- `Ledger.progress(player)` e filtros nos cálculos de baús, melhorias, conquistas, guia e roleta; `_pity` só anota uma linha da geração vigente.
- `POST /api/playtest/tools` aceita `reset_account` e `adjust_balance`, sob o gate Playtester existente.
- Reset transacional restaura 160 Pontos, 10 Fragmentos, 5 baús e progresso inicial; limpa ativos próprios, mantém identidade, permissão, entitlements externos, relações compartilhadas e Ledger. Negado enquanto houver cartas listadas/reservadas, troca pendente, leilão/lance ativo ou compra central pendente.
- Ajuste por delta para Pontos/Fragmentos, saldo final 0..2.147.483.647, motivo obrigatório e operação UUID idempotente. Ações específicas `playtest_account_reset` e `playtest_balance_adjustment` levam deltas, saldos, assinatura e resultado no Ledger.
- Testes novos em `api/game/test_playtest_tools.py` cobrem kit inicial, limpeza, histórico/generation, autorização, limites, overflow, bloqueio de carta listada, conflito e idempotência.

## Verificações

- `docker compose exec api python manage.py test game.test_playtest_tools`: **4 testes passaram**; system check sem achados.
- Suíte combinada `game.test_playtest_tools game.test_playtest_batch`: **8 passaram, 1 falhou** na preparação preexistente do pacote inicial; PostgreSQL rejeitou um ID de carta com mais de 64 caracteres (`Card.card_id`). A falha ocorre no `setUp` de `PlaytestBatchTests`, antes de usar a API alterada.
- O contêiner Docker local foi usado para os testes; não foi alterada configuração ou instalado pacote.

## Limite

O erro de fixture da suíte ampla permanece para diagnóstico separado; arquivos de catálogo e carreira já tinham modificações locais alheias a esta etapa e foram preservados.
