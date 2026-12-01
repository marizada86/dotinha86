# DUR-r3 — SPEC-DOTA86-015 DUR3 (economia)

Data: 2026-12-01

## Entregue
- `tools/economy_sim.py`: cópia guarda o próprio máximo (`Copy.mx`); baú e avulsa sorteiam (`roll_max`), Forja no meio,
  fusão com piso; reparo até o máximo da cópia; conta `repair_frag_spent` e `matches`. `--fixed-durability` reproduz
  o modo antigo (meio da faixa) para comparação; `--json` grava o relatório sem gravar evidência.
  O sorteio usa um gerador próprio (`DUR_RNG`), reiniciado igual em cada perfil e nas rodadas de comparação do E5/E6:
  a sequência principal (baús, vitórias, uso) é idêntica nos dois modos.
  Checagem: `--fixed-durability --seed 86` reproduz o ECON-r6 número a número.
- `tools/pve_sim.py`, `tools/pvp_sim.py`: `capped` ajusta o máximo junto com a raridade (sem isso, um item rebaixado
  ficava com máximo fora da faixa nova); reparo do `pve_sim` até o máximo da carta; baús extras do `pve_sim` sorteiam
  com gerador próprio.
- `ECON-r7.{md,json}`: rodada oficial (sorteado, seed 86).

## DR9 — sorteado × fixo, mesma seed (100 jogadores por perfil, 180 dias)

Custo de reparo por Fragmentos por partida (Fragmentos gastos em reparo ÷ partidas):

| Perfil | seed 86 | seed 87 | seed 88 |
|---|---|---|---|
| gratuito ativo | +0,3% | −0,2% | −0,2% |
| VIP ativo | −3,2% | −3,4% | −2,5% |
| gratuito casual | +1,1% | −2,2% | −2,2% |

Saldo de Fragmentos no dia 90:

| Perfil | seed 86 | seed 87 | seed 88 | média |
|---|---|---|---|---|
| gratuito ativo | +4,3% | −2,0% | −0,1% | +0,7% |
| VIP ativo | −1,7% | +3,0% | +2,2% | +1,2% |
| gratuito casual | +0,9% | −6,2% | +6,2% | +0,3% |

- **Reparo por partida: dentro de ±5% em todas as 9 combinações** (pior: −3,4%). O VIP repara um pouco menos por
  Fragmentos porque funde mais, e a fusão com piso puxa o máximo para cima.
- **Saldo de Fragmentos: média dentro de ±5% nos três perfis.** O casual passa de 5% numa seed para cada lado
  (−6,2% / +6,2%): é ruído de um saldo pequeno (≈ 137 Fragmentos no dia 90), não tendência.

## Critérios E2–E6

| | fixo 86 (= ECON-r6) | sorteado 86 (ECON-r7) | fixo 87 | sorteado 87 | fixo 88 | sorteado 88 |
|---|---|---|---|---|---|---|
| E2 mediana (gratuito) | 51,5 | 51,0 | 51,0 | 52,0 | 51,0 | 50,5 |
| E3 VIP × gratuito | 1,585 | 1,545 | 1,500 | 1,576 | 1,545 | 1,485 |
| E5 ganho da Forja no dia 7 | 0,063 | 0,064 | 0,062 | **0,045** | **0,049** | 0,062 |

E2, E3, E4 e E6 passam em todas as rodadas. **O E5 (ganho ≥ +0,05) falha em uma seed de cada modo**: fixo 88 (0,049)
e sorteado 87 (0,045). Média nas 3 seeds: fixo 0,058, sorteado 0,057. A durabilidade sorteada não muda o E5; o
critério já estava na margem do ruído entre seeds antes deste plano (o ECON-r6 só rodou a seed 86).

Uma primeira rodada sorteada sem o pareamento do gerador no E5 deu 0,046 na seed 86; com o pareamento, 0,064.
Isso mostra o tamanho do ruído do E5: ±0,01 vem só da ordem dos sorteios.

## Conclusão
DR9 atendido: a economia segue igual em média.

**E5, decisão do dono (2026-12-01):** avaliar pela média de 3 seeds pareadas, mantendo o alvo. Implementado em
`economy_sim.py` (`E5_SEEDS = 3`, `e5_usable7`: os dois lados do E5 rodam 14 dias com a mesma seed e o mesmo sorteio).
Média: sorteado +0,055 (0,052 / 0,060 / 0,052), fixo +0,051 (0,055 / 0,044 / 0,054). Com isso o ECON-r7 foi
regenerado: E2–E6 PASS.
