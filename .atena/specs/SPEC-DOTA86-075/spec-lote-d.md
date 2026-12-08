---
id: SPEC-DOTA86-075-D
plan: PLAN-DOTA86-075 r4
status: APPROVED (dono, 2026-12-08: "Libera o lote D")
batch: lote D (sequência de compra/venda)
---

# Lote D · Sequência de compra/venda (tudo atrás de `COMBAT_V2`)

Regras da §3.1 do plano, D2 (só itens iniciais são vendidos) e D14 (consumíveis acabam aos 12 min). Sem calibração.

| # | Entrega | Aceite |
|---|---|---|
| S1 | Venda marcada: "vender X antes de comprar Y"; metade do preço, para baixo; várias por compra | teste |
| S2 | A venda só acontece junto da compra: quando bolso + vendas pagam o item | teste |
| S3 | Limite de 6 espaços: sem venda marcada a compra não acontece e o ouro fica guardado | teste |
| S4 | Item vendido perde atributos e push na hora; a durabilidade gasta o que foi comprado | teste |
| S5 | Tango e Healing Salve acabam aos 12 min, sem devolver ouro | teste |
| S6 | Venda inválida recusada ao salvar (não inicial, fora da build, antes de comprar, já vendido, substituído, consumível vencido) | teste |
| S7 | A sequência é salva no deck e vai no retrato da defesa; deck sem venda gera o mesmo retrato de antes | teste |
| S8 | Mudar as listas tira as vendas que deixaram de valer e avisa | teste `web` |
| S9 | Botão **Sequência de compra/venda** por herói: passos por fase, preço, ouro recuperado, 6 espaços depois de cada passo, reordenar na fase, marcar e tirar venda, aviso de falta de espaço | teste `web` e conferência na tela |
| S10 | Replay com vendas e consumíveis que acabaram; batalha e conta do ouro conferem | teste |
| S11 | Previsão do montador considera espaço, venda e consumíveis | teste |
| S12 | Chave desligada não muda nada; replay antigo abre | comparação com o commit anterior |
| S13 | Montador com critério e bots saem com as vendas que fazem a build caber em 6 espaços (inicial mais barato primeiro, bota por último); pedido do dono, 2026-12-08 | teste e medição |

Sem migração de banco: a venda entra no JSON que o deck e a defesa já guardam (o plano previa migração).

Fora: barracas (E), vantagem entre heróis (F), mecânicas de item (G, H), Manual e Guia (I), chance de vitória (J), bots
que vendem, calibração, produção. Commit, push e publicação exigem autorização própria.

## Escolhas onde o plano não fixava

- Reordenar na sequência é reordenar a própria lista (Início, Mid ou Late); só as vendas são guardadas à parte.
- A venda é identificada pelo item (não há item repetido na build), então trocar a cópia da carta não a perde.
- Compra travada por falta de espaço segura as seguintes: a ordem do jogador é respeitada.
- Consumível acaba na virada dos 12 min; comprado depois disso, fica.
- O ouro da venda entra como ouro não confiável.
- Bots vendem só o que precisam para caber (S13); o inicial vendido é o mais barato, e a bota só quando não há outro.
