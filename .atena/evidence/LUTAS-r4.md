---
id: LUTAS-r4
spec: SPEC-DOTA86-032 (B-008a, times sul-americanos)
data: 2026-12-03
verificação: feita pelo mesmo assistente que implementou (não é revisão independente)
---

# B-008a · times e pro-players sul-americanos

## Entregue (commit local autorizado pelo dono em 2026-12-03; não publicado)
- 10 times e 50 pro-players, todos Comuns (`data/research/circuitos/sa2026.json`, `tools/build_catalog_sa.py`): 35 e 175.
- Posições pela ordem Safe→Hard das notas R0d/R0e, aceitas pelo dono (R0f). O rdy.gg recusou a leitura (403).
- Rising Rage, Lindorfitos, Red Hot Chilli Pibble e Estar Backs têm posição repetida e outra vaga ("Reserva" no B-008b).
- Heróis assinatura sorteados de forma estável por posição (a fonte não os traz). Sem foto e sem cores.
- `bot_teams()`/`bot_pros()`: os times novos ficam fora dos sorteios de bots e line-ups prontos.

## Verificado
| Verificação | Resultado |
|---|---|
| 20 bots da Carreira e um line-up aleatório | mesmo SHA-256 antes e depois (`5b32675e…`) |
| Motor | 203 OK |
| `npm run test:*` (11) | OK (árvore com trabalho não commitado de outra sessão) |
| Monograma | calculado para os nomes incomuns; não visto na tela |
| Dia 1 contra a etapa 1 (600 contas completas ou não) | 98,7% antes, 99,3% depois; incompletas 44 e 43 |
| API (380 testes, árvore com o pacote Fundador de outra sessão) | 378 OK, 1 pulado, 1 falha: `test_manual` não espera `founder_on`/`founder_days` (`manual_views.py`, PLAN-033; não é do B-008a) |

## Testes ajustados
- Contagens de catálogo e conjuntos (41 → 51).
- Teto do catálogo completo: 1100 → 1200 Pontos (paga 1118). Provisório; E9a no B-008c.
- Teste do dia 1: passa a olhar só contas que completaram o deck (a amostra antiga não tinha incompletas por acaso).

## Efeitos já visíveis, a rever no B-008c
Baús, pacote inicial e pacote avulso já sorteiam os novos; "Times atuais" passou de 16 para 26 times e há 10 conjuntos
de time novos. Economia não medida. Sem nota de patch.
