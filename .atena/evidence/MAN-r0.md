---
id: MAN-r0
spec: SPEC-DOTA86-014 (MAN0: números do Manual)
date: 2026-12-01
tools: testes do motor e da API
---

# MAN0: os números do Manual vêm do motor

| Peça | Arquivo |
|---|---|
| `manual.tree()` / `manual.numbers()`: 178 números que o Manual pode citar, lidos de `rules.py`, `economy.py` e `pve.py` (partida, duelo, cartas, moedas e lojas, Oficina, progressão, Arena, DOTA86+); chaves planas como `chest_price`, `rarity_odds.legendary`, `limits.free.full_reward_matches`, `tactic.farm_late.mult.late`, `vip.dota86_vip_12m.price` | `engine/dota86/manual.py` |
| Fixture do front (para `npm run test:manual` na MAN1) | `tools/manual_fixture.py` → `tests/fixtures/manual_numbers.json` |
| `GET /api/manual` (qualquer jogador logado) | `api/game/manual_views.py`, `api/game/urls.py` |

## Resultado (MN1)

| Teste | Resultado |
|---|---|
| `tests/test_manual.py` | fixture em dia com o motor; amostra de 7 números conferida contra as constantes; só números; nenhuma chave de bot ou de calibração (plano §5) |
| `api/game/test_manual.py` | a rota devolve exatamente `manual.numbers()`; 401 sem login |
| Suítes | motor 126 (+3); API das classes novas ok |

Quando `rules.py` ou `economy.py` mudar, o teste do motor falha até alguém rodar `python -B tools/manual_fixture.py`
(é o aviso de que o texto do Manual pode precisar de revisão).
