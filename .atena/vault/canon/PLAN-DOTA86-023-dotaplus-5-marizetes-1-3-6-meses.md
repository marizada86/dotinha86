---
id: PLAN-DOTA86-023
status: APROVADO (2026-12-02: decisão de preços do dono e "recomendações aprovadas" para a emenda)
date: 2026-12-02
emenda: PLAN-DOTA86-007 (VIP a 10 Marizetes/mês) e PLAN-DOTA86-014 (pacotes de 3, 6 e 12 meses com desconto)
---

# PLAN-DOTA86-023: DOTA86+ a 5 Marizetes, pacotes de 1, 3 e 6 meses sem desconto

## Decisão do dono (2026-12-02)

- DOTA86+ custa **5 Marizetes por mês** (30 dias).
- Dá para pagar **1, 3 ou 6 meses** de uma vez: **5, 15 e 30**. **Sem desconto** nos pacotes (escolhido entre 14/26, 13/25, 14/25 e 15/30).
- O pacote de **12 meses deixa de existir**.

## O que muda

| Antes (PLAN-007/014) | Depois |
|---|---|
| `dota86_vip` 10 · `_3m` 27 (−10%) · `_6m` 51 (−15%) · `_12m` 96 (−20%) | `dota86_vip` 5 · `_3m` 15 · `_6m` 30 · sem `_12m` |
| Pacote = mais barato por mês | Pacote = conveniência (o mês custa 5 em todos) |
| Tela: "melhor preço" e "economiza X" | "melhor preço" só aparece se um pacote tiver desconto; nota "Os pacotes não têm desconto" |

Sem mudança em dias por mês (30), soma ao que restar, sem renovação automática, sem reembolso. Pontos, Fragmentos e a progressão do DOTA86+ não mudam.

## Implementação

`engine/dota86/economy.py` (`VIP_MONTH_PRICE = 5`, `VIP_BUNDLE_DISCOUNT = {1: 0, 3: 0, 6: 0}`), `api/game/test_account.py`, `api/game/tests.py`, `tests/test_manual.py`,
`tests/fixtures/manual_numbers.json` (regenerado), `web/src/pages/Marizetes.jsx`. O Manual do Guia lê o preço do motor (`{vip.dota86_vip.price}`), então se atualiza sozinho.
Correção de passagem: a tela mostrava "N por mês" com o preço do pacote inteiro quando não havia desconto; agora divide pelos meses.

## Fora do Dota86 (pedido ao site, ver §4 do PEDIDO)

A Central (rc6b) precisa vender 5/15/30 e perder o produto de 12 meses antes de a carteira ser ligada. A passagem SPEC-DOTA86-006 §7 (tabela 10/27/51/96) fica superada por esta emenda.

## Verificação

Motor 159, API 232 (dev), `test:manual`, `test:guide` e build da web OK. Não rodei a API em `DEBUG=0` nem nada contra a Central.

## Promoção

Promovido a canon em 2026-12-02. PLAN-007 e PLAN-014 receberam a linha `emenda:` no cabeçalho; o texto antigo fica como histórico.
