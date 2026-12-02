# Economia: r13 · raridade dos itens (PLAN-DOTA86-024 F1a)

2026-12-02. Simulador `tools/economy_sim.py` (100 jogadores, 180 dias, seed 86), dados em [ECON-r13.json](ECON-r13.json). Todas as rodadas de item usam
**teto Rara nos itens do pacote inicial** e **garantia sem item** (a carta garantida da sorte acumulada nunca é item); só a tabela de itens muda.
Padrão do motor **não mudou** (os três botões nascem desligados; 159 testes do motor + 9 + 2 novos OK).

## Tabelas (comum / rara / épica / lendária, só para itens; heróis, pros e times seguem 70/22/7/1)
| | comum | rara | épica | lendária |
|---|---|---|---|---|
| hoje | 70 | 22 | 7 | 1 |
| I1 | 82 | 15 | 2,5 | 0,5 |
| I2 | 90 | 8,5 | 1,3 | 0,2 |
| I3 | 94 | 5,5 | 0,45 | 0,05 |

Pacote inicial medido no motor real: **82% tinham item Épico+ hoje; 0% com o teto** (itens Rara+ por pacote: 6,2 → 3,8 / 2,1 / 1,3).

## Resultado (gratuito ativo, mediana de dias até o 1º deck a 100%)
| Cenário | E2 dias | E3 VIP | E4 | E5 (c/ Forja · ganho) | E6 | casual (dias) |
|---|---|---|---|---|---|---|
| I0 (hoje) | 49 | 1,531 | ok | 0,721 · +0,051 | ok | 92 |
| I1 | 53 | 1,559 | ok | 0,702 · +0,033 ✗ | ok | 99 |
| **I2** | 55 | 1,486 | ok | 0,701 · +0,047 ✗ | ok | 104 |
| I3 | 55,5 | 1,461 | ok | 0,694 · +0,045 ✗ | ok | 107 |
| I2 + 6 avulsas/dia | 55,5 | **1,682 ✗** | ok | 0,705 · +0,050 ✗ | ok | 104 |
| **I2 + avulsa a 30 Pontos** | **51,5** | 1,471 | ok | **0,702 · +0,051 ✓** | ok | 92 |

- E2–E4 e E6 passam em todas as tabelas: reduzir item forte **não quebra** o tempo de montar o 1º deck (49 → 55 dias, dentro de 30–60).
- E5 é ruidoso (média de 3 seeds); com a regra aprovada no plano (média de 12 seeds, piso +0,04) I1 falha e I2/I3 passam. Só "I2 + avulsa a 30" passa com a regra antiga também.
- E9a falha **também na base** (casual 0,056 > 0,05): não foi causado por esta mudança; segue pendente à parte.
- Mais avulsas por dia (6) estraga a razão VIP (E3 1,68): descartado. Preço da avulsa a 30 devolve o casual aos 92 dias de hoje e fecha E5.

## Recomendação
**I2** (90 / 8,5 / 1,3 / 0,2) + teto Rara no pacote inicial + garantia sem item + **avulsa a 30 Pontos** (era 40). Ou seja: item Épico+ vem sobretudo de avulsa + fusão, ~1 por ~16 baús; o preço menor da avulsa compensa o jogador casual. Limites (4 avulsas/dia, 5 VIP) ficam.
Pendente para a F1b+: medir com 12 seeds o E5 de "I2 + 30" e conferir a escada do PvE (PVE-r7) com itens mais fracos.
