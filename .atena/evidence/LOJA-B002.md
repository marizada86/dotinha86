# LOJA-B002 — quantidade de 1 a 8 e loja em vitrines (PLAN-DOTA86-028, SPEC-DOTA86-024)

Data do projeto: 2026-12-02. Ambiente local (Docker Compose), Edge sem janela via Playwright, só contas de teste novas
(`atena_b002_*`, `atena_u002_*`; apagáveis). Outras sessões editavam o repositório durante a verificação.

## Entregue
- `POST /api/shop/chest` com `count` (1 a 8), tudo ou nada; sem `count`, resposta igual à de antes
  (`services.open_chests`, `views.chest`).
- Loja em vitrines (`Shop.jsx`, `shop.css`): faixa do baú grátis, Baú Dota86, temáticos, pacote avulso; travas e
  esgotado com o motivo; atalhos "Falta no seu deck"; um pedido por vez.
- Seletor do avulso: disponíveis primeiro, "Só as que não tenho", sem filtro de raridade (`CardPicker`).
- Guia e Manual ajustados. Proposta da bíblia em `.atena/vault/drafts/VISUAL-DOTA86-001-componentes-da-loja.md`.

## Passou
| Verificação | Resultado |
|---|---|
| `manage.py test game.test_shop_count game.tests` | 118 OK |
| L1: compra de 3 e de 2 temáticos | um pedido com `count`; cancelar não envia; saldo e limite conferidos |
| Clique duplo na compra de 1 | um só pedido |
| L5/L6 a 1440 e 390 px (normal, pouco saldo, sem saldo, limite, DOTA86+) | motivos em texto; sem contraste abaixo da meta, sem rolagem lateral, sem alvo < 40 px a 390 |
| `ui_checks.py`, página Loja a 360, 768 e 1440 | contraste, alvos, foco e transbordo sem falha |
| Seletor do avulso | bloqueados no fim; atalho abre filtrado |
| `npm run test:*` (8, no host) | OK |
| `vite build` (no container) | OK, antes do último ajuste de CSS e de texto do Manual |

Capturas em `.atena/generated/loja-b002/` (fora do git).

## Segunda rodada (Docker reaberto)
| Verificação | Resultado |
|---|---|
| `manage.py test game` (suíte completa) | 360 OK, 1 pulado |
| `guide_shots.py` (open-starter, free-chest, economy, themed; computador e celular) | 36 passos, 0 falhas, nenhum alvo ausente |
| `ui_checks.py --actions`, "pacote inicial" a 360, 768 e 1440 | 5 baús abertos, painel some |
| `vite build` (no container) | OK |
| Título do pacote avulso a 390 px | corrigido, visto em captura |

**Corrigido nos scripts de verificação** (a Loja não mudou nesta rodada):
- `guide_shots.py`: o tutorial termina com a abertura na tela; o script agora a fecha antes de abrir o resto do pacote.
- `ui_checks.py`: o botão fica travado enquanto a Loja se atualiza; o script agora espera. Era essa a causa mais
  provável das falhas "pacote inicial" da primeira rodada (o botão sumia durante o clique).

## Não passou ou não foi feito
- Última rodada do `ui_checks.py`: "salvar deck" e "desafiar" falharam a 1440 px (2 de 18). Em rodadas anteriores o motivo
  foi botão desabilitado por deck incompleto (pacote inicial aleatório); nesta rodada não foi conferido.
- Uma rodada intermediária teve os 6 passos a 360 px com tempo esgotado; não se repetiu e a causa não foi determinada.
- Os primeiros tutoriais logo após subir os contêineres falharam com a API ainda lenta; na repetição passaram.
- Glifo de "Heróis" reaproveita o escudo com visto: não há ícone próprio de herói.
- Falta o julgamento do dono (L7).

## Git
Sem commit desta conversa.
