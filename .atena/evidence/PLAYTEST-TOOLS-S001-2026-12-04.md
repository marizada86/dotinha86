---
id: PLAYTEST-TOOLS-S001-2026-12-04
spec: SPEC-DOTA86-057 (S-001)
date: 2026-12-04
source: local repository inspection
state: DRAFT evidence for approved implementation plan
---

# S-001 — matriz do reset e limites

## Fontes consultadas

- `api/game/services.py::ensure_player`: jogador novo nasce com `career_progress` (versão 1, `pro_net_cleared=0`, trilhas bloqueadas, cursores 0), 5 baús iniciais, Ledger `starter_pack` e kit inicial.
- `engine/dota86/economy.py`: kit atual de 160 Pontos, 10 Fragmentos e 5 baús.
- `api/game/models.py`: `Player.points` e `fragments` são `PositiveIntegerField`; identidades federadas ficam em `FederatedIdentity`; Player tem progresso, contadores e sinalizador Playtester.
- Coleção e progresso: `Card`, `ItemDiscovery`, `SetClaim`, `Deck`, `Match`, `Achievement`, `DefenseDeck`, `Rating`, `SandboxDeck`, `PlaytestBatch`, `WheelState`, `DailyActivity`.
- Estado compartilhado: `CharacterRequest` tem chave global; votos, amizades, bloqueios, chat, trocas e leilões podem afetar outros jogadores. `WalletIntent`/`WalletDelivery` são projeções de compra central.
- Consumidores do Ledger em `services.py`, `achievements.py`, `guide.py` e `wheel.py` derivam progresso/limites do histórico, portanto resetar apenas Player não equivale a conta nova.

## Matriz decidida para implementação

| Área | Resetar | Preservar/limite |
| --- | --- | --- |
| Economia local | Pontos=160, Fragmentos=10, 5 baús iniciais; atualizar Ledger `playtest_reset` com deltas/saldos | Ajuste de saldo por delta; resultado entre 0 e 2.147.483.647; negar negativo/overflow |
| Progresso em Player | PvE=0; carreira como conta nova; guia vazio; pity=0; título/patch vistos vazios; melhorias, slots de deck, automanutenção, contadores e trial resetados a defaults de conta nova | `playtester` e `playtester_checked`; campos de login e data de criação; nick/perfil e entitlements externos (subscriber, fundador) |
| Ativos próprios de jogo | Cartas, descobertas, claims, decks reais/sandbox, partidas, lotes, conquistas, defesa/rating e WheelState | Ledger não é apagado; novas linhas levam `generation` atual |
| Progresso derivado de Ledger | Nova geração após reset; leituras funcionais do Ledger consideram apenas geração atual | Ledger antigo fica consultável/auditável e não conta na nova sessão de teste |
| Interações compartilhadas | Nenhuma exclusão | Pedidos/votos, amizades/bloqueios, chat, trocas, leilões e compras centrais preservados |
| Pré-condições | Reset atômico; negar com mensagem se houver ativos comprometidos por listagem, trade, leilão/pedido central pendente | Nenhuma alteração a outro jogador; usuário resolve operações pendentes antes de repetir |

## Limites e integração

- O saldo persistido está limitado pelo `PositiveIntegerField` a 2.147.483.647. Validar delta inteiro, resultado e motivo; subtração que ultrapassa saldo e adição que estoura o campo são rejeitadas.
- O Ledger existente já guarda deltas, saldos posteriores e JSON `detail`; incluir operação/referência idempotente (UUID) e geração para evitar repetição e permitir replays independentes.
- As estatísticas globais excluem Playtesters; eventos novos usam prefixo `playtest_` para permanecer fora das recompensas normais.
- S-002 deve enumerar e ajustar todos os consumidores funcionais do Ledger antes de declarar a geração completa (especialmente conquistas, guia, melhorias, Wheel e limite/uso de baús).

## Resultado e próximo passo

S-001 concluída por inspeção. Sem gaps BLOCKING restantes. Próximo: S-002, alterar a API/modelos e consumidores do Ledger; validar autorização, atomicidade, idempotência e invariantes econômicas. Checkpoint per-plan aprovado em 2026-12-04.
