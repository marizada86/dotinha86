# PLAN-DOTA86-070, lote 1: com que deck o jogador chega às trilhas

2026-12-07. Ferramenta: `tools/career_player_sim.py` (40 jogadores gratuitos por região, adversários atuais).

## Ao fim do Amador, com o Amador sem desgaste (regra aprovada)

| Região | Partidas / dias | Poder | Itens completos no deck | Pros Raros+ / nível |
|---|---|---|---|---|
| SA | 53 / 6 | 924 | 15 | 5 / 5 |
| NA | 48 / 5 | 914 | 15 | 5 / 5 |
| WEU | 48 / 5 | 910 | 15 | 5 / 5 |

Vitória contra times da própria trilha no nível máximo:

| Adversário | SA | NA | WEU |
|---|---|---|---|
| mais fraco, 0 itens | 58% | 78% | 45% |
| mais fraco, 5 itens | 17% | 38% | 12% |
| do meio, 0 itens | 21% | 25% | 14% |
| mais forte, 10 itens | 0% | 4% | 0% |

**Conclusão:** o jogador não chega com um deck Comum completo (premissa da r2, que está errada). Vence o começo da trilha; do meio em diante precisa evoluir.

## Defeito encontrado

`battle_career` (api/game/services.py) gasta durabilidade no Circuito Amador. A tela, o Manual e `PVE_NO_WEAR_CIRCUITS = (1,)` dizem que ele não gasta. Com o defeito, o jogador de SA chega com 868 de poder e 5 itens completos, e vence o time mais fraco em 38 a 40%. Não está em produção. Não corrigido.

## Limites

Não funde, não conserta, não usa Forja, missões nem repete etapas, então o jogador real pode chegar um pouco melhor. Trilhas medidas só com os times atuais.
