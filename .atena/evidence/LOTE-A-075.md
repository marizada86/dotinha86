---
id: EVID-DOTA86-075-A
spec: SPEC-DOTA86-075-A
date: 2026-12-08
status: implementado e verificado no local; commit local pedido pelo dono em 2026-12-08; sem push
---

# Lote A · Regras de build

## Entregue (tudo só com `COMBAT_V2`)
- `engine/dota86/builds.py`: função, sem repetido, uma bota, uma blink, evolução que substitui e cobra a diferença.
- `data/seed/item_roles.json`: a tabela da §10 (10/32, 11/39, 14/36, 11/21, 9/19 por posição).
- Mid aceita completos; passivas de early em 5 itens completos passam para mid.
- Item que fere regra: ignorado na partida, fora do poder, sem desgaste; salvar o deck é recusado com o motivo.
- Bots, montador e deck de graduação do Pro Net seguem as regras.
- Telas: lojas e seletor só mostram a função; bloqueio com motivo; "Evolução: paga N"; deck antigo marcado
  (`web/src/buildRules.js`, conferido caso a caso com o motor).

## Escolhas minhas na implementação (o plano não detalhava)
1. Lista que não terminou segura a seguinte: a loja para no primeiro item sem ouro. A loja do late passa a
   comprar também o que sobrou do Início e do Mid (antes, só o Late).
2. Comprar a base depois da evolução é barrado só em botas e blinks; nas outras famílias é permitido.
3. Bots e montador nunca levam a base e a evolução juntas.
4. Bots do Pro Net passam a poder levar no Mid qualquer completo comum (antes só Drum e Vanguard). Sem calibrar.

## Verificações
| O que | Resultado |
|---|---|
| Motor (`pytest tests`) | 290 passaram, 14 deles em `tests/test_build_rules.py` |
| Bots com a chave ligada | circuito, Pro Net de todas as regiões, times da Carreira e 60 montados: nenhum fere regra |
| Chave desligada | bots, 300 partidas, previsões e montador com saída idêntica à do commit `3fb71ae` |
| API (`manage.py test game`, chave desligada) | 730 testes, OK, 1 pulado; 4 novos rodam com o catálogo novo |
| Front (`npm run test:*`, 21 roteiros) | todos passaram; `test:shop` confere 300 casos contra o motor |
| Tela, chave ligada (Decks) | deck antigo marcado, loja só da função, salvar recusado com o motivo |

## Não verificado
- Telas "Preparar desafio" e Playtest com a chave ligada.
- Suíte inteira da API com a chave ligada.
- Força dos bots e chance de vitória com as regras novas (sem calibração, por decisão do dono).
- Textos do Manual e do Guia ainda descrevem as regras antigas (lote I).

## Ambiente
Outra conversa editava a mesma árvore durante o lote (`Challenge.jsx`, `challenge.css`, `guide/manual.js`,
`MiniCard.jsx`). Não são deste lote e não entram no commit dele. Nos arquivos deste lote, só há mudanças dele.
A conferência de tela usou API, front e banco temporários, removidos depois.
